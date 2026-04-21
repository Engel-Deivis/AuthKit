from django.contrib.auth.models import AbstractUser
from django.db import models
import uuid

class Usuario(AbstractUser):
    ROLES = [
        ('superadmin', 'Super Administrador'),
        ('admin',      'Administrador'),
        ('moderador',  'Moderador'),
        ('usuario',    'Usuario estándar'),
        ('readonly',   'Solo lectura'),
    ]

    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email        = models.EmailField(unique=True)
    telefono     = models.CharField(max_length=20, blank=True)
    rol          = models.CharField(max_length=20, choices=ROLES, default='usuario')
    avatar       = models.URLField(blank=True)
    bio          = models.TextField(blank=True, max_length=300)
    activo       = models.BooleanField(default=True)
    verificado   = models.BooleanField(default=False)
    ultimo_login = models.DateTimeField(null=True, blank=True)
    creado       = models.DateTimeField(auto_now_add=True)
    actualizado  = models.DateTimeField(auto_now=True)

    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        verbose_name        = 'Usuario'
        verbose_name_plural = 'Usuarios'
        ordering            = ['-creado']

    def __str__(self):
        return f'{self.get_full_name()} <{self.email}> [{self.get_rol_display()}]'

    def tiene_permiso(self, rol_requerido):
        jerarquia = ['readonly', 'usuario', 'moderador', 'admin', 'superadmin']
        try:
            return jerarquia.index(self.rol) >= jerarquia.index(rol_requerido)
        except ValueError:
            return False