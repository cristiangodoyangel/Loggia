from datetime import date

from django.contrib.auth import authenticate
from django.utils import timezone
from rest_framework import serializers

from .models import CustomUser


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        style={'input_type': 'password'},
    )
    password2 = serializers.CharField(write_only=True, style={'input_type': 'password'})
    accepted_terms = serializers.BooleanField(write_only=True)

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
        )
        extra_kwargs = {
            'first_name': {'required': True, 'allow_blank': False},
            'phone_number': {'required': True, 'allow_blank': False},
            'birth_date': {'required': True},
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
        )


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
