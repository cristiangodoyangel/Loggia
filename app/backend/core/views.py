from datetime import date

from rest_framework import status
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import CustomUser, DailyReward, MenuCategory, MenuItem, RegistrationConfig, Reservation
from .notifications import notify_new_reservation
from .serializers import (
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
from .utils import get_admin_user_data, get_reward_status, is_registration_open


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
        if not is_registration_open():
            return Response(
                {'detail': 'El registro de visitas está cerrado. Pídele al personal que lo habilite.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        today = date.today()
        if DailyReward.objects.filter(user=request.user, date=today).exists():
            return Response(
                {'detail': 'Ya reclamaste tu visita de hoy.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        DailyReward.objects.create(user=request.user, date=today)
        return Response(get_reward_status(request.user), status=status.HTTP_201_CREATED)


class RegistrationConfigView(APIView):
    def get(self, request):
        return Response({'is_open': is_registration_open()})

    def post(self, request):
        if not (request.user and request.user.is_authenticated and request.user.is_staff):
            return Response(
                {'detail': 'Acceso restringido: solo administradores.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        config = RegistrationConfig.load()
        config.is_open = not config.is_open
        config.save()
        return Response({'is_open': config.is_open})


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


class AdminUserClaimView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        try:
            user = CustomUser.objects.get(pk=pk)
        except CustomUser.DoesNotExist:
            return Response({'detail': 'Usuario no encontrado.'}, status=status.HTTP_404_NOT_FOUND)

        today = date.today()
        if DailyReward.objects.filter(user=user, date=today).exists():
            return Response(
                {'detail': 'Este cliente ya registró su visita de hoy.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        DailyReward.objects.create(user=user, date=today)
        rewards = list(user.rewards.all())
        return Response(get_admin_user_data(user, rewards), status=status.HTTP_201_CREATED)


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
