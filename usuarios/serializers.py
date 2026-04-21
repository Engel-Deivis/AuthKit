from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import Usuario

class RegistroSerializer(serializers.ModelSerializer):
    password  = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model  = Usuario
        fields = ['email', 'username', 'first_name', 'last_name', 'telefono', 'password', 'password2']

    def validate_email(self, value):
        if Usuario.objects.filter(email=value).exists():
            raise serializers.ValidationError('Este email ya está registrado')
        return value.lower()

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError({'password2': 'Las contraseñas no coinciden'})
        return data

    def create(self, validated_data):
        validated_data.pop('password2')
        password = validated_data.pop('password')
        user     = Usuario(**validated_data)
        user.set_password(password)
        user.save()
        return user

class LoginSerializer(serializers.Serializer):
    email    = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(username=data['email'].lower(), password=data['password'])
        if not user:
            raise serializers.ValidationError('Credenciales incorrectas')
        if not user.activo:
            raise serializers.ValidationError('Cuenta desactivada — contacta al administrador')
        if not user.verificado:
            raise serializers.ValidationError('Verifica tu email antes de iniciar sesión')
        data['user'] = user
        return data

class UsuarioSerializer(serializers.ModelSerializer):
    rol_display    = serializers.CharField(source='get_rol_display', read_only=True)
    nombre_completo = serializers.CharField(source='get_full_name', read_only=True)

    class Meta:
        model  = Usuario
        fields = [
            'id', 'email', 'username', 'first_name', 'last_name',
            'nombre_completo', 'telefono', 'rol', 'rol_display',
            'avatar', 'bio', 'verificado', 'creado'
        ]
        read_only_fields = ['id', 'email', 'verificado', 'creado']

class CambiarPasswordSerializer(serializers.Serializer):
    password_actual = serializers.CharField(write_only=True)
    password_nuevo  = serializers.CharField(write_only=True, validators=[validate_password])
    password_nuevo2 = serializers.CharField(write_only=True)

    def validate(self, data):
        if data['password_nuevo'] != data['password_nuevo2']:
            raise serializers.ValidationError({'password_nuevo2': 'Las contraseñas no coinciden'})
        return data

class AdminUsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Usuario
        fields = ['id', 'email', 'username', 'first_name', 'last_name', 'rol', 'activo', 'verificado', 'creado']
        read_only_fields = ['id', 'creado']