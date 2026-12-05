from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BloodRequestForm
from .models import BloodRequest
from dashboard.matching import refresh_blood_matches


def request_list(request):
	return render(request, 'blood_requests/request_list.html', {'requests': BloodRequest.objects.filter(status='open')})


def request_detail(request, pk):
	return render(request, 'blood_requests/request_detail.html', {'blood_request': get_object_or_404(BloodRequest, pk=pk)})


def create_request(request):
	requester = request.user if request.user.is_authenticated else get_public_requester()
	initial = {
		'blood_group': request.GET.get('blood_group', ''),
		'district': request.GET.get('district', ''),
		'priority': (
			'emergency'
			if request.GET.get('priority') == 'emergency'
			else ''
		),
	}
	form = BloodRequestForm(
		request.POST or None,
		initial=initial if request.method == 'GET' else None,
		requester=request.user if request.user.is_authenticated else None,
	)
	if request.method == 'POST' and form.is_valid():
		blood_request = form.save(commit=False)
		blood_request.requester = requester
		blood_request.save()
		refresh_blood_matches()
		return redirect('blood_requests:detail', pk=blood_request.pk)
	return render(request, 'blood_requests/request.html', {
		'form': form,
		'emergency_mode': request.method == 'GET' and initial['priority'] == 'emergency',
	})


def get_public_requester():
	requester, created = User.objects.get_or_create(
		username='public_blood_requester',
		defaults={
			'first_name': 'Public',
			'last_name': 'Blood Request',
			'is_active': False,
		},
	)
	if created:
		requester.set_unusable_password()
		requester.save(update_fields=['password'])
	return requester
