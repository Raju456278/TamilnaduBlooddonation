from django.urls import path

from . import views

urlpatterns = [
    path('stats/', views.public_stats, name='public-stats'),
    path('districts/', views.public_districts, name='public-districts'),
    path('donors/', views.public_donors, name='public-donors'),
    path('requests/', views.public_requests, name='public-requests'),
    path('blood-banks/', views.public_blood_banks, name='public-blood-banks'),
]
