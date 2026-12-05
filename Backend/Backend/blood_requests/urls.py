from django.urls import path

from . import views

app_name = 'blood_requests'
urlpatterns = [
    path('', views.request_list, name='list'),
    path('new/', views.create_request, name='create'),
    path('<int:pk>/', views.request_detail, name='detail'),
]
