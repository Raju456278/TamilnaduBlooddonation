from django.contrib.auth.models import User
from django.test import TestCase

from hospitals.models import Hospital


class BloodBankDirectoryTests(TestCase):
    def setUp(self):
        admin_user = User.objects.create_user(
            username='site_admin',
            password='pass123',
            is_staff=True,
        )
        self.client.force_login(admin_user)
        Hospital.objects.create(
            name='Chennai Blood Centre',
            centre_type='public',
            district='chennai',
            address='Anna Salai, Chennai',
            phone='9000000001',
            verification_status='approved',
        )
        Hospital.objects.create(
            name='Coimbatore Blood Centre',
            centre_type='private',
            district='coimbatore',
            address='Avinashi Road, Coimbatore',
            phone='9000000002',
            verification_status='approved',
        )
        Hospital.objects.create(
            name='Pending Blood Centre',
            centre_type='private',
            district='chennai',
            verification_status='pending',
        )

    def test_customer_can_access_public_directory_from_footer(self):
        customer = User.objects.create_user(username='customer', password='pass123')
        self.client.force_login(customer)
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Blood banks')
        self.assertContains(response, 'Register hospital')
        self.assertContains(response, 'href="/hospitals/blood-banks/"')
        self.assertNotContains(response, 'href="/hospitals/register/"')

    def test_footer_links_to_partner_tools_for_admins(self):
        response = self.client.get('/')

        self.assertContains(response, 'href="/hospitals/blood-banks/">Blood banks</a>')
        self.assertContains(response, 'href="/hospitals/register/">Register hospital</a>')

    def test_customer_can_open_blood_bank_directory(self):
        customer = User.objects.create_user(username='directory_customer', password='pass123')
        self.client.force_login(customer)
        response = self.client.get('/hospitals/blood-banks/')

        self.assertEqual(response.status_code, 200)

    def test_anonymous_visitor_can_open_blood_bank_directory(self):
        self.client.logout()
        response = self.client.get('/hospitals/blood-banks/')

        self.assertEqual(response.status_code, 200)

    def test_directory_lists_verified_centres_and_their_details(self):
        response = self.client.get('/hospitals/blood-banks/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Chennai Blood Centre')
        self.assertContains(response, '9000000001')
        self.assertContains(response, 'Anna Salai, Chennai')
        self.assertContains(response, 'Government centre')
        self.assertContains(response, 'Coimbatore Blood Centre')
        self.assertNotContains(response, 'Pending Blood Centre')

    def test_directory_filters_centres_by_district(self):
        response = self.client.get('/hospitals/blood-banks/', {'district': 'chennai'})

        self.assertContains(response, 'Chennai Blood Centre')
        self.assertNotContains(response, 'Coimbatore Blood Centre')
        self.assertContains(response, 'value="chennai" selected')

    def test_directory_rejects_unknown_district_without_showing_all_centres(self):
        response = self.client.get('/hospitals/blood-banks/', {'district': 'unknown'})

        self.assertContains(response, 'Please select a valid Tamil Nadu district.')
        self.assertNotContains(response, 'Chennai Blood Centre')
        self.assertNotContains(response, 'Coimbatore Blood Centre')
