from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from PIL import Image

from accounts.forms import RegisterForm
from accounts.models import UserProfile


def make_test_image(name='avatar.jpg', size=(40, 40), color=(255, 0, 0)):
    image = Image.new('RGB', size, color)
    buffer = BytesIO()
    image.save(buffer, format='JPEG')
    return SimpleUploadedFile(name=name, content=buffer.getvalue(), content_type='image/jpeg')


class UserProfilePictureTests(TestCase):
    def test_registration_form_includes_profile_picture_field(self):
        self.assertIn('profile_picture', RegisterForm().fields)

    def test_registration_page_uses_email_and_phone_fields(self):
        response = self.client.get('/accounts/register/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Email:')
        self.assertContains(response, 'Phone number:')
        self.assertContains(response, 'Your password must contain at least 8 characters.')
        self.assertNotContains(response, 'This field is required.')
        self.assertFalse(response.context['form'].is_bound)

    def test_registration_explains_password_rules_when_password_is_invalid(self):
        response = self.client.post('/accounts/register/', {
            'first_name': 'Another',
            'last_name': 'User',
            'email': 'another@example.com',
            'phone_number': '9876543210',
            'password1': 'short',
            'password2': 'short',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'This password is too short.')
        self.assertContains(response, 'Your password must contain at least 8 characters.')

    def test_registration_rejects_duplicate_email_case_insensitively(self):
        User.objects.create_user(
            username='existing_user',
            email='existing@example.com',
            password='StrongPass123!',
        )

        response = self.client.post('/accounts/register/', {
            'first_name': 'Another',
            'last_name': 'User',
            'email': 'EXISTING@example.com',
            'phone_number': '9876543210',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'An account with this email already exists.')
        self.assertEqual(User.objects.count(), 1)

    def test_registration_rejects_duplicate_phone_number(self):
        user = User.objects.create_user(
            username='existing_user',
            email='existing@example.com',
            password='StrongPass123!',
        )
        UserProfile.objects.create(user=user, phone_number='9876543210')

        response = self.client.post('/accounts/register/', {
            'first_name': 'Another',
            'last_name': 'User',
            'email': 'another@example.com',
            'phone_number': '9876543210',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'An account with this phone number already exists.')
        self.assertEqual(User.objects.count(), 1)

    def test_user_registration_redirects_to_home_and_sets_profile_picture(self):
        response = self.client.post('/accounts/register/', {
            'first_name': 'New',
            'last_name': 'User',
            'email': 'new.user@example.com',
            'phone_number': '9876543210',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
            'profile_picture': make_test_image('register-avatar.jpg'),
        }, follow=True)

        self.assertRedirects(response, '/', fetch_redirect_response=False)
        user = User.objects.get(first_name='New', last_name='User')
        self.assertEqual(user.username, 'new_user')
        self.assertEqual(user.email, 'new.user@example.com')
        self.assertTrue(hasattr(user, 'profile'))
        self.assertEqual(user.profile.phone_number, '9876543210')
        self.assertContains(response, 'Welcome, New User!')
        self.assertContains(response, 'profile-picture')

    def test_user_can_sign_in(self):
        User.objects.create_user(username='login_user', password='StrongPass123!')

        response = self.client.post('/accounts/login/', {
            'username': 'login_user',
            'password': 'StrongPass123!',
        })

        self.assertRedirects(response, '/', fetch_redirect_response=False)
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_user_can_sign_out(self):
        user = User.objects.create_user(username='logout_user', password='StrongPass123!')
        self.client.force_login(user)

        response = self.client.get('/accounts/logout/')

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_user_profile_picture_is_shown_on_home_page(self):
        user = User.objects.create_user(username='avatar_user', email='avatar@example.com', password='pass123')
        profile, _ = UserProfile.objects.get_or_create(user=user)
        profile.profile_picture = make_test_image()
        profile.save()

        self.client.force_login(user)
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'profile-picture')
        self.assertContains(response, '/media/profile_pictures/')

    def test_profile_page_allows_username_edit(self):
        user = User.objects.create_user(username='old_name', email='old@example.com', password='pass123')
        UserProfile.objects.get_or_create(user=user)

        self.client.force_login(user)
        response = self.client.post('/accounts/profile/', {
            'username': 'new_name',
            'bio': 'Updated bio',
            'phone_number': '9876543210',
        }, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.get(pk=user.pk).username, 'new_name')
        self.assertContains(response, 'Username:')

    def test_profile_page_rejects_duplicate_username(self):
        User.objects.create_user(username='taken_name', password='pass123')
        user = User.objects.create_user(username='profile_user', password='pass123')
        UserProfile.objects.get_or_create(user=user)

        self.client.force_login(user)
        response = self.client.post('/accounts/profile/', {
            'username': 'taken_name',
            'phone_number': '9876543210',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'This username is already in use.')
        self.assertEqual(User.objects.get(pk=user.pk).username, 'profile_user')

    def test_registration_adds_suffix_for_duplicate_generated_username(self):
        User.objects.create_user(username='new_user', password='pass123')

        response = self.client.post('/accounts/register/', {
            'first_name': 'New',
            'last_name': 'User',
            'email': 'second.user@example.com',
            'phone_number': '9876543211',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })

        self.assertRedirects(response, '/', fetch_redirect_response=False)
        self.assertTrue(User.objects.filter(username='new_user_2').exists())
