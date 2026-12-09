from datetime import date

from django.contrib.auth import authenticate
from django.utils import timezone
from rest_framework import serializers

from .models import Campaign, CustomUser, Flyer, MenuCategory, MenuItem, Reservation


TERMS_VERSION = '2026-01'


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        style={'input_type': 'password'},
    )
    password2 = serializers.CharField(write_only=True, style={'input_type': 'password'})
    accepted_terms = serializers.BooleanField(write_only=True)
    marketing_consent = serializers.BooleanField(default=False, required=False)

    class Meta:
        model = CustomUser
        fields = (
            'email',
            'password',
            'password2',
            'first_name',
            'phone_number',
            'birth_date',
            'accepted_terms',
            'marketing_consent',
        )
        extra_kwargs = {
            'email': {
                'required': True,
                'error_messages': {
                    'unique': 'Ya existe una cuenta con este correo. Por favor inicia sesión.',
                    'invalid': 'Ingresa un correo electrónico válido.',
                },
            },
            'first_name': {
                'required': True,
                'allow_blank': False,
                'error_messages': {'required': 'El nombre es obligatorio.', 'blank': 'El nombre no puede estar vacío.'},
            },
            'phone_number': {
                'required': True,
                'allow_blank': False,
                'error_messages': {'required': 'El teléfono es obligatorio.', 'blank': 'El teléfono no puede estar vacío.'},
            },
            'birth_date': {
                'required': True,
                'error_messages': {'required': 'La fecha de nacimiento es obligatoria.', 'invalid': 'Fecha inválida.'},
            },
        }

    def validate(self, attrs):
        if attrs.get('password') != attrs.get('password2'):
            raise serializers.ValidationError({'password2': 'Las contraseñas no coinciden.'})
        if not attrs.get('accepted_terms'):
            raise serializers.ValidationError(
                {'accepted_terms': 'Debes aceptar el tratamiento de tus datos.'}
            )
        return attrs

    def validate_birth_date(self, value):
        today = date.today()
        age = today.year - value.year - ((today.month, today.day) < (value.month, value.day))
        if age < 18:
            raise serializers.ValidationError('Debes ser mayor de 18 años.')
        return value

    def create(self, validated_data):
        validated_data.pop('password2')
        validated_data.pop('accepted_terms')
        password = validated_data.pop('password')
        user = CustomUser(**validated_data)
        user.set_password(password)
        user.accepted_terms_at = timezone.now()
        user.accepted_terms_version = TERMS_VERSION
        if user.marketing_consent:
            user.marketing_consent_at = timezone.now()
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})

    def validate(self, attrs):
        user = authenticate(email=attrs.get('email'), password=attrs.get('password'))
        if user is None:
            raise serializers.ValidationError('Credenciales inválidas.')
        attrs['user'] = user
        return attrs


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = (
            'id',
            'email',
            'first_name',
            'phone_number',
            'birth_date',
            'created_at',
            'is_staff',
            'is_superuser',
            'registration_enabled',
            'marketing_consent',
        )


class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ('first_name', 'phone_number', 'birth_date', 'marketing_consent')

    def update(self, instance, validated_data):
        instance = super().update(instance, validated_data)
        if 'marketing_consent' in validated_data:
            instance.marketing_consent_at = timezone.now() if instance.marketing_consent else None
            instance.save(update_fields=['marketing_consent_at'])
        return instance

    def validate_birth_date(self, value):
        today = date.today()
        age = today.year - value.year - ((today.month, today.day) < (value.month, value.day))
        if age < 18:
            raise serializers.ValidationError('Debes ser mayor de 18 años.')
        return value


class RewardStatusSerializer(serializers.Serializer):
    cycle = serializers.IntegerField(default=1)
    total_cycles = serializers.IntegerField(default=5)
    points = serializers.IntegerField()
    max_points = serializers.IntegerField()
    total_visits = serializers.IntegerField()
    unlocked = serializers.BooleanField()
    current_prize = serializers.CharField(required=False)
    current_icon = serializers.CharField(required=False)
    current_description = serializers.CharField(required=False)
    all_cycles = serializers.ListField(child=serializers.DictField(), required=False)


class MenuItemSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_icon = serializers.CharField(source='category.icon', read_only=True)

    class Meta:
        model = MenuItem
        fields = (
            'id',
            'category',
            'category_name',
            'category_icon',
            'name',
            'description',
            'price',
            'image_url',
            'badge',
            'is_available',
            'order',
            'created_at',
            'updated_at',
        )


class MenuCategorySerializer(serializers.ModelSerializer):
    items_count = serializers.IntegerField(source='items.count', read_only=True)

    class Meta:
        model = MenuCategory
        fields = (
            'id',
            'name',
            'icon',
            'order',
            'is_active',
            'items_count',
            'created_at',
        )


class PublicMenuCategorySerializer(serializers.ModelSerializer):
    items = serializers.SerializerMethodField()

    class Meta:
        model = MenuCategory
        fields = (
            'id',
            'name',
            'icon',
            'order',
            'items',
        )

    def get_items(self, obj):
        available_items = obj.items.filter(is_available=True)
        return MenuItemSerializer(available_items, many=True).data


class FlyerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Flyer
        fields = ('id', 'image_url', 'title', 'link_url', 'is_active', 'updated_at')
        read_only_fields = ('id', 'updated_at')


class CampaignSerializer(serializers.ModelSerializer):
    class Meta:
        model = Campaign
        fields = (
            'id',
            'name',
            'subject',
            'body_html',
            'body_text',
            'status',
            'sent_at',
            'sent_count',
            'created_at',
        )
        read_only_fields = ('id', 'status', 'sent_at', 'sent_count', 'created_at')


class ReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = (
            'id',
            'name',
            'email',
            'phone',
            'date',
            'time',
            'comments',
            'created_at',
        )
        read_only_fields = ('id', 'created_at')
        extra_kwargs = {
            'name': {
                'required': True,
                'allow_blank': False,
                'error_messages': {
                    'required': 'El nombre es obligatorio.',
                    'blank': 'El nombre no puede estar vacío.',
                },
            },
            'phone': {
                'required': True,
                'allow_blank': False,
                'error_messages': {
                    'required': 'El teléfono es obligatorio.',
                    'blank': 'El teléfono no puede estar vacío.',
                },
            },
            'email': {
                'required': True,
                'error_messages': {'required': 'El email es obligatorio.'},
            },
            'date': {
                'required': True,
                'error_messages': {'required': 'La fecha es obligatoria.'},
            },
            'time': {
                'required': True,
                'error_messages': {'required': 'La hora es obligatoria.'},
            },
        }

    def validate_date(self, value):
        if value < date.today():
            raise serializers.ValidationError('La fecha no puede ser pasada.')
        return value
