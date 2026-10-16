from django.urls import path

from . import views

urlpatterns = [
    path('auth/register/', views.RegisterView.as_view(), name='register'),
    path('auth/login/', views.LoginView.as_view(), name='login'),
    path('auth/me/', views.CurrentUserView.as_view(), name='current-user'),
    path('rewards/claim/', views.RewardClaimView.as_view(), name='reward-claim'),
    path('rewards/status/', views.RewardStatusView.as_view(), name='reward-status'),
    path('admin/users/', views.AdminUsersView.as_view(), name='admin-users'),
    path('admin/users/<int:pk>/claim/', views.AdminUserClaimView.as_view(), name='admin-user-claim'),
]
