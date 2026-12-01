import json
import logging
import time
import urllib.error
import urllib.parse
import urllib.request

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import DonorForm, normalize_phone_number, phone_number_variants
from .models import Donor

logger = logging.getLogger(__name__)


def donor_list(request):
    available_donors = Donor.objects.filter(available=True)
    donors = available_donors
    selected_group = request.GET.get('blood_group', '')
    selected_district = request.GET.get('district', '')
    if selected_group:
        donors = donors.filter(blood_group=selected_group)
    if selected_district:
        donors = donors.filter(district=selected_district)
    return render(request, 'donors/donor_list.html', {
        'donors': donors,
        'available_donor_count': available_donors.count(),
        'filtered_donor_count': donors.count(),
        'blood_groups': Donor.BLOOD_GROUPS,
        'districts': Donor.DISTRICTS,
        'selected_group': selected_group,
        'selected_district': selected_district,
    })


def donor_detail(request, pk):
    return render(request, 'donors/donor_detail.html', {'donor': get_object_or_404(Donor, pk=pk)})


def donor_register(request):
    existing_donor = getattr(request.user, 'donor_profile', None)
    form = DonorForm(
        request.POST or None,
        instance=existing_donor,
        initial={'email': request.user.email}
        if request.user.is_authenticated and not existing_donor else None,
    )
    if request.method == 'POST' and form.is_valid():
        phone = form.cleaned_data['phone']
        verified_phone = request.session.get('donor_phone_verified')
        verified_until = request.session.get('donor_phone_verified_until', 0)
        if verified_phone != phone or time.time() >= verified_until:
            form.add_error('phone', 'Verify this phone number before registering. Request a new code if it has expired.')
        else:
            donor = form.save(commit=False)
            if request.user.is_authenticated:
                donor.user = request.user
                if donor.email and donor.email != request.user.email:
                    request.user.email = donor.email
                    request.user.save(update_fields=['email'])
            else:
                donor.user = None
            donor.save()
            request.session.pop('donor_phone_verified', None)
            request.session.pop('donor_phone_verified_until', None)
            return redirect('donors:detail', pk=donor.pk)

    return render(request, 'donors/donor_register.html', {'form': form})


@login_required
def donation_history(request):
    return render(request, 'donors/donation_history.html', {'donor': getattr(request.user, 'donor_profile', None)})


def msg91_otp_request(method, parameters, body=None):
    endpoint = 'https://control.msg91.com/api/v5/otp'
    query = urllib.parse.urlencode(parameters)
    request = urllib.request.Request(
        f'{endpoint}?{query}',
        data=json.dumps(body).encode() if body is not None else None,
        headers={
            'authkey': settings.MSG91_AUTH_KEY,
            'Content-Type': 'application/json',
        },
        method=method,
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        result = json.loads(response.read().decode())
    if not isinstance(result, dict):
        raise ValueError('MSG91 returned an invalid response')
    return result


def send_msg91_otp(phone):
    return msg91_otp_request('POST', {
        'mobile': phone.lstrip('+'),
        'template_id': settings.MSG91_OTP_TEMPLATE_ID,
        'otp_length': 4,
        'otp_expiry': 5,
        'realTimeResponse': 1,
    }, body={})


def verify_msg91_otp(phone, otp):
    return msg91_otp_request('GET', {
        'otp': otp,
        'mobile': phone.lstrip('+'),
    })


@require_POST
def send_phone_otp(request):
    try:
        phone = normalize_phone_number(request.POST.get('phone', ''))
    except ValidationError as error:
        return JsonResponse({'success': False, 'message': error.messages[0]}, status=400)

    existing_donor = getattr(request.user, 'donor_profile', None) if request.user.is_authenticated else None
    if Donor.objects.filter(
        phone__in=phone_number_variants(phone),
    ).exclude(pk=getattr(existing_donor, 'pk', None)).exists():
        return JsonResponse({'success': False, 'message': 'This phone number is already registered.'}, status=409)

    if not settings.MSG91_AUTH_KEY or not settings.MSG91_OTP_TEMPLATE_ID:
        return JsonResponse({
            'success': False,
            'message': 'SMS delivery is not configured. Set MSG91_AUTH_KEY and MSG91_OTP_TEMPLATE_ID in the project .env file.',
        }, status=503)

    try:
        result = send_msg91_otp(phone)
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        logger.warning('Unable to send donor phone verification code through MSG91.')
        return JsonResponse({'success': False, 'message': 'Unable to send the code right now. Please try again.'}, status=503)
    if result.get('type') != 'success' or not result.get('request_id'):
        logger.warning('MSG91 did not accept a donor phone verification request.')
        return JsonResponse({'success': False, 'message': 'Unable to send the code right now. Please try again.'}, status=503)

    request.session['donor_msg91_request_id'] = result['request_id']
    request.session['donor_otp_phone'] = phone
    request.session['donor_otp_expires_at'] = time.time() + 300
    request.session.pop('donor_phone_verified', None)
    request.session.pop('donor_phone_verified_until', None)
    return JsonResponse({'success': True, 'message': 'Code sent. It is valid for 5 minutes.'})


@require_POST
def verify_phone_otp(request):
    try:
        phone = normalize_phone_number(request.POST.get('phone', ''))
    except ValidationError as error:
        return JsonResponse({'success': False, 'message': error.messages[0]}, status=400)
    entered_otp = request.POST.get('otp', '').strip()
    otp_phone = request.session.get('donor_otp_phone')
    expires_at = request.session.get('donor_otp_expires_at', 0)
    if not request.session.get('donor_msg91_request_id'):
        return JsonResponse({'success': False, 'message': 'Request a new verification code.'}, status=400)
    if time.time() >= expires_at:
        request.session.pop('donor_msg91_request_id', None)
        request.session.pop('donor_otp_phone', None)
        request.session.pop('donor_otp_expires_at', None)
        return JsonResponse({'success': False, 'message': 'The code has expired. Request a new code.'}, status=400)
    if phone != otp_phone:
        return JsonResponse({'success': False, 'message': 'Request a code for this phone number.'}, status=400)
    if len(entered_otp) != 4 or not entered_otp.isdigit():
        return JsonResponse({'success': False, 'message': 'Enter the 4-digit verification code.'}, status=400)

    try:
        result = verify_msg91_otp(phone, entered_otp)
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        logger.warning('Unable to verify donor phone verification code through MSG91.')
        return JsonResponse({'success': False, 'message': 'Unable to verify the code right now. Please try again.'}, status=503)
    if result.get('type') != 'success':
        return JsonResponse({'success': False, 'message': 'Incorrect or expired code. Please try again or request a new code.'}, status=400)

    request.session['donor_phone_verified'] = phone
    request.session['donor_phone_verified_until'] = expires_at
    request.session.pop('donor_msg91_request_id', None)
    request.session.pop('donor_otp_phone', None)
    request.session.pop('donor_otp_expires_at', None)
    return JsonResponse({'success': True, 'message': 'Phone number verified successfully.'})
	