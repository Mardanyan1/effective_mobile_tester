import jwt
import datetime
from core.models import *
# Это секретный ключ. В реальном проекте он должен быть в .env!

SECRET_KEY = "my-super-secret-key-change-it-in-production"
ALGORITHM = "HS256"

def create_jwt_token(user_id):
    # Создаём токен с user_id и временем действия
    payload = {
        'user_id': user_id,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(days=1),  # живёт 1 день
        'iat': datetime.datetime.utcnow(),  # выдан сейчас
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def decode_jwt_token(token):
    # Расшифровываем токен
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload['user_id']  # возвращаем user_id
    except jwt.ExpiredSignatureError:
        return None  # срок действия истёк
    except jwt.InvalidTokenError:
        return None  # токен поддельный или сломан

def has_permission(user, element_name, action):
    if not user.role:
        return False

    try:
        element = BusinessElement.objects.get(name=element_name)
        rule = AccessRoleRule.objects.get(role=user.role, element=element)
    except (BusinessElement.DoesNotExist, AccessRoleRule.DoesNotExist):
        return False

    # Поддерживаем действия: read, create, update, delete
    if action == 'read':
        return rule.can_read
    elif action == 'create':
        return rule.can_create
    elif action == 'update':
        return rule.can_update or rule.can_update_own
    elif action == 'delete':
        return rule.can_delete or rule.can_delete_own
    else:
        return False