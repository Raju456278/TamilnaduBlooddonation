from django.contrib.auth.models import Permission, User
from django.core import mail
from django.test import TestCase, override_settings

from hospitals.admin import approve_hospitals, reject_hospitals
from hospitals.models import BloodBank, Hospital, HospitalNotification


class HospitalRegistrationAccessTests(TestCase):
    def test_admin_can_filter_blood_bank_directory_by_district(self):
        chennai_user = User.objects.create_user(
            username='chennai_bank',
            password='pass123',
            is_staff=True,
        )
        coimbatore_user = User.objects.create_user(username='coimbatore_bank', password='pass123')
        chennai_hospital = Hospital.objects.create(
            user=chennai_user,
            name='Chennai Hospital',
            district='chennai',
            phone='9000000001',
            verification_status='approved',
        )
        coimbatore_hospital = Hospital.objects.create(
            user=coimbatore_user,
            name='Coimbatore Hospital',
            district='coimbatore',
            phone='9000000002',
            verification_status='approved',
        )
        BloodBank.objects.create(hospital=chennai_hospital, blood_group='A+', units_available=4)
        BloodBank.objects.create(hospital=coimbatore_hospital, blood_group='A+', units_available=6)

        self.client.force_login(chennai_user)
        response = self.client.get('/hospitals/blood-banks/', {'district': 'chennai'})

        self.assertContains(response, 'Chennai Hospital')
        self.assertNotContains(response, 'Coimbatore Hospital')
        self.assertContains(response, 'selected>chennai</option>')

    def test_hospital_register_link_is_visible_on_home_page_for_authenticated_users(self):
        user = User.objects.create_user(username='hospital_admin', password='pass123', is_staff=True)
        add_hospital_permission = Permission.objects.get(
            content_type__app_label='hospitals', codename='add_hospital',
        )
        user.user_permissions.add(add_hospital_permission)
        self.client.force_login(user)

        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'href="/hospitals/register/"')

    def test_hospital_registration_is_forbidden_without_permission(self):
        user = User.objects.create_user(username='hospital_user', password='pass123')
        self.client.force_login(user)

        response = self.client.get('/hospitals/register/')

        self.assertEqual(response.status_code, 403)

    def test_hospital_registration_is_accessible_with_add_permission(self):
        user = User.objects.create_user(username='hospital_authorized_user', password='pass123')
        add_hospital_permission = Permission.objects.get(
            content_type__app_label='hospitals', codename='add_hospital',
        )
        user.user_permissions.add(add_hospital_permission)
        self.client.force_login(user)

        response = self.client.get('/hospitals/register/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Register hospital')
        self.assertContains(response, 'Hospital Type')

    def test_staff_admin_can_open_hospital_registration(self):
        user = User.objects.create_user(username='staff_hospital_admin', password='pass123', is_staff=True)
        self.client.force_login(user)

        response = self.client.get('/hospitals/register/')

        self.assertEqual(response.status_code, 200)

    def test_home_page_shows_partner_links_but_customer_cannot_access_workflows(self):
        user = User.objects.create_user(username='hospital_home_user', password='pass123')
        self.client.force_login(user)

        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Blood banks')
        self.assertContains(response, 'Register hospital')
        self.assertContains(response, 'href="/hospitals/blood-banks/"')
        self.assertNotContains(response, 'href="/hospitals/register/"')
        self.assertNotContains(response, 'href="/hospitals/dashboard/"')
        self.assertEqual(self.client.get('/hospitals/register/').status_code, 403)
        self.assertEqual(self.client.get('/hospitals/dashboard/').status_code, 403)

    def test_customer_cannot_open_partner_dashboard_or_inventory_update(self):
        user = User.objects.create_user(username='ordinary_customer', password='pass123')
        self.client.force_login(user)

        for url in ('/hospitals/dashboard/', '/hospitals/blood-bank/update/'):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 403)

    def test_admin_granted_view_permission_allows_partner_dashboard(self):
        user = User.objects.create_user(username='partner_view_grantee', password='pass123')
        view_hospital_permission = Permission.objects.get(
            content_type__app_label='hospitals', codename='view_hospital',
        )
        user.user_permissions.add(view_hospital_permission)
        self.client.force_login(user)

        response = self.client.get('/hospitals/dashboard/')

        self.assertEqual(response.status_code, 200)

    def test_linked_hospital_account_can_open_own_partner_dashboard(self):
        user = User.objects.create_user(username='linked_hospital_partner', password='pass123')
        Hospital.objects.create(
            user=user,
            name='Linked Partner Hospital',
            district='chennai',
            phone='9000000000',
        )
        self.client.force_login(user)

        response = self.client.get('/hospitals/dashboard/')

        self.assertEqual(response.status_code, 200)

    def test_home_page_shows_hospital_registration_cta_for_anonymous_users(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Hospital')
        self.assertContains(response, '/accounts/login/')

    def test_donor_request_and_blood_bank_directory_are_public(self):
        response = self.client.get('/donors/')
        self.assertEqual(response.status_code, 200)

        response = self.client.get('/requests/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Create a request')

        response = self.client.get('/hospitals/blood-banks/')
        self.assertEqual(response.status_code, 200)

    def test_hospital_registration_can_create_hospital_record(self):
        user = User.objects.create_user(username='hospital_stock_user', password='pass123')
        add_hospital_permission = Permission.objects.get(
            content_type__app_label='hospitals', codename='add_hospital',
        )
        user.user_permissions.add(add_hospital_permission)
        self.client.force_login(user)

        response = self.client.post('/hospitals/register/', {
            'hospital_id': 'H-1001',
            'name': 'City Care Hospital',
            'centre_type': 'private',
            'address': 'Anna Salai',
            'district': 'coimbatore',
            'phone': '9876543210',
            'email': 'care@example.com',
        })

        self.assertEqual(response.status_code, 302)
        self.assertEqual(user.hospital_profile.hospital_id, 'H-1001')
        self.assertEqual(user.hospital_profile.centre_type, 'private')
        self.assertTrue(user.hospital_profile.notifications.filter(status='pending').exists())

    def test_hospital_can_update_id_name_and_type(self):
        user = User.objects.create_user(username='hospital_details_editor', password='pass123')
        hospital = Hospital.objects.create(
            user=user,
            hospital_id='H-OLD-01',
            name='Old Hospital Name',
            centre_type='public',
            address='Old address',
            district='namakkal',
            phone='9876543210',
            email='hospital@example.com',
            verification_status='approved',
        )
        self.client.force_login(user)

        page = self.client.get('/hospitals/register/')
        self.assertContains(page, 'Update hospital details')
        self.assertContains(page, 'Save changes')

        response = self.client.post('/hospitals/register/', {
            'hospital_id': 'H-NEW-02',
            'name': 'Updated Hospital Name',
            'centre_type': 'private',
            'verification_status': 'rejected',
            'address': 'New address',
            'district': 'namakkal',
            'phone': '9876543210',
            'email': 'hospital@example.com',
        })

        self.assertRedirects(response, '/hospitals/dashboard/')
        hospital.refresh_from_db()
        self.assertEqual(hospital.hospital_id, 'H-NEW-02')
        self.assertEqual(hospital.name, 'Updated Hospital Name')
        self.assertEqual(hospital.centre_type, 'private')
        self.assertEqual(hospital.verification_status, 'approved')

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_admin_can_change_verification_status_from_hospital_form(self):
        admin_user = User.objects.create_superuser(
            username='hospital_status_admin', email='staff@example.com', password='pass123',
        )
        owner = User.objects.create_user(username='hospital_status_owner', password='pass123')
        hospital = Hospital.objects.create(
            user=owner,
            hospital_id='H-STATUS-01',
            name='Status Test Centre',
            centre_type='public',
            address='Old address',
            district='namakkal',
            phone='9876543210',
            email='status-test@example.com',
            verification_status='pending',
        )
        self.client.force_login(admin_user)
        url = f'/admin/hospitals/hospital/{hospital.pk}/change/'

        page = self.client.get(url)
        self.assertContains(page, 'Verification Status')

        response = self.client.post(url, {
            'hospital_id': hospital.hospital_id,
            'name': hospital.name,
            'centre_type': hospital.centre_type,
            'address': hospital.address,
            'district': hospital.district,
            'phone': hospital.phone,
            'email': hospital.email,
            'verification_status': 'approved',
            '_save': 'Save',
        })

        self.assertEqual(response.status_code, 302)
        hospital.refresh_from_db()
        self.assertEqual(hospital.verification_status, 'approved')
        self.assertTrue(HospitalNotification.objects.filter(hospital=hospital, status='approved').exists())
        self.assertEqual(len(mail.outbox), 1)

    def test_staff_hospital_admin_form_has_centre_details_only(self):
        staff_user = User.objects.create_user(username='inventory_staff', password='pass123', is_staff=True)
        self.client.force_login(staff_user)

        response = self.client.get('/admin/hospitals/hospital/add/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Hospital Type')
        self.assertContains(response, 'Hospital Name')
        self.assertContains(response, 'Hospital ID')
        self.assertContains(response, 'Address')
        self.assertContains(response, 'District')
        self.assertNotContains(response, 'name="user"')
        self.assertNotContains(response, 'name="blood_inventory-0-blood_group"')

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_admin_actions_can_approve_or_reject_hospitals_and_create_notifications(self):
        user = User.objects.create_user(username='hospital_admin_action', password='pass123')
        hospital = Hospital.objects.create(
            user=user,
            hospital_id='H-ADMIN-01',
            name='Admin Review Hospital',
            district='madurai',
            phone='9999999999',
            email='admin-review@example.com',
            verification_status='pending',
        )

        approve_hospitals(None, None, Hospital.objects.filter(pk=hospital.pk))
        hospital.refresh_from_db()
        self.assertEqual(hospital.verification_status, 'approved')
        self.assertTrue(HospitalNotification.objects.filter(hospital=hospital, status='approved').exists())
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('approved', mail.outbox[0].subject.lower())

        reject_hospitals(None, None, Hospital.objects.filter(pk=hospital.pk))
        hospital.refresh_from_db()
        self.assertEqual(hospital.verification_status, 'rejected')
        self.assertTrue(HospitalNotification.objects.filter(hospital=hospital, status='rejected').exists())

    def test_approved_hospital_can_access_blood_bank_update_form(self):
        user = User.objects.create_user(username='approved_hospital_user', password='pass123')
        Hospital.objects.create(
            user=user,
            hospital_id='H-APPROVED-01',
            name='Approved Hospital',
            district='chengalpattu',
            phone='8888888888',
            verification_status='approved',
        )
        self.client.force_login(user)

        response = self.client.get('/hospitals/blood-bank/update/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Update Blood Bank')
        self.assertNotContains(response, 'Blood Group')
        self.assertNotContains(response, 'Units Available')
        self.assertNotContains(response, 'Update Inventory')

    def test_pending_or_rejected_hospital_cannot_access_blood_bank_update_form(self):
        for status in ['pending', 'rejected']:
            with self.subTest(status=status):
                user = User.objects.create_user(username=f'{status}_hospital_user', password='pass123')
                Hospital.objects.create(
                    user=user,
                    hospital_id=f'H-{status.upper()}-01',
                    name=f'{status.title()} Hospital',
                    district='trichy',
                    phone='7777777777',
                    verification_status=status,
                )
                self.client.force_login(user)

                response = self.client.get('/hospitals/blood-bank/update/')

                self.assertEqual(response.status_code, 302)
                self.assertRedirects(response, '/hospitals/dashboard/')
