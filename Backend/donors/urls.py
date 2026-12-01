from django.urls import path

from . import views

app_name = 'donors'
urlpatterns = [
    path('', views.donor_list, name='list'),
    path('register/', views.donor_register, name='register'),
    path('send-phone-otp/', views.send_phone_otp, name='send_phone_otp'),
    path('verify-phone-otp/', views.verify_phone_otp, name='verify_phone_otp'),
    path('history/', views.donation_history, name='history'),
    path('<int:pk>/', views.donor_detail, name='detail'),
]
