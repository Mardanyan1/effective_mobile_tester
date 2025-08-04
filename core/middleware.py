from django.http import JsonResponse
from .utils import decode_jwt_token
from core.models import User


class AuthMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Пропускаем URL, где не нужна авторизация
        if request.path.startswith('/admin') or request.path.startswith('/static'):
            return self.get_response(request)

        if request.path in ['/api/register/', '/api/login/']:
            return self.get_response(request)

        # Извлекаем токен из заголовка
        auth_header = request.META.get('HTTP_AUTHORIZATION')
        if not auth_header or not auth_header.startswith('Bearer '):
            return JsonResponse({'error': 'Authorization header missing or invalid'}, status=401)

        token = auth_header.split(' ')[1]  # "Bearer token" в "token"
        user_id = decode_jwt_token(token)

        if not user_id:
            return JsonResponse({'error': 'Invalid or expired token'}, status=401)

        # Находим пользователя
        try:
            request.user = User.objects.get(id=user_id, is_active=True)
        except User.DoesNotExist:
            return JsonResponse({'error': 'User not found'}, status=401)

        # Передаём управление view
        response = self.get_response(request)
        return response