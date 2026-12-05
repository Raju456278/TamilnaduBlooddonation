from django.conf import settings
from django.contrib import admin
from django.core.mail import send_mail
from .forms import HospitalAdminForm
from .models import Hospital, HospitalNotification


def _send_status_email(hospital, subject, message):
	if hospital.email:
		send_mail(
			subject,
		message,
		settings.DEFAULT_FROM_EMAIL,
		[hospital.email],
		fail_silently=True,
		)


@admin.action(description='Approve selected hospitals')
def approve_hospitals(modeladmin, request, queryset):
	for hospital in queryset:
		if hospital.verification_status == 'approved':
			continue
		hospital.verification_status = 'approved'
		hospital.save(update_fields=['verification_status'])
		message = HospitalNotification.STATUS_MESSAGES['approved']
		HospitalNotification.objects.create(
			hospital=hospital,
			status='approved',
			message=message,
		)
		_send_status_email(hospital, 'Hospital registration approved', message)


@admin.action(description='Reject selected hospitals')
def reject_hospitals(modeladmin, request, queryset):
	for hospital in queryset:
		if hospital.verification_status == 'rejected':
			continue
		hospital.verification_status = 'rejected'
		hospital.save(update_fields=['verification_status'])
		message = 'Your hospital registration was rejected. Please review your details and submit the registration again.'
		HospitalNotification.objects.create(
			hospital=hospital,
			status='rejected',
			message=message,
		)
		_send_status_email(hospital, 'Hospital registration rejected', message)


@admin.register(Hospital)
class HospitalAdmin(admin.ModelAdmin):
	form = HospitalAdminForm
	list_display = ('hospital_id', 'name', 'centre_type', 'district', 'phone', 'email', 'verification_status', 'user')
	search_fields = ('hospital_id', 'name', 'district', 'phone', 'email', 'user__username')
	list_filter = ('verification_status', 'centre_type', 'district')
	list_per_page = 25
	actions = [approve_hospitals, reject_hospitals]

	def has_add_permission(self, request):
		return request.user.is_staff

	def save_model(self, request, obj, form, change):
		previous_status = None
		if change:
			previous_status = Hospital.objects.filter(pk=obj.pk).values_list('verification_status', flat=True).first()
		super().save_model(request, obj, form, change)
		if change and previous_status != obj.verification_status:
			message = HospitalNotification.STATUS_MESSAGES[obj.verification_status]
			HospitalNotification.objects.create(hospital=obj, status=obj.verification_status, message=message)
			_send_status_email(
				obj,
				f'Hospital registration {obj.get_verification_status_display().lower()}',
				message,
			)


@admin.register(HospitalNotification)
class HospitalNotificationAdmin(admin.ModelAdmin):
	list_display = ('hospital', 'status', 'created_at')
	list_filter = ('status',)
	search_fields = ('hospital__name', 'message')
	list_per_page = 25
