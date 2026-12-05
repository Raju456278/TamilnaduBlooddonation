from django.urls import path

from . import views

app_name = 'dashboard'
urlpatterns = [
	path('', views.home, name='home'),
	path('stats/live/', views.live_stats, name='live_stats'),
	path('about/', views.about, name='about'),
	path('privacy-policy/', views.privacy_policy, name='privacy_policy'),
	path('terms-and-conditions/', views.terms_conditions, name='terms_conditions'),
	path('feedback/', views.customer_feedback, name='feedback'),
	path('dashboard/customer-reviews/', views.customer_reviews, name='customer_reviews'),
	path('admin-dashboard/hospitals/add/', views.add_hospital_centre, name='add_hospital_centre'),
	path('admin-dashboard/blood-banks/add/', views.add_blood_bank, name='add_blood_bank'),
	path('admin-dashboard/blood-matching/add/', views.add_blood_match, name='add_blood_match'),
	path('admin-dashboard/tables/<slug:section>/', views.admin_table, name='admin_table'),
	path('admin-dashboard/blood-matching/live/', views.live_blood_matches, name='live_blood_matches'),
	path('admin-dashboard/blood-matching/<int:pk>/status/', views.update_blood_match, name='update_blood_match'),
	path('dashboard/', views.manage, name='manage'),
	path('admin-dashboard/', views.manage, name='admin_dashboard'),
]
