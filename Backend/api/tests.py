from django.contrib.auth.models import User
from django.test import TestCase, override_settings

from blood_requests.models import BloodRequest
from donors.models import Donor
from hospitals.models import Hospital


class PublicApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='api-requester')

    def test_donor_directory_filters_available_donors_without_exposing_contact_details(self):
        Donor.objects.create(
            donor_name='Public donor',
            email='donor@example.com',
            phone='+919876543210',
            blood_group='O+',
            district='Chennai',
            age=25,
            available=True,
        )
        Donor.objects.create(
            donor_name='Unavailable donor',
            email='unavailable@example.com',
            blood_group='O+',
            district='Chennai',
            age=30,
            available=False,
        )

        response = self.client.get('/api/v1/donors/?blood_group=O%2B&district=chennai')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
        self.assertEqual(response.json()[0]['name'], 'Public donor')
        self.assertEqual(response.json()[0]['district_name'], 'Chennai')
        self.assertNotIn('phone', response.json()[0])
        self.assertNotIn('email', response.json()[0])

    def test_request_directory_only_returns_open_requests(self):
        BloodRequest.objects.create(
            requester=self.user,
            patient_name='Open patient',
            blood_group='A+',
            units=1,
            quantity=1,
            hospital='Chennai Hospital',
            district='chennai',
            taluka='Egmore',
            contact_phone='9876543210',
            needed_by='2030-01-01',
            status='open',
        )
        BloodRequest.objects.create(
            requester=self.user,
            patient_name='Closed patient',
            blood_group='A+',
            units=1,
            quantity=1,
            hospital='Chennai Hospital',
            district='chennai',
            taluka='Egmore',
            contact_phone='9876543210',
            needed_by='2030-01-01',
            status='closed',
        )

        response = self.client.get('/api/v1/requests/?district=CHENNAI')

        self.assertEqual(response.status_code, 200)
        self.assertEqual([item['patient_name'] for item in response.json()], ['Open patient'])

    def test_blood_bank_directory_only_returns_approved_centres(self):
        Hospital.objects.create(
            name='Approved centre',
            district='chennai',
            verification_status='approved',
        )
        Hospital.objects.create(
            name='Pending centre',
            district='chennai',
            verification_status='pending',
        )

        response = self.client.get('/api/v1/blood-banks/?district=Chennai')

        self.assertEqual(response.status_code, 200)
        self.assertEqual([item['name'] for item in response.json()], ['Approved centre'])

    @override_settings(CORS_ALLOWED_ORIGINS=['https://frontend.example'])
    def test_api_allows_the_configured_frontend_origin(self):
        response = self.client.get(
            '/api/v1/stats/',
            HTTP_ORIGIN='https://frontend.example',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response['Access-Control-Allow-Origin'],
            'https://frontend.example',
        )
