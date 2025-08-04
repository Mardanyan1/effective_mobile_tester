# Django Authentication System

## Описание проекта

Данный проект реализует систему аутентификации и авторизации на базе Django и Django REST Framework. Система разработана без использования встроенных возможностей Django "из коробки" для аутентификации, что соответствует требованиям тестового задания.

**Проект включает в себя:**

- Систему регистрации, входа и управления профилем пользователя
- Механизм аутентификации на основе JWT-токенов
- Систему разграничения прав доступа (RBAC)
- Middleware для идентификации пользователя в каждом запросе

## Технологии

- Python 3.10
- Django 5.2.4
- Django REST Framework 3.16
- JWT (PyJWT) 2.10.1
- bcrypt 4.3

## Структура проекта

```
effective_mobile/
	config/                 # Настройки Django-проекта
		settings.py
	core/                   # Основное приложение
		models.py           # Модели данных
		views.py            # Обработчики API-запросов
		urls.py             # Маршруты API
		middleware.py       # Middleware для аутентификации
		utils.py            # Вспомогательные функции
manage.py
README.md
```

## Функционал

### 1. Взаимодействие с пользователем

Система предоставляет следующие возможности:

- **Регистрация** - создание нового пользователя с вводом имени, фамилии, email и пароля
- **Вход (login)** - аутентификация по email и паролю с получением JWT-токена
- **Выход (logout)** - де-факто происходит на стороне клиента путем удаления токена
- **Обновление профиля** - изменение имени, фамилии и пароля
- **Мягкое удаление аккаунта** - деактивация пользователя (is_active=False), при этом запись сохраняется в базе данных

### 2. Система разграничения прав доступа (RBAC)

#### Модели

Система прав основана на трех моделях:

- **Role** - роли пользователей (admin, user и др.)
- **BusinessElement** - бизнес-объекты системы (users, orders и др.)
- **AccessRoleRule** - правила доступа, определяющие, какие действия может выполнять роль с конкретным бизнес-объектом

#### Права

Для каждого правила определены следующие права:

- `can_read`, `can_read_all`
- `can_create`
- `can_update`, `can_update_own`
- `can_delete`, `can_delete_own`

#### Проверка прав

Реализована функция `has_permission(user, element_name, action)` в `utils.py`, которая проверяет, имеет ли пользователь право на выполнение определенного действия с бизнес-объектом.

### 3. Middleware аутентификации

Реализован `AuthMiddleware`, который:

- Проверяет наличие JWT-токена в заголовке Authorization
- Расшифровывает токен и извлекает user_id
- Находит пользователя в базе данных
- Устанавливает `request.user` для дальнейшего использования в обработчиках
- Возвращает соответствующие ошибки (401) при отсутствии или невалидности токена

## Установка и запуск

### Требования

- Python 3.8+
### Установка зависимостей

```bash
pip install django djangorestframework pyjwt bcrypt
```

### Применение миграций

```bash
python manage.py makemigrations
python manage.py migrate
```

### Запуск сервера

```bash
python manage.py runserver
```

Сервер будет доступен по адресу: http://localhost:8000

## Инициализация данных

Для работы системы необходимо создать тестовые данные. Выполните в Django shell:

```bash
python manage.py shell
```

```python
from core.models import User, Role, BusinessElement, AccessRoleRule

# Создание ролей
admin_role, _ = Role.objects.get_or_create(name='admin')
user_role, _ = Role.objects.get_or_create(name='user')

# Создание бизнес-объектов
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
    defaults={'can_read': True, 'can_create': True}
)

# Назначение роли первому пользователю
user = User.objects.first()
if user:
    user.role = user_role
    user.save()
```

## API-эндпоинты

### Аутентификация

#### Регистрация

**POST** `/api/register/`

```json
{
  "first_name": "Иван",
  "last_name": "Иванов",
  "email": "ivan@example.com",
  "password": "123",
  "password2": "123"
}
```

#### Вход

**POST** `/api/login/`

```json
{
  "email": "ivan@example.com",
  "password": "123"
}
```

**Ответ:** представленный ответ является примером

```json
{
  "token": "e7nc4c7034ncry2o3rbcgpqxh0hc23..."
}
```

### Профиль пользователя

#### Просмотр профиля

**GET** `/api/profile/`

**Заголовок:** `Authorization: Bearer <токен>`

**Ответ:**

```json
{
  "id": 1,
  "first_name": "Иван",
  "last_name": "Иванов",
  "email": "ivan@example.com"
}
```

#### Обновление профиля

**POST** `/api/profile/update/`

**Заголовок:** `Authorization: Bearer <токен>`

```json
{
  "first_name": "НовоеИмя",
  "password": "456",
  "password2": "456"
}
```

#### Удаление аккаунта

**POST** `/api/account/delete/`

**Заголовок:** `Authorization: Bearer <токен>`

## Проверка прав доступа

Система возвращает:

- **401 Unauthorized** - если токен отсутствует, невалиден или истек
- **403 Forbidden** - если у пользователя нет прав на выполнение действия


## Тестирование через `curl`

Ниже приведены примеры команд для проверки функционала системы. 
Запустите сервер и выполняйте команды в отдельном терминале.
Замените `<токен>` на полученный JWT-токен при входе.

### 1. Регистрация нового пользователя

```
curl -X POST http://localhost:8000/api/register/ -H "Content-Type: application/json" -d "{\"first_name\": \"Иван\", \"last_name\": \"Иванов\", \"email\": \"ivan@example.com\", \"password\": \"123\", \"password2\": \"123\"}"
```

**Ожидаемый ответ:**
`{"message": "User created successfully"}`

---

### 2. Попытка регистрации с разными паролями

```
curl -X POST http://localhost:8000/api/register/ -H "Content-Type: application/json" -d "{\"first_name\": \"Тест\", \"last_name\": \"Тестов\", \"email\": \"test@example.com\", \"password\": \"123\", \"password2\": \"456\"}"
```

**Ожидаемый ответ:**
`{"error": "Passwords do not match"}`

---

### 3. Вход (login) — получение JWT-токена

```
curl -X POST http://localhost:8000/api/login/ -H "Content-Type: application/json" -d "{\"email\": \"ivan@example.com\", \"password\": \"123\"}"
```

**Ожидаемый ответ:**
`{"token": "onevbyfb937gfFYIFVy8fvy8viy..."}`

Скопируйте значение вашего токена для дальнейших запросов.

---

### 4. Попытка входа с неправильным паролем

```
curl -X POST http://localhost:8000/api/login/ -H "Content-Type: application/json" -d "{\"email\": \"ivan@example.com\", \"password\": \"wrong\"}"
```

**Ожидаемый ответ:**
`{"error": "Invalid credentials"}`

---

### 5. Просмотр профиля (требует токен)

```
curl http://localhost:8000/api/profile/ -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```
Вместо `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...` вставьте ваш токен, полученный в пункте 3

**Ожидаемый ответ:**
```
{

"id": 1,

"first_name": "Иван",

"last_name": "Иванов",

"email": "ivan@example.com"

}
```

---

### 6. Обновление профиля (имя и пароль)

```
curl -X POST http://localhost:8000/api/profile/update/ -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..." -H "Content-Type: application/json" -d "{\"first_name\": \"НовоеИмя\", \"password\": \"456\", \"password2\": \"456\"}"
```

**Ожидаемый ответ:**
`{"message": "Profile updated"}`

---

### 7. Мягкое удаление аккаунта

```
curl -X POST http://localhost:8000/api/account/delete/ -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

**Ожидаемый ответ:**
`{"message": "Account deactivated"}`

---

### 8. Попытка входа после удаления аккаунта

```
curl -X POST http://localhost:8000/api/login/ -H "Content-Type: application/json" -d "{\"email\": \"ivan@example.com\", \"password\": \"456\"}"
```

**Ожидаемый ответ:**
`{"error": "Account is deactivated"}`

---

## Особенности реализации

- Аутентификация реализована вручную без использования `django.contrib.auth`
- Используется JWT для идентификации пользователей
- Все POST-запросы помечены `@method_decorator(csrf_exempt, name='dispatch')` как API-эндпоинты
- Middleware автоматически устанавливает `request.user` при наличии валидного токена
- Система прав реализована с гранулярным контролем доступа
