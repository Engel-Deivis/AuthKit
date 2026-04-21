from django.db import models
from django.conf import settings
import uuid

class TokenBlacklist(models.Model):
    id         = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    token      = models.TextField(unique=True)
    usuario    = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tokens_revocados')
    revocado_en= models.DateTimeField(auto_now_add=True)
    razon      = models.CharField(max_length=100, blank=True, default='logout')

    class Meta:
        verbose_name        = 'Token Revocado'
        verbose_name_plural = 'Tokens Revocados'
        ordering            = ['-revocado_en']

    def __str__(self):
        return f'{self.usuario.email} — {self.razon} ({self.revocado_en.strftime("%d/%m/%Y %H:%M")})'

    @classmethod
    def revocar(cls, token, usuario, razon='logout'):
        cls.objects.get_or_create(token=token, defaults={'usuario': usuario, 'razon': razon})

    @classmethod
    def esta_revocado(cls, token):
        return cls.objects.filter(token=token).exists()