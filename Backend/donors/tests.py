import importlib
import json
import os
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

from django.contrib.auth.models import User
from django.test import override_settings
from django.test import TestCase

import tamilnadu_blood_donation.settings as app_settings
from .forms import DonorForm
from .models import Donor


@override_settings(
    MSG91_AUTH_KEY='test-msg91-auth-key',
    MSG91_OTP_TEMPLATE_ID='template-123',
)
class DonorRegistrationTests(TestCase):
    def setUp(self):
        self.msg91_sender = patch(
            'donors.views.send_msg91_otp',
            return_value={'type': 'success', 'request_id': 'request-123'},
        )
        self.mock_msg91_sender = self.msg91_sender.start()
        self.msg91_verifier = patch(
            'donors.views.verify_msg91_otp',
            return_value={'type': 'success', 'message': 'OTP verified success'},
        )
        self.mock_msg91_verifier = self.msg91_verifier.start()
        self.addCleanup(self.msg91_sender.stop)
        self.addCleanup(self.msg91_verifier.stop)

    def request_otp(self, phone='9876543210'):
        response = self.client.post('/donors/send-phone-otp/', {'phone': phone})
        self.assertEqual(response.status_code, 200, response.content)
        self.assertTrue(response.json()['success'])
        self.assertEqual(
            self.mock_msg91_sender.call_args.args,
            ('+919876543210',),
        )
        return '1234'

    def test_donor_name_field_is_in_form(self):
        self.assertIn('donor_name', DonorForm.base_fields)

    def test_donor_form_contains_expected_fields(self):
        form = DonorForm()
        self.assertIn('email', form.fields)
        self.assertIn('phone', form.fields)
        self.assertIn('blood_group', form.fields)
        self.assertIn('district', form.fields)
        self.assertIn('age', form.fields)
        self.assertTrue(form.fields['phone'].required)

    def test_msg91_send_request_uses_template_and_four_digit_expiry(self):
        self.msg91_sender.stop()
        try:
            from .views import send_msg91_otp

            with patch('donors.views.urllib.request.urlopen') as urlopen:
                response = urlopen.return_value.__enter__.return_value
                response.read.return_value = b'{"type":"success","request_id":"request-123"}'
                send_msg91_otp('+919876543210')

            request = urlopen.call_args.args[0]
            query = parse_qs(urlparse(request.full_url).query)
            self.assertEqual(request.method, 'POST')
            self.assertEqual(query['mobile'], ['919876543210'])
            self.assertEqual(query['template_id'], ['template-123'])
            self.assertEqual(query['otp_length'], ['4'])
            self.assertEqual(query['otp_expiry'], ['5'])
            self.assertEqual(query['realTimeResponse'], ['1'])
            self.assertEqual(request.get_header('Authkey'), 'test-msg91-auth-key')
            self.assertEqual(json.loads(request.data.decode()), {})
        finally:
            self.mock_msg91_sender = self.msg91_sender.start()

    def test_msg91_verify_request_uses_otp_and_phone(self):
        self.msg91_verifier.stop()
        try:
            from .views import verify_msg91_otp

            with patch('donors.views.urllib.request.urlopen') as urlopen:
                response = urlopen.return_value.__enter__.return_value
                response.read.return_value = b'{"type":"success","message":"OTP verified success"}'
                verify_msg91_otp('+919876543210', '1234')

            request = urlopen.call_args.args[0]
            query = parse_qs(urlparse(request.full_url).query)
            self.assertEqual(request.method, 'GET')
            self.assertEqual(query['mobile'], ['919876543210'])
            self.assertEqual(query['otp'], ['1234'])
            self.assertEqual(request.get_header('Authkey'), 'test-msg91-auth-key')
        finally:
            self.mock_msg91_verifier = self.msg91_verifier.start()

    def test_email_field_is_in_form(self):
        self.assertIn('email', DonorForm.base_fields)

    def test_display_name_falls_back_to_user_name(self):
        user = User.objects.create_user(username='donor01', first_name='Asha', last_name='Nair', email='asha@example.com')
        donor = Donor.objects.create(user=user, donor_name='Donor', email='asha@example.com', phone='9876543210', blood_group='O+', district='Chennai')

        self.assertEqual(donor.display_name(), 'Asha Nair')

    def test_guest_can_open_donor_registration_form(self):
        response = self.client.get('/donors/register/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Register as a donor')
        self.assertContains(response, 'Send phone verification code')
        self.assertContains(response, '4-digit verification code')
        self.assertNotContains(response, 'Send verification code to email')

    def test_registration_requires_phone_verification(self):
        response = self.client.post('/donors/register/', {
            'donor_name': 'Malar Selvi',
            'email': 'malar@example.com',
            'phone': '9876543210',
            'blood_group': 'O+',
            'district': 'Chennai',
            'age': '25',
            'available': 'on',
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Donor.objects.filter(email='malar@example.com').exists())
        self.assertContains(response, 'Verify this phone number before registering.')

    def test_logged_in_user_must_verify_phone_before_registering(self):
        user = User.objects.create_user(username='donor_account', password='pass123')
        self.client.force_login(user)
        response = self.client.post('/donors/register/', {
            'donor_name': 'Donor Account',
            'email': 'account@example.com',
            'phone': '9876543212',
            'blood_group': 'A+',
            'district': 'Chennai',
            'age': '25',
            'available': 'on',
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Donor.objects.filter(user=user).exists())

    def test_guest_can_register_after_phone_otp_verification(self):
        otp = self.request_otp()
        verified = self.client.post('/donors/verify-phone-otp/', {
            'phone': '9876543210',
            'otp': otp,
        })
        self.assertEqual(verified.status_code, 200)
        self.assertTrue(verified.json()['success'])
        self.mock_msg91_verifier.assert_called_once_with('+919876543210', otp)

        response = self.client.post('/donors/register/', {
            'donor_name': 'Malar Selvi',
            'email': 'malar@example.com',
            'phone': '9876543210',
            'blood_group': 'O+',
            'district': 'Chennai',
            'age': '25',
            'available': 'on',
        })

        self.assertEqual(response.status_code, 302)
        donor = Donor.objects.get(email='malar@example.com')
        self.assertIsNone(donor.user)
        self.assertEqual(donor.display_name(), 'Malar Selvi')

    def test_duplicate_phone_cannot_request_otp(self):
        Donor.objects.create(email='taken@example.com', phone='9876543211', blood_group='O+', district='Chennai')

        response = self.client.post('/donors/send-phone-otp/', {'phone': '9876543211'})

        self.assertEqual(response.status_code, 409)
        self.assertFalse(response.json()['success'])
        self.mock_msg91_sender.assert_not_called()

    def test_invalid_phone_cannot_request_otp(self):
        response = self.client.post('/donors/send-phone-otp/', {'phone': 'not a phone'})

        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.json()['success'])
        self.mock_msg91_sender.assert_not_called()

    def test_code_is_bound_to_the_requested_phone_number(self):
        otp = self.request_otp()

        response = self.client.post('/donors/verify-phone-otp/', {
            'phone': '9876543212',
            'otp': otp,
        })

        self.assertEqual(response.status_code, 400)
        self.assertIn('Request a code for this phone number.', response.json()['message'])

    def test_msg91_send_failure_is_returned_to_the_user(self):
        self.mock_msg91_sender.side_effect = OSError('MSG91 is unavailable')

        response = self.client.post('/donors/send-phone-otp/', {'phone': '9876543210'})

        self.assertEqual(response.status_code, 503)
        self.assertIn('Unable to send the code', response.json()['message'])
        self.assertNotIn('donor_msg91_request_id', self.client.session)
        self.assertNotIn('donor_otp', self.client.session)

    def test_msg91_send_rejection_does_not_create_otp_session(self):
        self.mock_msg91_sender.return_value = {
            'type': 'error',
            'message': 'Invalid template',
        }

        response = self.client.post('/donors/send-phone-otp/', {'phone': '9876543210'})

        self.assertEqual(response.status_code, 503)
        self.assertNotIn('donor_msg91_request_id', self.client.session)

    def test_msg91_rejected_code_cannot_verify_phone(self):
        self.mock_msg91_verifier.return_value = {'type': 'error', 'message': 'Invalid OTP'}
        self.request_otp()

        response = self.client.post('/donors/verify-phone-otp/', {
            'phone': '9876543210',
            'otp': '1234',
        })

        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.json()['success'])
        self.assertNotIn('donor_phone_verified', self.client.session)

    @override_settings(MSG91_AUTH_KEY='', MSG91_OTP_TEMPLATE_ID='')
    def test_otp_request_reports_missing_sms_configuration(self):
        response = self.client.post('/donors/send-phone-otp/', {'phone': '9876543210'})

        self.assertEqual(response.status_code, 503)
        self.assertIn('MSG91_AUTH_KEY and MSG91_OTP_TEMPLATE_ID', response.json()['message'])

    def test_resending_otp_replaces_previous_code(self):
        first_otp = self.request_otp()
        second_otp = self.request_otp()
        self.mock_msg91_verifier.side_effect = [
            {'type': 'error', 'message': 'Invalid OTP'},
            {'type': 'success', 'message': 'OTP verified success'},
        ]

        old_code_response = self.client.post('/donors/verify-phone-otp/', {
            'phone': '9876543210', 'otp': first_otp,
        })
        new_code_response = self.client.post('/donors/verify-phone-otp/', {
            'phone': '9876543210', 'otp': second_otp,
        })

        self.assertEqual(old_code_response.status_code, 400)
        self.assertEqual(new_code_response.status_code, 200)
        self.assertTrue(new_code_response.json()['success'])

    def test_expired_otp_cannot_verify_or_register(self):
        with patch('donors.views.time.time', return_value=1000):
            self.request_otp()
        with patch('donors.views.time.time', return_value=1301):
            response = self.client.post('/donors/verify-phone-otp/', {
                'phone': '9876543210', 'otp': '1234',
            })

        self.assertEqual(response.status_code, 400)
        self.assertIn('expired', response.json()['message'])

    def test_verified_phone_must_still_be_unexpired_at_registration(self):
        with patch('donors.views.time.time', return_value=1000):
            self.request_otp()
        with patch('donors.views.time.time', return_value=1001):
            self.client.post('/donors/verify-phone-otp/', {
                'phone': '9876543210', 'otp': '1234',
            })

        with patch('donors.views.time.time', return_value=1301):
            response = self.client.post('/donors/register/', {
                'donor_name': 'Malar Selvi',
                'email': 'malar@example.com',
                'phone': '9876543210',
                'blood_group': 'O+',
                'district': 'Chennai',
                'age': '25',
                'available': 'on',
            })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Donor.objects.filter(email='malar@example.com').exists())
        self.assertContains(response, 'Verify this phone number before registering.')

    def test_donor_below_minimum_eligible_age_is_rejected(self):
        response = self.client.post('/donors/register/', {
            'donor_name': 'Young Donor',
            'email': 'young@example.com',
            'phone': '9876543213',
            'blood_group': 'B+',
            'district': 'Chennai',
            'age': '17',
            'available': 'on',
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Donor.objects.filter(email='young@example.com').exists())
        self.assertContains(response, 'Donors must be 18 to 65 years old.')

    def test_email_settings_load_standard_gmail_environment_variables(self):
        original_user = os.environ.get('EMAIL_HOST_USER')
        original_password = os.environ.get('EMAIL_HOST_PASSWORD')
        os.environ['EMAIL_HOST_USER'] = 'test@gmail.com'
        os.environ['EMAIL_HOST_PASSWORD'] = 'test-app-password'

        try:
            importlib.reload(app_settings)
            self.assertEqual(app_settings.EMAIL_HOST_USER, 'test@gmail.com')
            self.assertEqual(app_settings.EMAIL_HOST_PASSWORD, 'test-app-password')
        finally:
            if original_user is None:
                os.environ.pop('EMAIL_HOST_USER', None)
            else:
                os.environ['EMAIL_HOST_USER'] = original_user

            if original_password is None:
                os.environ.pop('EMAIL_HOST_PASSWORD', None)
            else:
                os.environ['EMAIL_HOST_PASSWORD'] = original_password

            importlib.reload(app_settings)


class DonorListTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='available_donor', first_name='Asha')
        Donor.objects.create(
            user=self.user,
            email='asha@example.com',
            phone='9876543210',
            blood_group='O+',
            district='Chennai',
            age=25,
        )
        self.client.force_login(self.user)

    def test_list_shows_available_count(self):
        response = self.client.get('/donors/')

        self.assertContains(response, '1 available donor')
        self.assertNotContains(response, 'No matching donors found.')

    def test_filter_shows_empty_state_when_no_donor_matches(self):
        response = self.client.get('/donors/', {'blood_group': 'AB-'})

        self.assertContains(response, 'No matching donors found. Try another blood group.')
        self.assertContains(response, '1 available donor')

    def test_district_filter_shows_only_matching_donors(self):
        other_user = User.objects.create_user(username='coimbatore_donor', first_name='Bala')
        Donor.objects.create(
            user=other_user,
            email='bala@example.com',
            phone='9876543211',
            blood_group='O+',
            district='Coimbatore',
            age=29,
        )

        response = self.client.get('/donors/', {'district': 'Chennai'})

        self.assertContains(response, 'Asha')
        self.assertNotContains(response, 'Bala')
        self.assertContains(response, 'selected>Chennai</option>')
