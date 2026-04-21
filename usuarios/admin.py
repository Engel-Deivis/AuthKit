from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario

@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display   = ['email', 'get_full_name', 'rol', 'verificado', 'activo', 'creado']
    list_filter    = ['rol', 'verificado', 'activo']
    search_fields  = ['email', 'first_name', 'last_name', 'username']
    ordering       = ['-creado']
    list_editable  = ['rol', 'verificado', 'activo']

    fieldsets = UserAdmin.fieldsets + (
        ('Información adicional', {
            'fields': ('telefono', 'rol', 'avatar', 'bio', 'verificado', 'activo')
        }),
    )