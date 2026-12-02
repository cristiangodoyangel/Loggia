from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from . import views

urlpatterns = [
    path('auth/register/', views.RegisterView.as_view(), name='register'),
    path('auth/login/', views.LoginView.as_view(), name='login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    path('auth/me/', views.CurrentUserView.as_view(), name='current-user'),
    path('rewards/claim/', views.RewardClaimView.as_view(), name='reward-claim'),
    path('rewards/status/', views.RewardStatusView.as_view(), name='reward-status'),
    path('admin/registration/', views.RegistrationConfigView.as_view(), name='registration-config'),
    path('admin/users/', views.AdminUsersView.as_view(), name='admin-users'),
    path('admin/users/<int:pk>/claim/', views.AdminUserClaimView.as_view(), name='admin-user-claim'),
    path('menu/', views.PublicMenuView.as_view(), name='public-menu'),
    path('admin/menu/items/', views.AdminMenuItemListCreateView.as_view(), name='admin-menu-items'),
    path('admin/menu/items/<int:pk>/', views.AdminMenuItemDetailView.as_view(), name='admin-menu-item-detail'),
    path('admin/menu/categories/', views.AdminCategoryListCreateView.as_view(), name='admin-menu-categories'),
    path('admin/menu/categories/<int:pk>/', views.AdminCategoryDetailView.as_view(), name='admin-menu-category-detail'),
    path('reservations/', views.ReservationCreateView.as_view(), name='reservation-create'),
]
