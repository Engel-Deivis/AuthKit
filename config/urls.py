from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

urlpatterns = [
    path('admin/',        admin.site.urls),
    path('api/auth/',     include('usuarios.urls')),
    path('api/tokens/',   include('tokens.urls')),
    path('api/schema/',   SpectacularAPIView.as_view(),        name='schema'),
    path('api/docs/',     SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/',    SpectacularRedocView.as_view(url_name='schema'),   name='redoc'),
]

admin.site.site_header  = 'AuthKit — Panel Admin'
admin.site.site_title   = 'AuthKit'
admin.site.index_title  = 'Sistema de autenticación · Ángel David'