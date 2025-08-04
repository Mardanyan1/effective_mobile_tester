from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import json
from .models import User
from .utils import create_jwt_token


@method_decorator(csrf_exempt, name='dispatch')
class RegisterView(View):
    def post(self, request):
        # получаем данные из тела запроса
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

        # извлекаем поля
        first_name = data.get('first_name')
        last_name = data.get('last_name')
        email = data.get('email')
        password = data.get('password')
        password2 = data.get('password2')

        # проверки
        if not all([first_name, last_name, email, password, password2]):
            return JsonResponse({'error': 'All fields are required'}, status=400)

        if password != password2:
            return JsonResponse({'error': 'Passwords do not match'}, status=400)

        if User.objects.filter(email=email).exists():
            return JsonResponse({'error': 'Email already exists'}, status=400)

        # создаём пользователя
        user = User(
            first_name=first_name,
            last_name=last_name,
            email=email,
        )
        user.set_password(password)  # хешируем пароль
        user.save()

        # возвращаем ответ
        return JsonResponse({'message': 'User created successfully'}, status=201)



@method_decorator(csrf_exempt, name='dispatch')
class LoginView(View):
    def post(self, request):
        # получаем данные
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

        email = data.get('email')
        password = data.get('password')

        # проверяем поля
        if not email or not password:
            return JsonResponse({'error': 'Email and password are required'}, status=400)

        # ищем пользователя
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return JsonResponse({'error': 'Invalid credentials'}, status=401)

        # проверяем, активен ли пользователь
        if not user.is_active:
            return JsonResponse({'error': 'Account is deactivated'}, status=401)

        # проверяем пароль
        if not user.check_password(password):
            return JsonResponse({'error': 'Invalid credentials'}, status=401)

        # генерируем JWT-токен
        token = create_jwt_token(user.id)

        # возвращаем токен
        return JsonResponse({'token': token}, status=200)


class ProfileView(View):
    def get(self, request):
        return JsonResponse({
            'id': request.user.id,
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email
        })


@method_decorator(csrf_exempt, name='dispatch')
class UpdateProfileView(View):
    def post(self, request):
        # request.user уже есть благодаря middleware
        user = request.user

        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

        # обновляем поля
        first_name = data.get('first_name')
        last_name = data.get('last_name')
        password = data.get('password')
        password2 = data.get('password2')

        if first_name:
            user.first_name = first_name
        if last_name:
            user.last_name = last_name
        if password:
            if password != password2:
                return JsonResponse({'error': 'Passwords do not match'}, status=400)
            user.set_password(password)

        user.save()
        return JsonResponse({'message': 'Profile updated'})


@method_decorator(csrf_exempt, name='dispatch')
class DeleteAccountView(View):
    def post(self, request):
        user = request.user
        user.is_active = False
        user.save()
        return JsonResponse({'message': 'Account deactivated'})


@method_decorator(csrf_exempt, name='dispatch')
class AdminRuleView(View):
    def post(self, request):
        if request.user.role.name != 'admin':
            return JsonResponse({'error': 'Admin only'}, status=403)

        # здесь создавать/менять правила
        return JsonResponse({'message': 'Rule created'})