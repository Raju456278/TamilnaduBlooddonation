from django.contrib import admin

from .forms import BloodMatchAdminForm
from .models import BloodMatch, CustomerFeedback


@admin.register(CustomerFeedback)
class CustomerFeedbackAdmin(admin.ModelAdmin):
	list_display = ('name', 'rating', 'is_approved', 'submitted_at')
	list_filter = ('rating', 'is_approved', 'submitted_at')
	search_fields = ('name', 'email', 'message')
	readonly_fields = ('submitted_at',)


@admin.register(BloodMatch)
class BloodMatchAdmin(admin.ModelAdmin):
	form = BloodMatchAdminForm
	list_display = ('blood_request', 'candidate_name', 'candidate_blood_group', 'candidate_district', 'is_local', 'status', 'updated_at')
	list_filter = ('status', 'is_local')
	search_fields = ('blood_request__patient_name', 'donor__donor_name', 'admin_notes')
	list_editable = ('status',)
	readonly_fields = ('created_at', 'updated_at')
