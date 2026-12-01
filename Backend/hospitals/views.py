from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .forms import HospitalForm
from .models import Hospital, HospitalNotification, TAMIL_NADU_DISTRICTS


def blood_bank_directory(request):
	selected_district = request.GET.get('district', '').strip().lower()
	district_values = {value for value, _ in TAMIL_NADU_DISTRICTS}
	valid_district = not selected_district or selected_district in district_values

	centres = Hospital.objects.filter(
		verification_status='approved',
	).order_by('name')
	if selected_district and valid_district:
		centres = centres.filter(district=selected_district)
	elif not valid_district:
		centres = centres.none()

	return render(request, 'hospitals/blood_bank_directory.html', {
		'centres': centres,
		'districts': TAMIL_NADU_DISTRICTS,
		'selected_district': selected_district,
		'invalid_district': not valid_district,
	})


@login_required
def register(request):
	hospital_instance = getattr(request.user, 'hospital_profile', None)
	if hospital_instance is None and not (
		request.user.is_staff or request.user.has_perm('hospitals.add_hospital')
	):
		raise PermissionDenied
	form = HospitalForm(request.POST or None, instance=hospital_instance)
	
	if request.method == 'POST' and form.is_valid():
		hospital = form.save(commit=False)
		hospital.user = request.user
		is_resubmission = hospital_instance and hospital_instance.verification_status == 'rejected'
		if hospital_instance and hospital_instance.verification_status != 'approved':
			hospital.verification_status = 'pending'
		hospital.save()
		
		if not hospital_instance or is_resubmission:
			HospitalNotification.objects.create(
				hospital=hospital,
				status='pending',
				message=HospitalNotification.STATUS_MESSAGES['pending']
			)
		
		return redirect('hospitals:dashboard')
	
	return render(request, 'hospitals/register.html', {
		'form': form,
		'hospital': hospital_instance,
	})


@login_required
def dashboard(request):
	hospital = getattr(request.user, 'hospital_profile', None)
	if hospital is None and not request.user.has_perm('hospitals.view_hospital'):
		raise PermissionDenied
	return render(request, 'hospitals/dashboard.html', {
		'hospital': hospital,
		'notifications': hospital.notifications.all() if hospital else [],
	})
