import threading
from datetime import date

from django.core import signing
from django.http import HttpResponse
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .email_service import send_campaign
from .models import Campaign, CustomUser, DailyReward, Flyer, MenuCategory, MenuItem, Reservation
from .notifications import notify_new_reservation
from .serializers import (
    CampaignSerializer,
    FlyerSerializer,
    LoginSerializer,
    MenuCategorySerializer,
    MenuItemSerializer,
    PublicMenuCategorySerializer,
    RegisterSerializer,
    ReservationSerializer,
    UserSerializer,
    UserUpdateSerializer,
)
from .throttles import ReservationRateThrottle
from .utils import get_admin_user_data, get_reward_status


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        data = {'user': UserSerializer(user).data, **get_tokens_for_user(user)}
        return Response(data, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        data = {'user': UserSerializer(user).data, **get_tokens_for_user(user)}
        return Response(data, status=status.HTTP_200_OK)


class RewardStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(get_reward_status(request.user))


class RewardClaimView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if not request.user.registration_enabled:
            return Response(
                {'detail': 'Tu registro de visita no está habilitado. Pídele al personal que lo habilite.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        today = date.today()
        if DailyReward.objects.filter(user=request.user, date=today).exists():
            return Response(
                {'detail': 'Ya reclamaste tu visita de hoy.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        DailyReward.objects.create(user=request.user, date=today)
        request.user.registration_enabled = False
        request.user.save(update_fields=['registration_enabled'])
        return Response(get_reward_status(request.user), status=status.HTTP_201_CREATED)


class AdminUsersView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        users = (
            CustomUser.objects.filter(is_staff=False, is_superuser=False)
            .prefetch_related('rewards')
            .order_by('-created_at')
        )
        data = [get_admin_user_data(user, list(user.rewards.all())) for user in users]
        return Response(data)


class AdminUserRegistrationView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        try:
            user = CustomUser.objects.get(pk=pk)
        except CustomUser.DoesNotExist:
            return Response({'detail': 'Usuario no encontrado.'}, status=status.HTTP_404_NOT_FOUND)

        user.registration_enabled = not user.registration_enabled
        user.save(update_fields=['registration_enabled'])
        rewards = list(user.rewards.all())
        return Response(get_admin_user_data(user, rewards))


class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        serializer = UserUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserSerializer(user).data)


from .management.commands.seed_menu import MENU_DATA


def seed_default_menu_if_empty():
    if MenuCategory.objects.exists():
        return

    for cat_data in MENU_DATA:
        items = cat_data.get('items', [])
        category = MenuCategory.objects.create(
            name=cat_data['name'],
            icon=cat_data['icon'],
            order=cat_data['order'],
            is_active=True,
        )
        for item in items:
            MenuItem.objects.create(
                category=category,
                name=item['name'],
                description=item['description'],
                price=item['price'],
                badge=item.get('badge', ''),
                is_available=True,
                order=item.get('order', 0),
            )



class PublicMenuView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        seed_default_menu_if_empty()
        categories = (
            MenuCategory.objects.filter(is_active=True)
            .prefetch_related('items')
            .order_by('order', 'name')
        )
        serializer = PublicMenuCategorySerializer(categories, many=True)
        return Response({
            'categories': serializer.data,
            'total_categories': len(serializer.data),
        })


class AdminMenuItemListCreateView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        seed_default_menu_if_empty()
        items = MenuItem.objects.select_related('category').order_by('category__order', 'order', 'name')
        serializer = MenuItemSerializer(items, many=True)
        categories = MenuCategory.objects.filter(is_active=True).order_by('order', 'name')
        return Response({
            'items': serializer.data,
            'categories': MenuCategorySerializer(categories, many=True).data,
        })

    def post(self, request):
        serializer = MenuItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item = serializer.save()
        return Response(MenuItemSerializer(item).data, status=status.HTTP_201_CREATED)


class AdminMenuItemDetailView(APIView):
    permission_classes = [IsAdminUser]

    def get_object(self, pk):
        try:
            return MenuItem.objects.select_related('category').get(pk=pk)
        except MenuItem.DoesNotExist:
            return None

    def get(self, request, pk):
        item = self.get_object(pk)
        if not item:
            return Response({'detail': 'Producto no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(MenuItemSerializer(item).data)

    def patch(self, request, pk):
        item = self.get_object(pk)
        if not item:
            return Response({'detail': 'Producto no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = MenuItemSerializer(item, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated = serializer.save()
        return Response(MenuItemSerializer(updated).data)

    def put(self, request, pk):
        item = self.get_object(pk)
        if not item:
            return Response({'detail': 'Producto no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = MenuItemSerializer(item, data=request.data)
        serializer.is_valid(raise_exception=True)
        updated = serializer.save()
        return Response(MenuItemSerializer(updated).data)

    def delete(self, request, pk):
        item = self.get_object(pk)
        if not item:
            return Response({'detail': 'Producto no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        item.delete()
        return Response({'detail': 'Producto eliminado correctamente.'}, status=status.HTTP_204_NO_CONTENT)


class AdminCategoryListCreateView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        seed_default_menu_if_empty()
        categories = MenuCategory.objects.all().order_by('order', 'name')
        return Response(MenuCategorySerializer(categories, many=True).data)

    def post(self, request):
        serializer = MenuCategorySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cat = serializer.save()
        return Response(MenuCategorySerializer(cat).data, status=status.HTTP_201_CREATED)


class AdminCategoryDetailView(APIView):
    permission_classes = [IsAdminUser]

    def get_object(self, pk):
        try:
            return MenuCategory.objects.get(pk=pk)
        except MenuCategory.DoesNotExist:
            return None

    def get(self, request, pk):
        category = self.get_object(pk)
        if not category:
            return Response({'detail': 'Categoría no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(MenuCategorySerializer(category).data)

    def patch(self, request, pk):
        category = self.get_object(pk)
        if not category:
            return Response({'detail': 'Categoría no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = MenuCategorySerializer(category, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated = serializer.save()
        return Response(MenuCategorySerializer(updated).data)

    def delete(self, request, pk):
        category = self.get_object(pk)
        if not category:
            return Response({'detail': 'Categoría no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        category.delete()
        return Response({'detail': 'Categoría eliminada correctamente.'}, status=status.HTTP_204_NO_CONTENT)


class PublicFlyerView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        flyer = Flyer.objects.filter(is_active=True).order_by('-updated_at').first()
        if not flyer:
            return Response({'is_active': False, 'image_url': ''})
        return Response(FlyerSerializer(flyer).data)


class AdminFlyerListCreateView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        flyers = Flyer.objects.all().order_by('-updated_at')
        return Response(FlyerSerializer(flyers, many=True).data)

    def post(self, request):
        serializer = FlyerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        flyer = serializer.save()
        if flyer.is_active:
            Flyer.objects.exclude(pk=flyer.pk).update(is_active=False)
        return Response(FlyerSerializer(flyer).data, status=status.HTTP_201_CREATED)


class AdminFlyerDetailView(APIView):
    permission_classes = [IsAdminUser]

    def get_object(self, pk):
        try:
            return Flyer.objects.get(pk=pk)
        except Flyer.DoesNotExist:
            return None

    def delete(self, request, pk):
        flyer = self.get_object(pk)
        if not flyer:
            return Response({'detail': 'Flyer no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        flyer.delete()
        return Response({'detail': 'Flyer eliminado.'}, status=status.HTTP_204_NO_CONTENT)


class MarketingUnsubscribeView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, token):
        try:
            pk = signing.loads(token, max_age=60 * 60 * 24 * 365)
        except signing.BadSignature:
            return HttpResponse(
                '<h1>Enlace inválido</h1><p>Este enlace de baja no es válido o expiró.</p>',
                content_type='text/html',
                status=400,
            )

        try:
            user = CustomUser.objects.get(pk=pk)
        except CustomUser.DoesNotExist:
            return HttpResponse(
                '<h1>Usuario no encontrado</h1>',
                content_type='text/html',
                status=404,
            )

        user.marketing_consent = False
        user.marketing_consent_at = None
        user.save(update_fields=['marketing_consent', 'marketing_consent_at'])

        return HttpResponse(
            '<h1>Te has dado de baja</h1>'
            '<p>Ya no recibirás comunicaciones de marketing de Club Loggia.</p>',
            content_type='text/html',
        )


class AdminCampaignListCreateView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        campaigns = Campaign.objects.all()
        return Response(CampaignSerializer(campaigns, many=True).data)

    def post(self, request):
        serializer = CampaignSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        campaign = serializer.save()
        return Response(CampaignSerializer(campaign).data, status=status.HTTP_201_CREATED)


class AdminCampaignDetailView(APIView):
    permission_classes = [IsAdminUser]

    def get_object(self, pk):
        try:
            return Campaign.objects.get(pk=pk)
        except Campaign.DoesNotExist:
            return None

    def get(self, request, pk):
        campaign = self.get_object(pk)
        if not campaign:
            return Response({'detail': 'Campaña no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(CampaignSerializer(campaign).data)

    def patch(self, request, pk):
        campaign = self.get_object(pk)
        if not campaign:
            return Response({'detail': 'Campaña no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = CampaignSerializer(campaign, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated = serializer.save()
        return Response(CampaignSerializer(updated).data)

    def delete(self, request, pk):
        campaign = self.get_object(pk)
        if not campaign:
            return Response({'detail': 'Campaña no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        campaign.delete()
        return Response({'detail': 'Campaña eliminada.'}, status=status.HTTP_204_NO_CONTENT)


class AdminCampaignSendView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        try:
            campaign = Campaign.objects.get(pk=pk)
        except Campaign.DoesNotExist:
            return Response({'detail': 'Campaña no encontrada.'}, status=status.HTTP_404_NOT_FOUND)

        thread = threading.Thread(target=send_campaign, args=(campaign,), daemon=True)
        thread.start()
        return Response({'detail': 'Campaña en proceso de envío.'}, status=status.HTTP_202_ACCEPTED)


class ReservationCreateView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ReservationRateThrottle]

    def post(self, request):
        # Honeypot anti-bots: si el campo oculto viene lleno, descartamos la reserva
        # simulando éxito para no alertar al bot.
        if request.data.get('website'):
            return Response({'detail': 'Reserva recibida.'}, status=status.HTTP_200_OK)

        serializer = ReservationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reservation = serializer.save()
        notify_new_reservation(reservation)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
