from datetime import date, timedelta

from django.contrib.auth.models import User
from django.test import TestCase

from blood_requests.models import BloodRequest
from dashboard.forms import BloodMatchAdminForm
from dashboard.matching import refresh_blood_matches
from dashboard.models import BloodMatch, CustomerFeedback
from dashboard.views import get_dashboard_stats
from donors.models import Donation, Donor
from hospitals.models import BloodBank, Hospital


class DashboardSummaryTests(TestCase):
    def test_root_wsgi_entrypoint_loads_django_application(self):
        import wsgi

        self.assertTrue(callable(wsgi.application))

    def test_home_and_about_use_real_donation_and_patient_photos(self):
        home_response = self.client.get('/')
        about_response = self.client.get('/about/')

        self.assertEqual(home_response.status_code, 200)
        self.assertEqual(about_response.status_code, 200)
        self.assertContains(home_response, 'class="photo-hero-image"')
        self.assertContains(home_response, 'alt="Two men donating blood at a medical facility"')
        self.assertContains(about_response, 'class="about-photo-image"')
        self.assertContains(about_response, 'class="story-panel-image"')
        self.assertContains(about_response, 'class="impact-panel-image"')
        self.assertContains(about_response, 'alt="A person comforting a patient in a hospital"')

    def test_home_does_not_link_to_obsolete_blood_bank_route(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'href="/hospitals/blood-bank/">Blood Banks</a>')

    def test_home_page_links_to_public_blood_bank_directory(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<h3>Blood Banks</h3>')
        self.assertContains(response, 'href="/hospitals/blood-banks/"')

    def test_home_emergency_card_uses_one_prefill_shortcut(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'href="#emergency-request"')
        self.assertContains(response, 'id="emergency-request"')
        self.assertContains(response, 'name="priority" value="emergency"')
        self.assertContains(response, 'no alert or request is sent until you review and submit it')

    def test_authenticated_home_shows_username_and_profile_link(self):
        user = User.objects.create_user(username='home_user', password='pass123')
        self.client.force_login(user)

        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Welcome, home_user!')
        self.assertContains(response, 'Signed in as <strong>home_user</strong>.')
        self.assertContains(response, 'href="/accounts/profile/"')
        self.assertContains(response, 'Logout')

    def test_home_page_omits_district_availability_section(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'coverage-section')
        self.assertNotContains(response, 'data-donors=')
        self.assertNotContains(response, 'data-requests=')

    def test_home_page_shows_public_contact_details(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Contact us')
        self.assertContains(response, '8838179383')
        self.assertContains(response, 'support@tamilnadublooddonation.org')
        self.assertContains(response, 'Tamil Nadu, India')

    def test_footer_policy_links_point_to_real_pages(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'href="/privacy-policy/"')
        self.assertContains(response, 'href="/terms-and-conditions/"')

        privacy_response = self.client.get('/privacy-policy/')
        self.assertEqual(privacy_response.status_code, 200)
        self.assertContains(privacy_response, 'Privacy Policy')

        terms_response = self.client.get('/terms-and-conditions/')
        self.assertEqual(terms_response.status_code, 200)
        self.assertContains(terms_response, 'Terms & Conditions')

    def test_public_footer_does_not_show_admin_login_link(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'Admin login')

    def test_dashboard_stats_include_all_required_totals(self):
        donor_user = User.objects.create_user(username='donor_user', email='donor@example.com', password='pass123')
        active_user = User.objects.create_user(username='active_user', email='active@example.com', password='pass123')
        hospital_a = Hospital.objects.create(user=User.objects.create_user(username='hospital_a', email='a@example.com', password='pass123'), name='City Hospital', city='Chennai', phone='9999999999')
        hospital_b = Hospital.objects.create(user=User.objects.create_user(username='hospital_b', email='b@example.com', password='pass123'), name='General Hospital', city='Coimbatore', phone='8888888888')

        Donor.objects.create(user=donor_user, donor_name='Donor One', phone='1111111111', blood_group='O+', district='Chennai', age=28, available=True, last_donation=date.today())
        Donor.objects.create(user=active_user, donor_name='Donor Two', phone='2222222222', blood_group='A+', district='Madurai', age=35, available=False, last_donation=None)

        BloodBank.objects.create(hospital=hospital_a, blood_group='O+', units_available=22)
        BloodBank.objects.create(hospital=hospital_a, blood_group='A+', units_available=8)
        BloodBank.objects.create(hospital=hospital_b, blood_group='A+', units_available=15)

        BloodRequest.objects.create(requester=donor_user, patient_name='Patient 1', blood_group='O+', units=2, hospital='City Hospital', city='Chennai', contact_phone='1111111111', needed_by=date.today() + timedelta(days=1), status='open')
        BloodRequest.objects.create(requester=active_user, patient_name='Patient 2', blood_group='A+', units=1, hospital='General Hospital', city='Coimbatore', contact_phone='2222222222', needed_by=date.today() + timedelta(days=12), status='open')
        BloodRequest.objects.create(requester=donor_user, patient_name='Patient 3', blood_group='B+', units=3, hospital='City Hospital', city='Chennai', contact_phone='3333333333', needed_by=date.today() + timedelta(days=3), status='fulfilled')
        BloodRequest.objects.create(requester=active_user, patient_name='Patient 4', blood_group='AB+', units=1, hospital='General Hospital', city='Coimbatore', contact_phone='4444444444', needed_by=date.today() + timedelta(days=5), status='closed')
        Donation.objects.create(donor=Donor.objects.get(user=donor_user), blood_group='O+', donation_date=date.today(), donation_center='City Hospital', record_status='recorded')
        Donation.objects.create(donor=Donor.objects.get(user=donor_user), blood_group='O+', donation_date=date.today(), donation_center='City Hospital', record_status='approved')
        Donation.objects.create(donor=Donor.objects.get(user=active_user), blood_group='A+', donation_date=date.today(), donation_center='General Hospital', record_status='pending')

        stats = get_dashboard_stats()

        self.assertEqual(stats['total_donors'], 2)
        self.assertEqual(stats['active_donors'], 1)
        self.assertEqual(stats['registered_hospitals'], 2)
        self.assertEqual(stats['registered_blood_banks'], 2)
        self.assertEqual(stats['pending_requests'], 2)
        self.assertEqual(stats['emergency_requests'], 1)
        self.assertEqual(stats['completed_requests'], 2)
        self.assertEqual(stats['successful_donations'], 2)

        response = self.client.get('/')
        self.assertContains(response, 'data-count="2">2</strong><span>Registered donors')
        self.assertContains(response, 'data-count="2">2</strong><span>Open requests')
        self.assertContains(response, 'data-stat="registered_blood_banks" data-count="2">2</strong><span>Blood banks')
        self.assertContains(response, 'data-count="2">2</strong><span>Blood banks')
        self.assertContains(response, 'data-count="2">2</strong><span>Successful donations')

        live_response = self.client.get('/stats/live/')
        self.assertEqual(live_response.status_code, 200)
        self.assertEqual(live_response.json()['total_donors'], 2)
        self.assertEqual(live_response.json()['registered_blood_banks'], 2)
        self.assertEqual(live_response.json()['pending_requests'], 2)
        self.assertEqual(live_response.json()['successful_donations'], 2)
        self.assertNotIn('total_users', live_response.json())

    def test_about_page_stats_use_four_equal_columns(self):
        response = self.client.get('/about/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="col-6 col-lg-3"', count=4)
        self.assertContains(response, '<span>Donors</span>')
        self.assertContains(response, '<span>Hospitals</span>')
        self.assertContains(response, '<span>Open requests</span>')
        self.assertContains(response, '<span>Successful donations</span>')

    def test_about_page_explains_red_cell_compatibility_for_all_blood_types(self):
        response = self.client.get('/about/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Who can donate to whom?')
        self.assertContains(response, 'Can donate red cells to', count=8)
        self.assertContains(response, 'Can receive red cells from', count=8)
        self.assertNotContains(response, 'Faster donor access')
        guides = {
            guide['blood_group']: guide
            for guide in response.context['blood_type_guides']
        }
        self.assertEqual(len(guides), 8)
        self.assertEqual(set(guides['O-']['donates_to']), set(guides))
        self.assertEqual(set(guides['AB+']['receives_from']), set(guides))
        self.assertContains(response, 'Healthcare professionals must confirm compatibility')


class CustomerFeedbackTests(TestCase):
    def test_guest_can_open_feedback_page_from_footer(self):
        response = self.client.get('/feedback/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Customer Feedback')
        self.assertContains(response, 'href="/feedback/"')
        self.assertContains(response, 'Login / Register')
        navbar = response.content.split(b'<nav', 1)[1].split(b'</nav>', 1)[0]
        self.assertNotIn(b'Customer Feedback', navbar)
        self.assertIn(b'Customer Feedback</a>', response.content.split(b'<footer', 1)[1])

    def test_guest_can_submit_feedback_for_admin_review(self):
        response = self.client.post('/feedback/', {
            'name': 'Community member',
            'email': 'member@example.com',
            'rating': '5',
            'message': 'The donor search was easy to use.',
        }, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Thank you for sharing your feedback.')
        self.assertContains(response, 'not displayed publicly')
        self.assertNotContains(response, 'Send feedback')
        feedback = CustomerFeedback.objects.get(name='Community member')
        self.assertFalse(feedback.is_approved)

        refreshed_response = self.client.get('/feedback/')
        self.assertContains(refreshed_response, 'Thank you for sharing your feedback.')
        self.assertNotContains(refreshed_response, 'Send feedback')

    def test_feedback_email_can_only_be_used_once(self):
        CustomerFeedback.objects.create(
            name='First visitor',
            email='member@example.com',
            rating=4,
            message='First submission.',
        )

        response = self.client.post('/feedback/', {
            'name': 'Repeat visitor',
            'email': 'MEMBER@example.com',
            'rating': '5',
            'message': 'Repeat submission.',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Feedback has already been submitted with this email address.')
        self.assertEqual(CustomerFeedback.objects.count(), 1)

    def test_approved_feedback_is_not_visible_on_public_form(self):
        CustomerFeedback.objects.create(
            name='Private visitor',
            email='private@example.com',
            rating=5,
            message='Private feedback details.',
            is_approved=True,
        )

        response = self.client.get('/feedback/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Send feedback')
        self.assertNotContains(response, 'Private feedback details.')
        self.assertNotContains(response, 'Community feedback')

    def test_authenticated_feedback_page_prefills_contact_details(self):
        user = User.objects.create_user(
            username='feedback_user',
            first_name='Kaviya',
            email='kaviya@example.com',
            password='pass123',
        )
        self.client.force_login(user)

        response = self.client.get('/feedback/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['form']['name'].value(), 'Kaviya')
        self.assertEqual(response.context['form']['email'].value(), 'kaviya@example.com')
        self.assertContains(response, 'Logout')
        navbar = response.content.split(b'<nav', 1)[1].split(b'</nav>', 1)[0]
        self.assertNotIn(b'Customer Feedback', navbar)
        self.assertIn(b'Customer Feedback</a>', response.content.split(b'<footer', 1)[1])
        self.assertNotContains(response, 'Admin Dashboard')

    def test_staff_can_return_to_dashboard_from_public_site_navigation(self):
        user = User.objects.create_user(username='site_staff', is_staff=True, password='pass123')
        self.client.force_login(user)

        response = self.client.get('/about/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Admin Dashboard')
        self.assertContains(response, 'href="/admin-dashboard/"')

    def test_logout_page_links_to_public_feedback(self):
        user = User.objects.create_user(username='feedback_logout', password='pass123')
        self.client.force_login(user)

        response = self.client.get('/accounts/logout/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'href="/feedback/"')

    def test_staff_dashboard_links_to_customer_reviews(self):
        user = User.objects.create_user(username='feedback_admin', is_staff=True, password='pass123')
        CustomerFeedback.objects.create(
            email='review@example.com', rating=4, message='Good experience.',
        )
        self.client.force_login(user)

        response = self.client.get('/admin-dashboard/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Customer reviews')
        self.assertContains(response, 'href="/dashboard/customer-reviews/"')
        self.assertContains(response, 'View Website')
        self.assertContains(response, 'href="/"')
        self.assertNotContains(response, 'aria-label="Main navigation"')
        self.assertNotContains(response, 'class="site-footer"')
        self.assertContains(response, '>1</span>')
        self.assertContains(response, 'aria-label="Admin workspace navigation"')
        self.assertContains(response, 'href="#dashboard-overview">Dashboard overview</a>')
        self.assertContains(response, 'href="/admin-dashboard/tables/hospitals/">Hospitals</a>')
        self.assertContains(response, 'href="/admin-dashboard/tables/blood-requests/">Blood Requests</a>')
        self.assertContains(response, 'Create new')
        self.assertContains(response, 'href="/admin/donors/donor/add/"')
        for section in ('users', 'blood-requests', 'donors', 'donations', 'hospitals', 'notifications', 'inventory', 'blood-matching'):
            self.assertContains(response, f'href="/admin-dashboard/tables/{section}/"')

    def test_staff_can_open_each_database_table_and_return_to_dashboard(self):
        user = User.objects.create_user(username='table_admin', is_staff=True, password='pass123')
        self.client.force_login(user)
        table_titles = {
            'users': 'Users',
            'blood-requests': 'Blood Requests',
            'donors': 'Donors',
            'donations': 'Donations',
            'hospitals': 'Hospitals and Blood Banks',
            'notifications': 'Hospital Notifications',
            'inventory': 'Blood Bank Inventory',
        }

        for section, title in table_titles.items():
            with self.subTest(section=section):
                response = self.client.get(f'/admin-dashboard/tables/{section}/')

                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.context['table_title'], title)
                self.assertContains(response, 'Back to dashboard')
                self.assertContains(response, 'href="/admin-dashboard/"')
                self.assertNotContains(response, 'aria-label="Main navigation"')

        self.client.logout()
        response = self.client.get('/admin-dashboard/tables/users/')
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/admin-login/', response.url)


class AdminBloodBankEntryTests(TestCase):
    def setUp(self):
        self.staff_user = User.objects.create_user(
            username='inventory_entry_staff', password='pass123', is_staff=True,
        )
        self.client.force_login(self.staff_user)

    def test_blood_bank_form_contains_blood_bank_fields_only(self):
        response = self.client.get('/admin-dashboard/blood-banks/add/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Register blood bank')
        for label in ('Blood Bank Name', 'District', 'Phone Number', 'Address', 'Blood Bank Type'):
            self.assertContains(response, label)
        self.assertNotContains(response, 'Hospital ID')
        self.assertNotContains(response, 'Email Address')
        self.assertNotContains(response, 'Blood group')
        self.assertNotContains(response, 'Units available')
        self.assertNotContains(response, 'Existing centre (optional)')
        self.assertNotContains(response, 'Create a new centre')

    def test_hospital_form_contains_hospital_fields_only(self):
        response = self.client.get('/admin-dashboard/hospitals/add/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Register hospital')
        for label in ('Hospital ID', 'Hospital Name', 'District', 'Address', 'Email Address', 'Hospital Type'):
            self.assertContains(response, label)
        self.assertNotContains(response, 'Phone Number')
        self.assertNotContains(response, 'Blood group')
        self.assertNotContains(response, 'Units available')

    def test_inventory_add_url_opens_blood_stock_form(self):
        response = self.client.get('/admin-dashboard/inventory/add/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Blood group')
        self.assertContains(response, 'Units available')

    def test_staff_can_create_blood_bank_without_inventory_fields(self):
        response = self.client.post('/admin-dashboard/blood-banks/add/', {
            'name': 'Staff Created Blood Bank',
            'district': 'chennai',
            'address': '10 Main Road, Chennai',
            'phone': '9000012345',
            'centre_type': 'private',
        })

        self.assertRedirects(response, '/admin-dashboard/tables/hospitals/')
        centre = Hospital.objects.get(name='Staff Created Blood Bank')
        self.assertEqual(centre.name, 'Staff Created Blood Bank')
        self.assertEqual(centre.district, 'chennai')
        self.assertEqual(centre.phone, '9000012345')
        self.assertEqual(centre.address, '10 Main Road, Chennai')
        self.assertEqual(centre.email, '')
        self.assertEqual(centre.centre_type, 'private')
        self.assertFalse(centre.blood_inventory.exists())
        self.assertFalse(centre.notifications.exists())

        table_response = self.client.get(response.url)
        self.assertContains(table_response, 'Staff Created Blood Bank')
        for column in ('Hospital ID', 'Name', 'District', 'Phone', 'Address', 'Email', 'Type'):
            self.assertContains(table_response, f'<th scope="col">{column}</th>')
        self.assertNotContains(table_response, '<th scope="col">Blood Group</th>')
        self.assertNotContains(table_response, '<th scope="col">Units Available</th>')

    def test_staff_can_create_hospital_without_phone_or_inventory_fields(self):
        response = self.client.post('/admin-dashboard/hospitals/add/', {
            'hospital_id': 'HOSP-STAFF-01',
            'name': 'Staff Created Hospital',
            'district': 'madurai',
            'address': '22 Hospital Road',
            'email': 'hospital@example.com',
            'centre_type': 'public',
        })

        self.assertRedirects(response, '/admin-dashboard/tables/hospitals/')
        hospital = Hospital.objects.get(hospital_id='HOSP-STAFF-01')
        self.assertEqual(hospital.name, 'Staff Created Hospital')
        self.assertEqual(hospital.district, 'madurai')
        self.assertEqual(hospital.address, '22 Hospital Road')
        self.assertEqual(hospital.email, 'hospital@example.com')
        self.assertEqual(hospital.centre_type, 'public')
        self.assertEqual(hospital.phone, '')
        self.assertFalse(hospital.blood_inventory.exists())

    def test_staff_inventory_form_stores_stock_separately_for_existing_centre(self):
        centre = Hospital.objects.create(
            name='Separate Inventory Centre',
            district='chennai',
            phone='9000012345',
        )

        form_response = self.client.get('/admin-dashboard/blood-stock/add/')
        self.assertEqual(form_response.status_code, 200)
        self.assertContains(form_response, 'Blood group')
        self.assertContains(form_response, 'Units available')
        self.assertNotContains(form_response, 'Centre Name')

        response = self.client.post('/admin-dashboard/blood-stock/add/', {
            'hospital': str(centre.pk),
            'blood_group': 'O+',
            'units_available': '8',
        })

        self.assertRedirects(response, '/admin-dashboard/tables/inventory/')
        inventory = BloodBank.objects.get(hospital=centre, blood_group='O+')
        self.assertEqual(inventory.units_available, 8)
        self.assertEqual(Hospital.objects.filter(pk=centre.pk).count(), 1)

    def test_staff_can_edit_blood_bank_stock(self):
        centre = Hospital.objects.create(
            name='Nehru Blood Centre',
            district='chennai',
            phone='9876543217',
        )
        inventory = BloodBank.objects.create(hospital=centre, blood_group='A+', units_available=2)

        response = self.client.post(f'/admin-dashboard/blood-banks/{inventory.pk}/edit/', {
            'hospital': str(centre.pk),
            'blood_group': 'B+',
            'units_available': '4',
        })

        self.assertRedirects(response, '/admin-dashboard/tables/inventory/')
        inventory.refresh_from_db()
        self.assertEqual((inventory.blood_group, inventory.units_available), ('B+', 4))

    def test_staff_can_confirm_blood_bank_deletion(self):
        centre = Hospital.objects.create(
            name='Nehru Blood Centre',
            district='chennai',
            phone='9876543218',
        )
        inventory = BloodBank.objects.create(hospital=centre, blood_group='A+', units_available=2)
        url = f'/admin-dashboard/blood-banks/{inventory.pk}/delete/'

        confirm = self.client.get(url)
        response = self.client.post(url)

        self.assertEqual(confirm.status_code, 200)
        self.assertContains(confirm, 'Delete inventory')
        self.assertRedirects(response, '/admin-dashboard/tables/inventory/')
        self.assertFalse(BloodBank.objects.filter(pk=inventory.pk).exists())

    def test_dashboard_create_inventory_link_opens_inventory_form(self):
        response = self.client.get('/admin-dashboard/')

        self.assertContains(response, 'href="/admin-dashboard/blood-stock/add/"')
        inventory_form = self.client.get('/admin-dashboard/blood-stock/add/')
        self.assertContains(inventory_form, 'Units available')

    def test_dashboard_links_to_separate_inventory_table(self):
        centre = Hospital.objects.create(
            name='Madurai Blood Centre',
            centre_type='public',
            address='Hospital Road',
            district='madurai',
            phone='9876543213',
        )
        BloodBank.objects.create(hospital=centre, blood_group='B+', units_available=4)

        dashboard_response = self.client.get('/admin-dashboard/')

        self.assertContains(dashboard_response, 'href="/admin-dashboard/tables/inventory/"')
        self.assertNotContains(dashboard_response, 'Madurai Blood Centre')

        table_response = self.client.get('/admin-dashboard/tables/inventory/')

        self.assertEqual(table_response.status_code, 200)
        self.assertContains(table_response, '<th scope="col">Centre Name</th>')
        self.assertContains(table_response, '<th scope="col">Phone Number</th>')
        self.assertNotContains(table_response, '<th scope="col">Blood Group</th>')
        self.assertNotContains(table_response, '<th scope="col">Units Available</th>')
        self.assertContains(table_response, '<th scope="col">District</th>')
        self.assertContains(table_response, 'Madurai Blood Centre')
        self.assertContains(table_response, '9876543213')
        self.assertContains(table_response, '<td>Madurai</td>')
        self.assertContains(table_response, 'Add Blood Stock')
        self.assertContains(table_response, 'Update')
        self.assertContains(table_response, 'Delete')

    def test_inventory_records_table_shows_centre_name_and_district(self):
        centre = Hospital.objects.create(
            name='Nehru Blood Centre',
            centre_type='public',
            address='Main Road',
            district='chennai',
            phone='9876543214',
        )
        inventory = BloodBank.objects.create(hospital=centre, blood_group='A+', units_available=2)

        response = self.client.get('/admin-dashboard/tables/inventory/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<th scope="col">Centre Name</th>')
        self.assertContains(response, '<th scope="col">Phone Number</th>')
        self.assertNotContains(response, '<th scope="col">Blood Group</th>')
        self.assertNotContains(response, '<th scope="col">Units Available</th>')
        self.assertContains(response, '<th scope="col">District</th>')
        self.assertContains(response, 'Nehru Blood Centre')
        self.assertContains(response, '9876543214')
        self.assertContains(response, '<td>Chennai</td>')
        self.assertContains(response, f'href="/admin-dashboard/blood-banks/{inventory.pk}/edit/"')
        self.assertContains(response, f'href="/admin-dashboard/blood-banks/{inventory.pk}/delete/"')

    def test_non_staff_cannot_open_custom_blood_bank_entry_form(self):
        self.client.logout()

        response = self.client.get('/admin-dashboard/blood-banks/add/')

        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/admin-login/', response.url)


class BloodMatchingTests(TestCase):
    def setUp(self):
        self.requester = User.objects.create_user(
            username='match_requester', email='requester@example.com', password='pass123',
        )
        self.blood_request = BloodRequest.objects.create(
            requester=self.requester,
            patient_name='Match Patient',
            blood_group='B+',
            hospital='Chennai General',
            district='chennai',
            taluka='Egmore',
            contact_phone='9000000001',
            needed_by=date.today() + timedelta(days=1),
            status='open',
        )
        local_donor_user = User.objects.create_user(username='local_o_negative')
        Donor.objects.create(
            user=local_donor_user,
            donor_name='Local O Negative',
            email='local@example.com',
            phone='9000000002',
            blood_group='O-',
            district='Chennai',
            age=30,
            available=True,
        )
        remote_donor_user = User.objects.create_user(username='remote_b_negative')
        Donor.objects.create(
            user=remote_donor_user,
            donor_name='Remote B Negative',
            email='remote@example.com',
            phone='9000000003',
            blood_group='B-',
            district='Salem',
            age=35,
            available=True,
        )
        unavailable_user = User.objects.create_user(username='unavailable_b_positive')
        Donor.objects.create(
            user=unavailable_user,
            donor_name='Unavailable B Positive',
            email='unavailable@example.com',
            phone='9000000004',
            blood_group='B+',
            district='Chennai',
            age=29,
            available=False,
        )
        incompatible_user = User.objects.create_user(username='incompatible_ab_positive')
        Donor.objects.create(
            user=incompatible_user,
            donor_name='Incompatible AB Positive',
            email='incompatible@example.com',
            phone='9000000005',
            blood_group='AB+',
            district='Chennai',
            age=28,
            available=True,
        )

        self.local_hospital = Hospital.objects.create(
            user=User.objects.create_user(username='local_match_hospital'),
            name='Local Blood Bank',
            city='chennai',
            phone='9000000006',
        )
        self.remote_hospital = Hospital.objects.create(
            user=User.objects.create_user(username='remote_match_hospital'),
            name='Remote Blood Bank',
            city='salem',
            phone='9000000007',
        )
        BloodBank.objects.create(hospital=self.local_hospital, blood_group='B-', units_available=2)
        BloodBank.objects.create(hospital=self.remote_hospital, blood_group='O-', units_available=4)
        BloodBank.objects.create(hospital=self.local_hospital, blood_group='AB+', units_available=4)
        BloodBank.objects.create(hospital=self.local_hospital, blood_group='O+', units_available=0)

    def test_admin_form_requires_exactly_one_match_source(self):
        donor = Donor.objects.get(user__username='local_o_negative')
        inventory = BloodBank.objects.get(hospital=self.local_hospital, blood_group='B-')
        base_data = {
            'blood_request': self.blood_request.pk,
            'status': 'suggested',
            'is_local': 'on',
            'admin_notes': '',
        }

        donor_form = BloodMatchAdminForm(data=base_data | {'donor': donor.pk, 'inventory': ''})
        inventory_form = BloodMatchAdminForm(data=base_data | {'donor': '', 'inventory': inventory.pk})
        both_form = BloodMatchAdminForm(data=base_data | {'donor': donor.pk, 'inventory': inventory.pk})
        neither_form = BloodMatchAdminForm(data=base_data | {'donor': '', 'inventory': ''})

        self.assertTrue(donor_form.is_valid(), donor_form.errors)
        self.assertTrue(inventory_form.is_valid(), inventory_form.errors)
        self.assertFalse(both_form.is_valid())
        self.assertIn('Select exactly one match source', str(both_form.non_field_errors()))
        self.assertFalse(neither_form.is_valid())
        self.assertIn('Select exactly one match source', str(neither_form.non_field_errors()))

        admin = User.objects.create_superuser(
            username='match_form_admin',
            email='match-form-admin@example.com',
            password='pass123',
        )
        self.client.force_login(admin)
        response = self.client.get('/admin/dashboard/bloodmatch/add/')
        self.assertContains(response, 'Choose one source only')

        response = self.client.post('/admin/dashboard/bloodmatch/add/', base_data | {
            'donor': donor.pk,
            'inventory': inventory.pk,
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Select exactly one match source')
        self.assertEqual(BloodMatch.objects.count(), 0)

    def test_refresh_stores_only_available_compatible_candidates_and_ranks_local_first(self):
        refresh_blood_matches()

        matches = list(BloodMatch.objects.filter(blood_request=self.blood_request).select_related('donor', 'inventory'))

        self.assertEqual(len(matches), 4)
        self.assertEqual(sum(match.is_local for match in matches), 2)
        self.assertTrue(matches[0].is_local)
        self.assertTrue(matches[1].is_local)
        self.assertFalse(matches[2].is_local)
        self.assertNotIn('unavailable_b_positive', [match.candidate_name for match in matches])
        self.assertNotIn('incompatible_ab_positive', [match.candidate_name for match in matches])
        self.assertNotIn('AB+', [match.candidate_blood_group for match in matches])

    def test_refresh_is_idempotent_and_preserves_admin_status(self):
        refresh_blood_matches()
        match = BloodMatch.objects.get(blood_request=self.blood_request, donor__blood_group='O-')
        match.status = 'contacted'
        match.admin_notes = 'Called the donor.'
        match.save()

        refresh_blood_matches()

        self.assertEqual(BloodMatch.objects.filter(blood_request=self.blood_request).count(), 4)
        match.refresh_from_db()
        self.assertEqual(match.status, 'contacted')
        self.assertEqual(match.admin_notes, 'Called the donor.')

    def test_staff_can_view_and_edit_match_records(self):
        refresh_blood_matches()
        staff_user = User.objects.create_user(username='match_admin', is_staff=True, password='pass123')
        self.client.force_login(staff_user)

        response = self.client.get('/admin-dashboard/tables/blood-matching/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['table_title'], 'Blood Matching')
        self.assertContains(response, 'Match Patient')
        self.assertContains(response, 'local_o_negative')
        self.assertContains(response, '9000000001')
        self.assertContains(response, '9000000002')
        self.assertContains(response, 'age 30')
        self.assertContains(response, 'href="/admin-dashboard/blood-matching/add/">Add Match</a>')
        self.assertNotContains(response, 'requester@example.com')
        self.assertNotContains(response, 'local@example.com')
        self.assertNotContains(response, 'Candidate District')
        self.assertContains(response, 'name="status"')
        self.assertContains(response, 'href="/admin/dashboard/bloodmatch/')
        self.assertContains(response, 'Back to dashboard')

    def test_staff_can_add_match_and_store_workflow_status(self):
        donor = Donor.objects.get(user__username='local_o_negative')
        staff_user = User.objects.create_user(username='manual_match_admin', is_staff=True, password='pass123')
        self.client.force_login(staff_user)

        response = self.client.get('/admin-dashboard/blood-matching/add/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Match Patient - B+, 1 unit(s), 9000000001')
        self.assertContains(response, 'local_o_negative - O-, age 30')

        response = self.client.post('/admin-dashboard/blood-matching/add/', {
            'blood_request': self.blood_request.pk,
            'donor': donor.pk,
            'inventory': '',
            'status': 'contacted',
            'admin_notes': 'Called donor to confirm availability.',
        }, follow=True)

        self.assertEqual(response.status_code, 200)
        match = BloodMatch.objects.get(blood_request=self.blood_request, donor=donor)
        self.assertEqual(match.status, 'contacted')
        self.assertEqual(match.admin_notes, 'Called donor to confirm availability.')
        self.assertEqual(BloodMatch.objects.filter(blood_request=self.blood_request, donor=donor).count(), 1)

    def test_add_match_form_rejects_incompatible_donor(self):
        donor = Donor.objects.get(user__username='incompatible_ab_positive')
        staff_user = User.objects.create_user(username='incompatible_match_admin', is_staff=True, password='pass123')
        self.client.force_login(staff_user)

        response = self.client.post('/admin-dashboard/blood-matching/add/', {
            'blood_request': self.blood_request.pk,
            'donor': donor.pk,
            'inventory': '',
            'status': 'contacted',
            'admin_notes': '',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'not compatible')
        self.assertEqual(BloodMatch.objects.count(), 0)

    def test_live_matching_refresh_includes_new_requests_and_donors(self):
        staff_user = User.objects.create_user(username='live_match_admin', is_staff=True, password='pass123')
        self.client.force_login(staff_user)

        new_request = BloodRequest.objects.create(
            requester=self.requester,
            patient_name='Live Patient Request',
            blood_group='A+',
            hospital='Live Hospital',
            district='chennai',
            taluka='Egmore',
            contact_phone='9000000010',
            needed_by=date.today() + timedelta(days=2),
            status='open',
        )
        live_donor_user = User.objects.create_user(
            username='live_match_donor', first_name='Live B Negative', last_name='Donor',
        )
        Donor.objects.create(
            user=live_donor_user,
            donor_name='Live B Negative Donor',
            email='live-donor@example.com',
            phone='9000000011',
            blood_group='B-',
            district='Chennai',
            age=32,
            available=True,
        )

        response = self.client.get('/admin-dashboard/blood-matching/live/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(self.client.get('/admin-dashboard/tables/blood-matching/'), 'data-live-url="/admin-dashboard/blood-matching/live/"')
        self.assertIn('Live Patient Request', response.json()['html'])
        self.assertIn('Live B Negative Donor', response.json()['html'])
        self.assertGreater(response.json()['count'], 0)

    def test_staff_can_update_match_status_from_dashboard_workflow(self):
        refresh_blood_matches()
        match = BloodMatch.objects.get(blood_request=self.blood_request, donor__blood_group='O-')
        staff_user = User.objects.create_user(username='match_workflow_admin', is_staff=True, password='pass123')
        self.client.force_login(staff_user)

        response = self.client.post(
            f'/admin-dashboard/blood-matching/{match.pk}/status/',
            {'status': 'contacted'},
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        match.refresh_from_db()
        self.assertEqual(match.status, 'contacted')
        self.assertContains(response, 'Match status updated.')
        self.assertContains(response, 'Contacted')

    def test_guest_cannot_view_match_database(self):
        response = self.client.get('/admin-dashboard/tables/blood-matching/')

        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/admin-login/', response.url)

    def test_unknown_admin_table_returns_not_found(self):
        user = User.objects.create_user(username='table_route_admin', is_staff=True, password='pass123')
        self.client.force_login(user)

        response = self.client.get('/admin-dashboard/tables/unknown/')

        self.assertEqual(response.status_code, 404)

    def test_customer_reviews_are_staff_only_and_newest_first(self):
        older = CustomerFeedback.objects.create(
            name='Older visitor', email='older@example.com', rating=3, message='Older feedback.',
        )
        newer = CustomerFeedback.objects.create(
            name='Recent visitor', email='recent@example.com', rating=5, message='Recent feedback.',
        )
        staff_user = User.objects.create_user(username='reviews_admin', is_staff=True, password='pass123')
        self.client.force_login(staff_user)

        response = self.client.get('/dashboard/customer-reviews/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Back to dashboard')
        self.assertContains(response, 'href="/admin-dashboard/"')
        self.assertEqual(list(response.context['feedback_entries']), [newer, older])
        self.assertLess(response.content.index(b'Recent visitor'), response.content.index(b'Older visitor'))

        self.client.logout()
        response = self.client.get('/dashboard/customer-reviews/')

        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/admin-login/', response.url)
