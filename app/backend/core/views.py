from datetime import date

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import DailyReward
from .serializers import LoginSerializer, RegisterSerializer, UserSerializer

CYCLE_LENGTH = 5


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


def get_reward_status(user):
    total_visits = DailyReward.objects.filter(user=user).count()
    points = total_visits % (CYCLE_LENGTH + 1)
    return {
        'points': points,
        'max_points': CYCLE_LENGTH,
        'total_visits': total_visits,
        'unlocked': points == CYCLE_LENGTH,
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
