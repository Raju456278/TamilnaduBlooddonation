from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase

from .admin import BloodRequestAdminForm
from .forms import BloodRequestForm
from .models import BloodRequest
from dashboard.models import BloodMatch
from donors.models import Donor


class BloodRequestFormTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='requester', password='secret123')

    def test_coimbatore_mettupalayam_is_valid_taluka_choice(self):
        form = BloodRequestForm(
            data={
                'patient_name': 'Test Patient',
                'blood_group': 'O+',
                'quantity': 2,
                'units': 2,
                'district': 'coimbatore',
                'taluka': 'Mettupalayam',
                'hospital': 'Coimbatore General Hospital',
                'contact_phone': '9876543210',
                'needed_by': '2030-01-01',
                'priority': 'normal',
                'notes': '',
            },
            requester=self.user,
        )

        self.assertTrue(form.is_valid(), form.errors)


    def test_emergency_selection_prefills_one_emergency_request_form(self):
        response = self.client.get(
            '/requests/new/?blood_group=O%2B&district=coimbatore&priority=emergency'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['form'].initial['blood_group'], 'O+')
        self.assertEqual(response.context['form'].initial['district'], 'coimbatore')
        self.assertEqual(response.context['form'].initial['priority'], 'emergency')
        self.assertTrue(response.context['emergency_mode'])
        self.assertContains(response, 'value="O+" selected')
        self.assertContains(response, 'value="coimbatore" selected')
        self.assertContains(response, 'value="emergency" selected')
        self.assertContains(response, 'Your request is not sent yet.')

    def test_guest_can_open_request_list_and_start_a_request(self):
        response = self.client.get('/requests/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Create a request')
        self.assertContains(response, '/requests/new/')

    def test_request_form_submission_stores_selected_data(self):
        response = self.client.post('/requests/new/', {
            'patient_name': 'Emergency Patient',
            'blood_group': 'O+',
            'units': 2,
            'district': 'coimbatore',
            'taluka': 'Mettupalayam',
            'hospital': 'Coimbatore General Hospital',
            'contact_phone': '9876543210',
            'needed_by': '2030-01-01',
            'priority': 'emergency',
            'notes': 'Urgent blood requirement',
        })

        self.assertEqual(response.status_code, 302)
        saved_request = BloodRequest.objects.get(patient_name='Emergency Patient')
        self.assertEqual(saved_request.blood_group, 'O+')
        self.assertEqual(saved_request.district, 'coimbatore')
        self.assertEqual(saved_request.priority, 'emergency')

    def test_submitting_request_automatically_stores_compatible_donor_matches(self):
        donor_user = get_user_model().objects.create_user(username='automatic_match_donor')
        Donor.objects.create(
            user=donor_user,
            donor_name='Automatic Match Donor',
            email='automatic-match@example.com',
            phone='9876543290',
            blood_group='O-',
            district='Coimbatore',
            age=27,
            available=True,
        )

        response = self.client.post('/requests/new/', {
            'patient_name': 'Automatic Match Patient',
            'blood_group': 'O+',
            'units': 1,
            'district': 'coimbatore',
            'taluka': 'Mettupalayam',
            'hospital': 'Coimbatore General Hospital',
            'contact_phone': '9876543210',
            'needed_by': '2030-01-01',
            'priority': 'normal',
            'notes': '',
        })

        self.assertEqual(response.status_code, 302)
        request = BloodRequest.objects.get(patient_name='Automatic Match Patient')
        self.assertTrue(BloodMatch.objects.filter(blood_request=request, donor=Donor.objects.get(user=donor_user)).exists())

    def test_duplicate_active_request_is_rejected(self):
        BloodRequest.objects.create(
            requester=self.user,
            patient_name='Test Patient',
            blood_group='O+',
            units=2,
            quantity=2,
            hospital='Coimbatore General Hospital',
            district='coimbatore',
            taluka='Mettupalayam',
            contact_phone='9876543210',
            needed_by=date(2030, 1, 1),
            status='open',
        )

        form = BloodRequestForm(
            data={
                'patient_name': 'Test Patient',
                'blood_group': 'O+',
                'quantity': 2,
                'units': 2,
                'district': 'coimbatore',
                'taluka': 'Mettupalayam',
                'hospital': 'Coimbatore General Hospital',
                'contact_phone': '9876543210',
                'needed_by': '2030-01-01',
                'priority': 'normal',
                'notes': '',
            },
            requester=self.user,
        )

        self.assertFalse(form.is_valid())
        self.assertIn('already have an active or fulfilled request', str(form.non_field_errors()))

    def test_duplicate_closed_request_can_be_created_again(self):
        BloodRequest.objects.create(
            requester=self.user,
            patient_name='Test Patient',
            blood_group='O+',
            units=2,
            quantity=2,
            hospital='Coimbatore General Hospital',
            district='coimbatore',
            taluka='Mettupalayam',
            contact_phone='9876543210',
            needed_by=date(2030, 1, 1),
            status='closed',
        )

        form = BloodRequestForm(
            data={
                'patient_name': 'Test Patient',
                'blood_group': 'O+',
                'quantity': 2,
                'units': 2,
                'district': 'coimbatore',
                'taluka': 'Mettupalayam',
                'hospital': 'Coimbatore General Hospital',
                'contact_phone': '9876543210',
                'needed_by': '2030-01-01',
                'priority': 'normal',
                'notes': '',
            },
            requester=self.user,
        )

        self.assertTrue(form.is_valid(), form.errors)


class BloodRequestAdminFormTests(TestCase):
    def test_admin_taluka_choices_follow_selected_district(self):
        form = BloodRequestAdminForm(data={'district': 'coimbatore', 'taluka': 'Mettupalayam'})

        self.assertIn(('Mettupalayam', 'Mettupalayam'), form.fields['taluka'].choices)
        self.assertNotIn(('Egmore', 'Egmore'), form.fields['taluka'].choices)

    def test_admin_add_page_uses_taluka_select_and_loads_options_script(self):
        user = get_user_model().objects.create_superuser(username='admin', password='secret123', email='admin@example.com')
        self.client.force_login(user)

        response = self.client.get('/admin/blood_requests/bloodrequest/add/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<select name="taluka"')
        self.assertContains(response, 'js/blood_request_admin.js')
