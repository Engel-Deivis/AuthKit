from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('registro/',          views.registro,          name='registro'),
    path('login/',             views.login,             name='login'),
    path('logout/',            views.logout,            name='logout'),

    # Perfil
    path('perfil/',            views.perfil,            name='perfil'),
    path('perfil/actualizar/', views.actualizar_perfil, name='actualizar-perfil'),
    path('perfil/password/',   views.cambiar_password,  name='cambiar-password'),

    # Admin
    path('admin/usuarios/',              views.admin_usuarios,       name='admin-usuarios'),
    path('admin/usuarios/<uuid:pk>/',    views.admin_toggle_usuario, name='admin-toggle-usuario'),
]