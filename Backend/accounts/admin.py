from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin


admin.site.unregister(User)


@admin.register(User)
class AccountAdmin(UserAdmin):
	list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'is_active', 'last_login')
	list_filter = ('is_staff', 'is_active', 'is_superuser', 'date_joined')
	search_fields = ('username', 'email', 'first_name', 'last_name')
	list_editable = ('is_active', 'is_staff')
	ordering = ('-date_joined',)
	list_per_page = 25
