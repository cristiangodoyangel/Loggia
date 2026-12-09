from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone


class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('El email es obligatorio')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser debe tener is_staff=True')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser debe tener is_superuser=True')
        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractUser):
    username = None
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    accepted_terms_at = models.DateTimeField(null=True, blank=True)
    accepted_terms_version = models.CharField(max_length=50, blank=True, default='')
    registration_enabled = models.BooleanField(default=False)
    marketing_consent = models.BooleanField(default=False)
    marketing_consent_at = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    def __str__(self):
        return self.email


class DailyReward(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='rewards')
    date = models.DateField(default=timezone.localdate)
    points_earned = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('user', 'date')

    def __str__(self):
        return f'{self.user.email} - {self.date}'


class MenuCategory(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=20, default='🍽️')
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'Categoría de Menú'
        verbose_name_plural = 'Categorías de Menú'

    def __str__(self):
        return f'{self.icon} {self.name}'


class MenuItem(models.Model):
    category = models.ForeignKey(MenuCategory, on_delete=models.CASCADE, related_name='items')
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    price = models.PositiveIntegerField(null=True, blank=True, help_text='Precio en CLP (vacío = cortesía)')
    image_url = models.CharField(max_length=500, blank=True)
    badge = models.CharField(max_length=50, blank=True, help_text='Ej: Popular, De la casa, Nuevo, Veggie')
    is_available = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'Producto de Menú'
        verbose_name_plural = 'Productos de Menú'

    def __str__(self):
        return f'{self.name} (${self.price:,})'


class Flyer(models.Model):
    image_url = models.CharField(max_length=500, blank=True)
    title = models.CharField(max_length=150, blank=True)
    link_url = models.CharField(max_length=500, blank=True)
    is_active = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Flyer de evento'
        verbose_name_plural = 'Flyer de evento'
        ordering = ['-updated_at']

    def __str__(self):
        return self.title or 'Flyer'


class RegistrationConfig(models.Model):
    """Configuración global: permite o bloquea el auto-registro de visitas.

    Obsoleta: el control ahora es por cliente (CustomUser.registration_enabled).
    """

    is_open = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Configuración de registro'
        verbose_name_plural = 'Configuración de registro'

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)


class Campaign(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Borrador'
        SENT = 'sent', 'Enviada'

    name = models.CharField(max_length=150)
    subject = models.CharField(max_length=200)
    body_html = models.TextField()
    body_text = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    sent_at = models.DateTimeField(null=True, blank=True)
    sent_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Campaña'
        verbose_name_plural = 'Campañas'

    def __str__(self):
        return self.name


class EmailLog(models.Model):
    class Status(models.TextChoices):
        SENT = 'sent', 'Enviado'
        FAILED = 'failed', 'Fallido'

    campaign = models.ForeignKey(
        Campaign, on_delete=models.CASCADE, related_name='logs', null=True, blank=True
    )
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='email_logs')
    status = models.CharField(max_length=10, choices=Status.choices)
    error = models.TextField(blank=True)
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-sent_at']
        verbose_name = 'Registro de email'
        verbose_name_plural = 'Registros de email'

    def __str__(self):
        return f'{self.user.email} - {self.status}'


class Coupon(models.Model):
    class Kind(models.TextChoices):
        BIRTHDAY = 'birthday', 'Cumpleaños'
        PROMOTION = 'promotion', 'Promoción'

    code = models.CharField(max_length=40, unique=True)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='coupons')
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.BIRTHDAY)
    discount = models.CharField(max_length=100, blank=True)
    valid_until = models.DateField(null=True, blank=True)
    used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Cupón'
        verbose_name_plural = 'Cupones'

    def __str__(self):
        return f'{self.code} - {self.user.email}'


class Reservation(models.Model):
    name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    date = models.DateField()
    time = models.TimeField()
    comments = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Reserva'
        verbose_name_plural = 'Reservas'

    def __str__(self):
        return f'{self.name} - {self.date} {self.time}'
