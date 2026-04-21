from rest_framework import serializers
from .models import TokenBlacklist

class TokenBlacklistSerializer(serializers.ModelSerializer):
    usuario_email = serializers.CharField(source='usuario.email', read_only=True)

    class Meta:
        model  = TokenBlacklist
        fields = ['id', 'usuario_email', 'razon', 'revocado_en']