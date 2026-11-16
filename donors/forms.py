import re

from django import forms
from django.core.validators import MaxValueValidator, MinValueValidator

from .models import Donor


def normalize_phone_number(value):
    phone = re.sub(r'[\s().-]', '', value.strip())
    if re.fullmatch(r'\d{10}', phone):
        phone = f'+91{phone}'
    elif re.fullmatch(r'0\d{10}', phone):
        phone = f'+91{phone[1:]}'
    elif re.fullmatch(r'91\d{10}', phone):
        phone = f'+{phone}'
    if not re.fullmatch(r'\+[1-9]\d{7,14}', phone):
        raise forms.ValidationError('Enter a valid phone number with country code, or a 10-digit Indian mobile number.')
    return phone


def phone_number_variants(phone):
    variants = {phone}
    if phone.startswith('+91') and len(phone) == 13:
        variants.update((phone[1:], phone[3:], f'0{phone[3:]}'))
    return variants


class DonorForm(forms.ModelForm):
    age = forms.IntegerField(
        validators=[MinValueValidator(18), MaxValueValidator(65)],
        help_text='Donors must be 18 to 65 years old.',
    )
    phone = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={
            'type': 'tel',
            'inputmode': 'tel',
            'autocomplete': 'tel',
            'placeholder': '10-digit Indian mobile number',
        }),
    )

    class Meta:
        model = Donor
        exclude = ('user', 'created_at')
        widgets = {'last_donation': forms.DateInput(attrs={'type': 'date'})}

    def clean_phone(self):
        phone = normalize_phone_number(self.cleaned_data['phone'])
        if Donor.objects.filter(
            phone__in=phone_number_variants(phone),
        ).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('This phone number is already registered.')
        return phone

    def clean_email(self):
        email = self.cleaned_data['email'].strip()
        duplicate_donors = Donor.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)
        if duplicate_donors.exists():
            raise forms.ValidationError('This email address is already registered.')
        return email
