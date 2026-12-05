from django.urls import path

from . import views

app_name = 'hospitals'
urlpatterns = [
    path('blood-banks/', views.blood_bank_directory, name='directory'),
    path('register/', views.register, name='register'),
    path('dashboard/', views.dashboard, name='dashboard'),
]
