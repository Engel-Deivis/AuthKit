from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from drf_spectacular.utils import extend_schema, OpenApiExample, OpenApiResponse
from django.utils import timezone
from tokens.models import TokenBlacklist
from .models import Usuario
from .serializers import (
    RegistroSerializer, LoginSerializer, UsuarioSerializer,
    CambiarPasswordSerializer, AdminUsuarioSerializer
)

def get_tokens(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access':  str(refresh.access_token),
    }

# ── REGISTRO ──────────────────────────────────────────────────
@extend_schema(
    tags=['Auth'],
    summary='Registrar nuevo usuario',
    description='Crea una cuenta nueva con email y contraseña. El usuario queda pendiente de verificación.',
    request=RegistroSerializer,
    responses={
        201: OpenApiResponse(description='Usuario creado', response=UsuarioSerializer),
        400: OpenApiResponse(description='Datos inválidos'),
    },
    examples=[
        OpenApiExample('Ejemplo', value={
            'email':      'usuario@ejemplo.com',
            'username':   'usuario123',
            'first_name': 'Ángel',
            'last_name':  'David',
            'telefono':   '+1 (829) 555-0001',
            'password':   'MiPassword123!',
            'password2':  'MiPassword123!',
        })
    ]
)
@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def registro(request):
    serializer = RegistroSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        # Auto-verificar en desarrollo
        user.verificado = True
        user.save()
        tokens = get_tokens(user)
        return Response({
            'ok':      True,
            'mensaje': 'Cuenta creada exitosamente',
            'tokens':  tokens,
            'usuario': UsuarioSerializer(user).data,
        }, status=status.HTTP_201_CREATED)
    return Response({'ok': False, 'errores': serializer.errors}, status=400)

# ── LOGIN ─────────────────────────────────────────────────────
@extend_schema(
    tags=['Auth'],
    summary='Iniciar sesión',
    description='Retorna access token (60min) y refresh token (7 días)',
    request=LoginSerializer,
    responses={
        200: OpenApiResponse(description='Login exitoso — retorna access y refresh token'),
        400: OpenApiResponse(description='Credenciales incorrectas'),
    },
    examples=[
        OpenApiExample('Ejemplo', value={
            'email':    'usuario@ejemplo.com',
            'password': 'MiPassword123!',
        })
    ]
)
@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login(request):
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        user.ultimo_login = timezone.now()
        user.save(update_fields=['ultimo_login'])
        tokens = get_tokens(user)
        return Response({
            'ok':      True,
            'tokens':  tokens,
            'usuario': UsuarioSerializer(user).data,
        })
    return Response({'ok': False, 'errores': serializer.errors}, status=400)

# ── LOGOUT ────────────────────────────────────────────────────
@extend_schema(
    tags=['Auth'],
    summary='Cerrar sesión',
    description='Revoca el refresh token agregándolo a la blacklist',
    examples=[
        OpenApiExample('Ejemplo', value={'refresh': 'eyJ0eXAiOiJKV1QiLC...'})
    ]
)
@api_view(['POST'])
def logout(request):
    refresh_token = request.data.get('refresh')
    if not refresh_token:
        return Response({'ok': False, 'error': 'refresh token requerido'}, status=400)
    try:
        token = RefreshToken(refresh_token)
        TokenBlacklist.revocar(str(token), request.user, 'logout')
        token.blacklist()
        return Response({'ok': True, 'mensaje': 'Sesión cerrada exitosamente'})
    except TokenError:
        return Response({'ok': False, 'error': 'Token inválido o expirado'}, status=400)

# ── PERFIL ────────────────────────────────────────────────────
@extend_schema(tags=['Usuario'], summary='Ver mi perfil')
@api_view(['GET'])
def perfil(request):
    return Response({'ok': True, 'data': UsuarioSerializer(request.user).data})

@extend_schema(tags=['Usuario'], summary='Actualizar mi perfil')
@api_view(['PATCH'])
def actualizar_perfil(request):
    serializer = UsuarioSerializer(request.user, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response({'ok': True, 'data': serializer.data})
    return Response({'ok': False, 'errores': serializer.errors}, status=400)

# ── CAMBIAR PASSWORD ──────────────────────────────────────────
@extend_schema(tags=['Usuario'], summary='Cambiar contraseña')
@api_view(['POST'])
def cambiar_password(request):
    serializer = CambiarPasswordSerializer(data=request.data)
    if serializer.is_valid():
        user = request.user
        if not user.check_password(serializer.validated_data['password_actual']):
            return Response({'ok': False, 'error': 'Contraseña actual incorrecta'}, status=400)
        user.set_password(serializer.validated_data['password_nuevo'])
        user.save()
        return Response({'ok': True, 'mensaje': 'Contraseña actualizada exitosamente'})
    return Response({'ok': False, 'errores': serializer.errors}, status=400)

# ── REFRESH TOKEN ─────────────────────────────────────────────
@extend_schema(
    tags=['Token'],
    summary='Renovar access token',
    description='Usa el refresh token para obtener un nuevo access token',
    examples=[
        OpenApiExample('Ejemplo', value={'refresh': 'eyJ0eXAiOiJKV1QiLC...'})
    ]
)
@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def refresh_token(request):
    refresh = request.data.get('refresh')
    if not refresh:
        return Response({'ok': False, 'error': 'refresh token requerido'}, status=400)
    if TokenBlacklist.esta_revocado(refresh):
        return Response({'ok': False, 'error': 'Token revocado'}, status=401)
    try:
        token      = RefreshToken(refresh)
        new_access = str(token.access_token)
        return Response({'ok': True, 'access': new_access})
    except TokenError:
        return Response({'ok': False, 'error': 'Token inválido o expirado'}, status=401)

# ── VERIFICAR TOKEN ───────────────────────────────────────────
@extend_schema(
    tags=['Token'],
    summary='Verificar si un token es válido',
    examples=[
        OpenApiExample('Ejemplo', value={'token': 'eyJ0eXAiOiJKV1QiLC...'})
    ]
)
@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def verificar_token(request):
    from rest_framework_simplejwt.tokens import AccessToken
    token_str = request.data.get('token')
    if not token_str:
        return Response({'ok': False, 'error': 'token requerido'}, status=400)
    if TokenBlacklist.esta_revocado(token_str):
        return Response({'ok': False, 'valido': False, 'razon': 'Token revocado'})
    try:
        token = AccessToken(token_str)
        return Response({'ok': True, 'valido': True, 'payload': dict(token)})
    except TokenError:
        return Response({'ok': False, 'valido': False, 'razon': 'Token inválido o expirado'})

# ── ADMIN — LISTAR USUARIOS ───────────────────────────────────
@extend_schema(tags=['Admin'], summary='Listar todos los usuarios')
@api_view(['GET'])
def admin_usuarios(request):
    if not request.user.tiene_permiso('admin'):
        return Response({'ok': False, 'error': 'Sin permisos'}, status=403)
    usuarios = Usuario.objects.all()
    return Response({'ok': True, 'total': usuarios.count(), 'data': AdminUsuarioSerializer(usuarios, many=True).data})

@extend_schema(tags=['Admin'], summary='Activar o desactivar usuario')
@api_view(['PATCH'])
def admin_toggle_usuario(request, pk):
    if not request.user.tiene_permiso('admin'):
        return Response({'ok': False, 'error': 'Sin permisos'}, status=403)
    try:
        usuario = Usuario.objects.get(pk=pk)
        usuario.activo = not usuario.activo
        usuario.save()
        estado = 'activado' if usuario.activo else 'desactivado'
        return Response({'ok': True, 'mensaje': f'Usuario {estado}', 'activo': usuario.activo})
    except Usuario.DoesNotExist:
        return Response({'ok': False, 'error': 'Usuario no encontrado'}, status=404)