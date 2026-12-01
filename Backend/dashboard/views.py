from datetime import timedelta

from django.contrib import messages
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from django.db import transaction
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import UserProfile
from blood_requests.models import BloodRequest
from donors.models import Donation, Donor
from hospitals.models import BloodBank, Hospital, HospitalNotification
from .forms import (
	BloodBankCentreAdminForm,
	BloodMatchWorkflowForm,
	CustomerFeedbackForm,
	HospitalCentreAdminForm,
)
from .matching import COMPATIBLE_DONOR_GROUPS, refresh_blood_matches
from .models import BloodMatch, CustomerFeedback


def get_dashboard_stats():
	return {
		'total_donors': Donor.objects.count(),
		'active_donors': Donor.objects.filter(available=True).count(),
		'registered_hospitals': Hospital.objects.count(),
		'registered_blood_banks': BloodBank.objects.values('hospital_id').distinct().count(),
		'pending_requests': BloodRequest.objects.filter(status='open').count(),
		'emergency_requests': BloodRequest.objects.filter(
			status='open',
			needed_by__lte=timezone.now().date() + timedelta(days=1)
		).count(),
		'completed_requests': BloodRequest.objects.filter(status__in=['fulfilled', 'closed']).count(),
		'successful_donations': Donation.objects.filter(record_status__in=['approved', 'recorded']).count(),
		'total_users': User.objects.count(),
		'staff_count': User.objects.filter(is_staff=True).count(),
	}


def live_stats(request):
	stats = get_dashboard_stats()
	visible_keys = (
		'total_donors',
		'registered_hospitals',
		'registered_blood_banks',
		'pending_requests',
		'successful_donations',
	)
	if request.user.is_staff:
		visible_keys += ('total_users', 'staff_count', 'active_donors', 'emergency_requests')

	response = JsonResponse({key: stats[key] for key in visible_keys})
	response['Cache-Control'] = 'no-store'
	return response


def get_blood_match_rows():
	refresh_blood_matches()
	objects = BloodMatch.objects.filter(blood_request__status='open').select_related(
		'blood_request', 'donor', 'donor__user',
	).order_by('-is_local', 'blood_request__needed_by', '-pk')
	return [{
		'match_id': obj.pk,
		'match_status': obj.status,
		'match_status_choices': BloodMatch.STATUS_CHOICES,
		'cells': [
			obj.blood_request.patient_name,
			f'{obj.blood_request.blood_group}; {obj.blood_request.units} unit(s); needed {obj.blood_request.needed_by}; {obj.blood_request.get_priority_display()} priority',
			'Donor',
			f'{obj.candidate_name}, age {obj.donor.age}',
			obj.blood_request.contact_phone,
			obj.candidate_contact,
			obj.candidate_blood_group,
			'Yes' if obj.is_local else 'No',
			'Available donor',
			obj.get_status_display(),
		],
		'edit_url': f'/admin/dashboard/bloodmatch/{obj.pk}/change/',
	} for obj in objects]


@user_passes_test(lambda user: user.is_staff, login_url='accounts:admin_login')
def live_blood_matches(request):
	rows = get_blood_match_rows()
	html = render_to_string('dashboard/_blood_match_rows.html', {
		'rows': rows,
		'table_column_count': 11,
	}, request=request)
	response = JsonResponse({'html': html, 'count': len(rows)})
	response['Cache-Control'] = 'no-store'
	return response


def home(request):
	stats = get_dashboard_stats()
	user_profile = None
	if request.user.is_authenticated:
		user_profile, _ = UserProfile.objects.get_or_create(user=request.user)
	return render(request, 'dashboard/home.html', {
		'donor_count': stats['total_donors'],
		'open_requests': stats['pending_requests'],
		'recent_requests': BloodRequest.objects.filter(status='open')[:5],
		'stats': stats,
		'blood_groups': [group for group, _ in Donor.BLOOD_GROUPS],
		'quick_districts': [('chennai', 'Chennai'), ('coimbatore', 'Coimbatore'), ('madurai', 'Madurai'), ('salem', 'Salem'), ('tirunelveli', 'Tirunelveli'), ('kanyakumari', 'Kanyakumari')],
		'user_profile': user_profile,
	})


def about(request):
	stats = get_dashboard_stats()
	blood_type_guides = []
	for blood_group, _ in Donor.BLOOD_GROUPS:
		blood_type_guides.append({
			'blood_group': blood_group,
			'donates_to': [
				recipient_group
				for recipient_group, donor_groups in COMPATIBLE_DONOR_GROUPS.items()
				if blood_group in donor_groups
			],
			'receives_from': COMPATIBLE_DONOR_GROUPS[blood_group],
		})
	return render(request, 'dashboard/about.html', {
		'stats': stats,
		'blood_type_guides': blood_type_guides,
		'user_profile': None,
	})


def privacy_policy(request):
	return render(request, 'dashboard/privacy_policy.html', {
		'user_profile': None,
	})


def terms_conditions(request):
	return render(request, 'dashboard/terms_conditions.html', {
		'user_profile': None,
	})


def customer_feedback(request):
	initial = {}
	if request.user.is_authenticated:
		initial = {
			'name': request.user.get_full_name() or request.user.username,
			'email': request.user.email,
		}

	if request.method == 'POST':
		form = CustomerFeedbackForm(request.POST)
		if form.is_valid():
			feedback = form.save()
			request.session['feedback_sent_email'] = feedback.email
			return redirect('dashboard:feedback')
	else:
		form = CustomerFeedbackForm(initial=initial)
	feedback_sent_email = request.session.get('feedback_sent_email')
	feedback_sent = bool(
		feedback_sent_email
		and CustomerFeedback.objects.filter(email__iexact=feedback_sent_email).exists()
	)
	if not feedback_sent and request.user.is_authenticated and request.user.email:
		feedback_sent = CustomerFeedback.objects.filter(email__iexact=request.user.email).exists()

	return render(request, 'dashboard/feedback.html', {
		'form': form,
		'feedback_sent': feedback_sent,
	})


@user_passes_test(lambda user: user.is_staff, login_url='accounts:admin_login')
def customer_reviews(request):
	feedback_entries = CustomerFeedback.objects.all().order_by('-submitted_at', '-pk')
	return render(request, 'dashboard/customer_reviews.html', {
		'feedback_entries': feedback_entries,
		'admin_workspace': True,
	})


@user_passes_test(lambda user: user.is_staff, login_url='accounts:admin_login')
def manage(request):
	refresh_blood_matches()
	stats = get_dashboard_stats()
	admin_table_links = [
		{'slug': 'users', 'title': 'Users', 'count': stats['total_users'], 'icon': 'bi-people'},
		{'slug': 'blood-requests', 'title': 'Blood Requests', 'count': BloodRequest.objects.count(), 'icon': 'bi-droplet-half'},
		{'slug': 'donors', 'title': 'Donors', 'count': stats['total_donors'], 'icon': 'bi-heart-pulse'},
		{'slug': 'donations', 'title': 'Donations', 'count': Donation.objects.count(), 'icon': 'bi-activity'},
		{'slug': 'hospitals', 'title': 'Hospitals', 'count': stats['registered_hospitals'], 'icon': 'bi-hospital'},
		{'slug': 'notifications', 'title': 'Hospital Notifications', 'count': HospitalNotification.objects.count(), 'icon': 'bi-bell'},
		{'slug': 'blood-matching', 'title': 'Blood Matching', 'count': BloodMatch.objects.filter(blood_request__status='open').count(), 'icon': 'bi-diagram-3'},
	]
	return render(request, 'dashboard/manage.html', {
		'customer_feedback_count': CustomerFeedback.objects.count(),
		'admin_table_links': admin_table_links,
		'admin_workspace': True,
		**stats,
	})


@user_passes_test(lambda user: user.is_staff, login_url='accounts:admin_login')
def admin_table(request, section):
	table_notice = ''
	add_urls = {
		'users': '/admin/auth/user/add/',
		'blood-requests': '/admin/blood_requests/bloodrequest/add/',
		'donors': '/admin/donors/donor/add/',
		'donations': '/admin/donors/donation/add/',
		'hospitals': '/admin-dashboard/hospitals/add/',
		'blood-matching': '/admin-dashboard/blood-matching/add/',
	}
	add_url = add_urls.get(section)
	if section == 'users':
		title = 'Users'
		columns = ['Username', 'Email', 'First Name', 'Last Name', 'Staff', 'Active', 'Joined']
		objects = User.objects.all().order_by('-date_joined')
		rows = [{
			'cells': [obj.username, obj.email, obj.first_name, obj.last_name,
				'Yes' if obj.is_staff else 'No', 'Yes' if obj.is_active else 'No',
				obj.date_joined.strftime('%b %d, %Y')],
			'edit_url': f'/admin/auth/user/{obj.pk}/change/',
			'delete_url': f'/admin/auth/user/{obj.pk}/delete/',
		} for obj in objects]
	elif section == 'blood-requests':
		title = 'Blood Requests'
		columns = ['Patient', 'Blood Group', 'Hospital', 'District', 'Taluka', 'Units', 'Needed By', 'Status', 'Priority']
		objects = BloodRequest.objects.all().order_by('-created_at')
		rows = [{
			'cells': [obj.patient_name, obj.blood_group, obj.hospital, obj.district, obj.taluka,
				obj.units, obj.needed_by.strftime('%b %d, %Y'), obj.get_status_display(), obj.get_priority_display()],
			'edit_url': f'/admin/blood_requests/bloodrequest/{obj.pk}/change/',
			'delete_url': f'/admin/blood_requests/bloodrequest/{obj.pk}/delete/',
		} for obj in objects]
	elif section == 'donors':
		title = 'Donors'
		columns = ['Name', 'Email', 'Blood Group', 'Age', 'District', 'Phone', 'Available', 'Last Donation']
		objects = Donor.objects.select_related('user').all().order_by('-created_at')
		rows = [{
			'cells': [obj.display_name(), obj.email, obj.blood_group, obj.age, obj.district, obj.phone or 'Not provided',
				'Yes' if obj.available else 'No', obj.last_donation.strftime('%b %d, %Y') if obj.last_donation else 'N/A'],
			'edit_url': f'/admin/donors/donor/{obj.pk}/change/',
			'delete_url': f'/admin/donors/donor/{obj.pk}/delete/',
		} for obj in objects]
	elif section == 'donations':
		title = 'Donations'
		columns = ['Donation ID', 'Donor', 'Donation Date', 'Blood Group', 'Donation Center', 'Record Status']
		objects = Donation.objects.select_related('donor', 'donor__user').all().order_by('-donation_date', '-pk')
		rows = [{
			'cells': [obj.pk, obj.donor.display_name(), obj.donation_date.strftime('%b %d, %Y'),
				obj.blood_group, obj.donation_center, obj.get_record_status_display()],
			'edit_url': f'/admin/donors/donation/{obj.pk}/change/',
			'delete_url': f'/admin/donors/donation/{obj.pk}/delete/',
		} for obj in objects]
	elif section == 'hospitals':
		title = 'Hospitals and Blood Banks'
		columns = ['Hospital ID', 'Name', 'District', 'Phone', 'Address', 'Email', 'Type']
		objects = Hospital.objects.all().order_by('-pk')
		rows = [{
			'cells': [
				obj.hospital_id,
				obj.name,
				obj.get_district_display().title(),
				obj.phone,
				obj.address,
				obj.email,
				obj.get_centre_type_display(),
			],
			'edit_url': f'/admin/hospitals/hospital/{obj.pk}/change/',
			'delete_url': f'/admin/hospitals/hospital/{obj.pk}/delete/',
		} for obj in objects]
	elif section == 'notifications':
		title = 'Hospital Notifications'
		columns = ['Hospital', 'Status', 'Message', 'Created At']
		objects = HospitalNotification.objects.select_related('hospital').all().order_by('-created_at')
		rows = [{
			'cells': [obj.hospital.name, obj.get_status_display(), obj.canonical_message, obj.created_at.strftime('%b %d, %Y %H:%M')],
			'edit_url': f'/admin/hospitals/hospitalnotification/{obj.pk}/change/',
			'delete_url': f'/admin/hospitals/hospitalnotification/{obj.pk}/delete/',
		} for obj in objects]
	elif section == 'blood-matching':
		title = 'Blood Matching'
		table_notice = 'Preliminary ABO/Rh compatibility suggestions only. Hospital staff must confirm compatibility before arranging transfusion.'
		columns = ['Patient', 'Request Details', 'Source', 'Candidate', 'Patient Contact', 'Candidate Contact', 'Available Group', 'Local Match', 'Availability', 'Match Status']
		rows = get_blood_match_rows()
	else:
		raise Http404

	return render(request, 'dashboard/admin_table.html', {
		'table_title': title,
		'add_url': add_url,
		'columns': columns,
		'rows': rows,
		'table_notice': table_notice,
		'admin_workspace': True,
		'is_blood_matching': section == 'blood-matching',
		'table_column_count': len(columns) + 1,
		'add_label': {
			'hospitals': 'Add Hospital',
			'blood-matching': 'Add Match',
		}.get(section, f'Add {title}'),
	})


@require_POST
@user_passes_test(lambda user: user.is_staff, login_url='accounts:admin_login')
def update_blood_match(request, pk):
	match = get_object_or_404(BloodMatch, pk=pk, blood_request__status='open')
	new_status = request.POST.get('status')
	valid_statuses = dict(BloodMatch.STATUS_CHOICES)

	if new_status not in valid_statuses:
		messages.error(request, 'Choose a valid match status.')
	else:
		match.status = new_status
		match.save(update_fields=['status', 'updated_at'])
		messages.success(request, 'Match status updated.')

	return redirect('dashboard:admin_table', section='blood-matching')


@user_passes_test(lambda user: user.is_staff, login_url='accounts:admin_login')
def add_blood_match(request):
	form = BloodMatchWorkflowForm(request.POST or None)
	if request.method == 'POST' and form.is_valid():
		blood_request = form.cleaned_data['blood_request']
		donor = form.cleaned_data['donor']
		defaults = {
			'status': form.cleaned_data['status'],
			'admin_notes': form.cleaned_data['admin_notes'],
			'is_local': False,
		}
		with transaction.atomic():
			match, created = BloodMatch.objects.get_or_create(
				blood_request=blood_request,
				donor=donor,
				defaults=defaults,
			)
			if not created:
				match.status = defaults['status']
				match.admin_notes = defaults['admin_notes']
				match.save(update_fields=['status', 'admin_notes', 'updated_at'])
		messages.success(request, 'Match added.' if created else 'Existing match workflow updated.')
		return redirect('dashboard:admin_table', section='blood-matching')

	return render(request, 'dashboard/blood_match_workflow_form.html', {
		'form': form,
		'page_title': 'Add Match',
		'submit_label': 'Save Match',
		'admin_workspace': True,
	})


@user_passes_test(lambda user: user.is_staff, login_url='accounts:admin_login')
def add_blood_bank(request):
	form = BloodBankCentreAdminForm(request.POST or None)
	if request.method == 'POST' and form.is_valid():
		with transaction.atomic():
			Hospital.objects.create(
				name=form.cleaned_data['name'],
				district=form.cleaned_data['district'],
				centre_type=form.cleaned_data['centre_type'],
				phone=form.cleaned_data['phone'],
				address=form.cleaned_data['address'],
			)
		return redirect('dashboard:admin_table', section='hospitals')
	return render(request, 'dashboard/blood_bank_admin_form.html', {
		'form': form,
		'create_mode': True,
		'admin_workspace': True,
		'page_title': 'Register blood bank',
		'form_description': 'Enter the blood bank name, district, phone, address, and ownership type.',
		'submit_label': 'Save blood bank',
		'cancel_url': '/admin-dashboard/tables/hospitals/',
	})


@user_passes_test(lambda user: user.is_staff, login_url='accounts:admin_login')
def add_hospital_centre(request):
	form = HospitalCentreAdminForm(request.POST or None)
	if request.method == 'POST' and form.is_valid():
		with transaction.atomic():
			Hospital.objects.create(
				hospital_id=form.cleaned_data['hospital_id'],
				name=form.cleaned_data['name'],
				district=form.cleaned_data['district'],
				address=form.cleaned_data['address'],
				email=form.cleaned_data['email'],
				centre_type=form.cleaned_data['centre_type'],
				phone='',
			)
		return redirect('dashboard:admin_table', section='hospitals')
	return render(request, 'dashboard/blood_bank_admin_form.html', {
		'form': form,
		'create_mode': True,
		'admin_workspace': True,
		'page_title': 'Register hospital',
		'form_description': 'Enter the hospital ID, name, district, address, email, and ownership type.',
		'submit_label': 'Save hospital',
		'cancel_url': '/admin-dashboard/tables/hospitals/',
	})
