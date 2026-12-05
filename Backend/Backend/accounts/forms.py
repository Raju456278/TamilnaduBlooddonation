from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.utils.text import slugify
from .models import UserProfile
from .widgets import ProfilePictureClearableFileInput


class AdminAuthenticationForm(AuthenticationForm):
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_staff:
            raise forms.ValidationError(
                'This account does not have administration access.',
                code='not_staff',
            )


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    phone_number = forms.CharField(max_length=15, required=True)
    profile_picture = forms.ImageField(required=False, help_text='Upload a profile picture (optional)')

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'phone_number', 'password1', 'password2')

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'An account with this email already exists. Log in or reset your password.'
            )
        return email

    def clean_phone_number(self):
        phone_number = self.cleaned_data['phone_number']
        if UserProfile.objects.filter(phone_number=phone_number).exists():
            raise forms.ValidationError(
                'An account with this phone number already exists. Use a different number.'
            )
        return phone_number

    def save(self, commit=True):
        user = super().save(commit=False)
        name_base = slugify(f'{user.first_name} {user.last_name}').replace('-', '_') or 'user'
        username = name_base
        suffix = 1
        while User.objects.filter(username=username).exists():
            suffix += 1
            username = f'{name_base}_{suffix}'
        user.username = username
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class UserProfileForm(forms.ModelForm):
    username = forms.CharField(max_length=150, required=True)

    class Meta:
        model = UserProfile
        fields = ('username', 'profile_picture', 'bio', 'phone_number')

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.fields['profile_picture'].widget = ProfilePictureClearableFileInput(attrs={'accept': 'image/*'})
        if self.user:
            self.fields['username'].initial = self.user.username

    def clean_username(self):
        username = self.cleaned_data['username']
        existing_users = User.objects.filter(username=username)
        if self.user:
            existing_users = existing_users.exclude(pk=self.user.pk)
        if existing_users.exists():
            raise forms.ValidationError('This username is already in use.')
        return username

    def save(self, commit=True):
        profile = super().save(commit=False)
        if self.user:
            self.user.username = self.cleaned_data['username']
            self.user.save(update_fields=['username'])
        if commit:
            profile.save()
        return profile
