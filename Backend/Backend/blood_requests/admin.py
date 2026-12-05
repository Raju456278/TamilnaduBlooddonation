import json

from django import forms
from django.contrib import admin

from .models import BloodRequest, DISTRICT_TALUKA


class BloodRequestAdminForm(forms.ModelForm):
	taluka = forms.ChoiceField(choices=[('', 'Select Taluka')])

	class Meta:
		model = BloodRequest
		fields = '__all__'

	class Media:
		js = ('js/blood_request_admin.js',)

	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		selected_district = (
			self.data.get('district') if self.is_bound else None
		) or self.initial.get('district') or getattr(self.instance, 'district', None)
		talukas = DISTRICT_TALUKA.get(selected_district, [])
		self.fields['taluka'].choices = [('', 'Select Taluka')] + [(taluka, taluka) for taluka in talukas]
		self.fields['district'].widget.attrs['data-taluka-map'] = json.dumps(DISTRICT_TALUKA)


@admin.action(description='Approve selected requests')
def approve_requests(modeladmin, request, queryset):
	queryset.update(status='open')


@admin.action(description='Reject selected requests')
def reject_requests(modeladmin, request, queryset):
	queryset.update(status='closed')


@admin.register(BloodRequest)
class BloodRequestAdmin(admin.ModelAdmin):
	form = BloodRequestAdminForm
	list_display = ('patient_name', 'blood_group', 'hospital', 'district', 'taluka', 'units', 'needed_by', 'status', 'requester')
	list_filter = ('status', 'blood_group', 'district', 'needed_by')
	search_fields = ('patient_name', 'hospital', 'district', 'taluka', 'contact_phone', 'requester__username')
	list_editable = ('status',)
	date_hierarchy = 'needed_by'
	actions = (approve_requests, reject_requests)
	list_per_page = 25
