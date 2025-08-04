from django.db import models
import bcrypt


# Роли: admin, user, manager...
# представленный ниже код в коментраиях нужно запустить в терминале уже при запущенном сервере
"""
from core.models import User, Role, BusinessElement, AccessRoleRule

# Создаём роли
admin_role, _ = Role.objects.get_or_create(name='admin')
user_role, _ = Role.objects.get_or_create(name='user')

# Создаём элементы
users_element, _ = BusinessElement.objects.get_or_create(name='users')
orders_element, _ = BusinessElement.objects.get_or_create(name='orders')

# Права для админа
AccessRoleRule.objects.get_or_create(
    role=admin_role, element=users_element,
    defaults={'can_read': True, 'can_read_all': True, 'can_update': True, 'can_delete': True}
)

# Права для пользователя
AccessRoleRule.objects.get_or_create(
    role=user_role, element=orders_element,
    defaults={'can_read': True, 'can_read_all': False, 'can_create': True}
)

# Назначим роль первому пользователю
user = User.objects.first()
user.role = user_role
user.save()
"""
class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class User(models.Model):
    role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=501)
    email = models.EmailField(unique=True)
    password_hash = models.CharField(max_length=128)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def set_password(self, password):
        # Хешируем пароль и сохраняем
        self.password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    def check_password(self, password):
        # Проверяем, совпадает ли пароль
        return bcrypt.checkpw(password.encode(), self.password_hash.encode())

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


# Бизнес-объекты: users, orders, products...
class BusinessElement(models.Model):
    name = models.CharField(max_length=50, unique=True)  # например: "users", "orders"

    def __str__(self):
        return self.name


# Правила доступа: что может делать роль
class AccessRoleRule(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    element = models.ForeignKey(BusinessElement, on_delete=models.CASCADE)

    can_read = models.BooleanField(default=False)
    can_read_all = models.BooleanField(default=False)
    can_create = models.BooleanField(default=False)
    can_update = models.BooleanField(default=False)
    can_update_own = models.BooleanField(default=False)
    can_delete = models.BooleanField(default=False)
    can_delete_own = models.BooleanField(default=False)

    class Meta:
        unique_together = ('role', 'element')

    def __str__(self):
        return f"{self.role.name} → {self.element.name}"