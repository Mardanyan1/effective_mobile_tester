from django.urls import path
from .views import *

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('profile/update/', UpdateProfileView.as_view(), name='update_profile'),
    path('account/delete/', DeleteAccountView.as_view(), name='delete_account'),
]


#получение токена
# curl -X POST http://localhost:8000/api/login/ -H "Content-Type: application/json" -d '{"email": "anna@example.com","password": "123"}'

#вывод информации
# curl http://localhost:8000/api/profile/ -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoxLCJleHAiOjE3NTQ0MDQyNjAsImlhdCI6MTc1NDMxNzg2MH0.dk2UvvtO4m_rF3a5qm2Yo6zuHMalA93LdFvibfGEVic"

#обновление данных пользователя
# curl -X POST http://localhost:8000/api/profile/update/ -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoxLCJleHAiOjE3NTQ0MDQyNjAsImlhdCI6MTc1NDMxNzg2MH0.dk2UvvtO4m_rF3a5qm2Yo6zuHMalA93LdFvibfGEVic" -H "Content-Type: application/json" -d "{\"first_name\": \"Аннушка\", \"password\": \"456\", \"password2\": \"456\"}"

# удаление пользователя
# curl -X POST http://localhost:8000/api/account/delete/ -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoxLCJleHAiOjE3NTQ0MDQ1MDgsImlhdCI6MTc1NDMxODEwOH0.krsz1Pz5X4XVztD2hBr4bE24RCNSapAHDkbI9XGo3Go"

#
# curl http://localhost:8000/api/orders/ -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoxLCJleHAiOjE3NTQ0MDQ1MDgsImlhdCI6MTc1NDMxODEwOH0.krsz1Pz5X4XVztD2hBr4bE24RCNSapAHDkbI9XGo3Go""