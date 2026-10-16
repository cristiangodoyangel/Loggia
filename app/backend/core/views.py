from datetime import date

from rest_framework import status
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import CustomUser, DailyReward
from .serializers import LoginSerializer, RegisterSerializer, UserSerializer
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
        today = date.today()
        if DailyReward.objects.filter(user=request.user, date=today).exists():
            return Response(
                {'detail': 'Ya reclamaste tu visita de hoy.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        DailyReward.objects.create(user=request.user, date=today)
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
