from django.urls import path

from . import views

urlpatterns = [
    path('auth/register/', views.RegisterView.as_view(), name='register'),
    path('auth/login/', views.LoginView.as_view(), name='login'),
    path('rewards/claim/', views.RewardClaimView.as_view(), name='reward-claim'),
    path('rewards/status/', views.RewardStatusView.as_view(), name='reward-status'),
]
