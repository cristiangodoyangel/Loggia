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
    path('admin/users/', views.AdminUsersView.as_view(), name='admin-users'),
    path('admin/users/<int:pk>/registration/', views.AdminUserRegistrationView.as_view(), name='admin-user-registration'),
    path('menu/', views.PublicMenuView.as_view(), name='public-menu'),
    path('admin/menu/items/', views.AdminMenuItemListCreateView.as_view(), name='admin-menu-items'),
    path('admin/menu/items/<int:pk>/', views.AdminMenuItemDetailView.as_view(), name='admin-menu-item-detail'),
    path('admin/menu/categories/', views.AdminCategoryListCreateView.as_view(), name='admin-menu-categories'),
    path('admin/menu/categories/<int:pk>/', views.AdminCategoryDetailView.as_view(), name='admin-menu-category-detail'),
    path('admin/campaigns/', views.AdminCampaignListCreateView.as_view(), name='admin-campaigns'),
    path('admin/campaigns/<int:pk>/', views.AdminCampaignDetailView.as_view(), name='admin-campaign-detail'),
    path('admin/campaigns/<int:pk>/send/', views.AdminCampaignSendView.as_view(), name='admin-campaign-send'),
    path('reservations/', views.ReservationCreateView.as_view(), name='reservation-create'),
    path('flyer/', views.PublicFlyerView.as_view(), name='public-flyer'),
    path('admin/flyer/', views.AdminFlyerListCreateView.as_view(), name='admin-flyer-list'),
    path('admin/flyer/<int:pk>/', views.AdminFlyerDetailView.as_view(), name='admin-flyer-detail'),
    path('unsubscribe/<str:token>/', views.MarketingUnsubscribeView.as_view(), name='marketing-unsubscribe'),
]
