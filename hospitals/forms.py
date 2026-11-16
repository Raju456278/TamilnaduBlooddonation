from django import forms
from django.core.exceptions import ValidationError

from .models import Hospital, TAMIL_NADU_DISTRICTS


class HospitalForm(forms.ModelForm):
    hospital_id = forms.CharField(
        max_length=30,
        required=False,
        label='Hospital ID',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g., H-1001 (Optional)',
        })
    )
    name = forms.CharField(
        max_length=160,
        required=True,
        label='Hospital Name',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter hospital name',
        })
    )
    address = forms.CharField(
        required=True,
        label='Address',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Enter complete address',
            'rows': 3,
        })
    )
    district = forms.ChoiceField(
        choices=[('', 'Select District')] + TAMIL_NADU_DISTRICTS,
        required=True,
        label='District',
        widget=forms.Select(attrs={
            'class': 'form-control',
        })
    )
    centre_type = forms.ChoiceField(
        choices=Hospital.CENTRE_TYPES,
        required=True,
        label='Hospital Type',
        widget=forms.Select(attrs={
            'class': 'form-control',
        })
    )
    phone = forms.CharField(
        max_length=15,
        required=True,
        label='Phone Number',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter phone number',
            'type': 'tel',
        })
    )
    email = forms.EmailField(
        required=True,
        label='Email Address',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter email address',
        })
    )

    class Meta:
        model = Hospital
        fields = ('hospital_id', 'name', 'centre_type', 'address', 'district', 'phone', 'email')
        exclude = ('user', 'verification_status')

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone and len(phone) < 10:
            raise ValidationError('Phone number must be at least 10 digits.')
        return phone

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            # Check if email already exists
            if Hospital.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
                raise ValidationError('This email is already registered.')
        return email


class HospitalAdminForm(HospitalForm):
    phone = forms.CharField(
        max_length=15,
        required=False,
        label='Phone Number',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter phone number',
            'type': 'tel',
        })
    )
    verification_status = forms.ChoiceField(
        choices=Hospital.VERIFICATION_CHOICES,
        label='Verification Status',
        widget=forms.Select(attrs={'class': 'form-control'}),
    )

    class Meta(HospitalForm.Meta):
        fields = HospitalForm.Meta.fields + ('verification_status',)
        exclude = ('user',)

