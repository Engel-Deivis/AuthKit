from django.urls import path
from usuarios.views import refresh_token, verificar_token

urlpatterns = [
    path('refresh/',  refresh_token,  name='token-refresh'),
    path('verificar/', verificar_token, name='token-verificar'),
]