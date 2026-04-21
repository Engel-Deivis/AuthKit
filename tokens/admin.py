from django.contrib import admin
from .models import TokenBlacklist

@admin.register(TokenBlacklist)
class TokenBlacklistAdmin(admin.ModelAdmin):
    list_display    = ['usuario', 'razon', 'revocado_en']
    list_filter     = ['razon']
    search_fields   = ['usuario__email']
    ordering        = ['-revocado_en']
    readonly_fields = ['id', 'revocado_en']

    def get_readonly_fields(self, request, obj=None):
        if obj:
            return ['id', 'token', 'usuario', 'revocado_en']
        return ['id', 'revocado_en']