from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm

from .models import Campaign, Coupon, CustomUser, DailyReward, EmailLog, Flyer, Reservation


class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ('email',)


class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = CustomUser
        fields = ('email', 'first_name', 'phone_number')


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = CustomUser
    list_display = ('email', 'first_name', 'phone_number', 'marketing_consent', 'is_staff', 'created_at')
    search_fields = ('email', 'first_name', 'phone_number')
    ordering = ('email',)
    list_filter = ('marketing_consent', 'is_staff')
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Información personal', {'fields': ('first_name', 'phone_number', 'marketing_consent')}),
        ('Permisos', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
    )
    add_fieldsets = (
        (None, {'classes': ('wide',), 'fields': ('email', 'password1', 'password2')}),
    )


@admin.register(DailyReward)
class DailyRewardAdmin(admin.ModelAdmin):
    list_display = ('user', 'date', 'points_earned')
    list_filter = ('date',)
    search_fields = ('user__email',)


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'date', 'time', 'created_at')
    list_filter = ('date',)
    search_fields = ('name', 'email', 'phone')
    ordering = ('-created_at',)


@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ('name', 'subject', 'status', 'sent_count', 'sent_at', 'created_at')
    list_filter = ('status',)
    search_fields = ('name', 'subject')


@admin.register(EmailLog)
class EmailLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'campaign', 'status', 'sent_at')
    list_filter = ('status',)
    search_fields = ('user__email', 'campaign__name')


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ('code', 'user', 'kind', 'discount', 'valid_until', 'used_at')
    list_filter = ('kind',)
    search_fields = ('code', 'user__email')


@admin.register(Flyer)
class FlyerAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_active', 'updated_at')
