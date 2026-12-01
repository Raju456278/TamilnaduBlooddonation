from django import forms

from blood_requests.models import BloodRequest
from donors.models import Donor
from hospitals.models import Hospital, TAMIL_NADU_DISTRICTS

from .matching import COMPATIBLE_DONOR_GROUPS
from .models import BloodMatch, CustomerFeedback


class CustomerFeedbackForm(forms.ModelForm):
    email = forms.EmailField(required=True)
    rating = forms.ChoiceField(
        choices=[('', 'Choose a rating')] + CustomerFeedback.RATING_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )

    class Meta:
        model = CustomerFeedback
        fields = ('name', 'email', 'rating', 'message')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'autocomplete': 'email'}),
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'maxlength': 2000,
            }),
        }

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if CustomerFeedback.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Feedback has already been submitted with this email address.')
        return email


class BloodMatchAdminForm(forms.ModelForm):
    class Meta:
        model = BloodMatch
        fields = '__all__'


class BloodMatchWorkflowForm(forms.Form):
    blood_request = forms.ModelChoiceField(
        queryset=BloodRequest.objects.filter(status='open').select_related('requester').order_by('needed_by', 'pk'),
        label='Open blood request',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    donor = forms.ModelChoiceField(
        queryset=Donor.objects.filter(available=True, age__gte=18, age__lte=65).select_related('user').order_by('district', 'blood_group'),
        label='Donor',
        empty_label='Select donor',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    status = forms.ChoiceField(
        choices=BloodMatch.STATUS_CHOICES,
        initial='suggested',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    admin_notes = forms.CharField(
        required=False,
        label='Staff notes',
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['blood_request'].label_from_instance = lambda request: (
            f'{request.patient_name} - {request.blood_group}, {request.units} unit(s), '
            f'{request.contact_phone}, needed {request.needed_by}'
        )
        self.fields['donor'].label_from_instance = lambda donor: (
            f'{donor.display_name()} - {donor.blood_group}, age {donor.age}, '
            f'{donor.district}, {donor.phone or "No phone"}'
        )

    def clean(self):
        cleaned_data = super().clean()
        blood_request = cleaned_data.get('blood_request')
        donor = cleaned_data.get('donor')
        if not blood_request or not donor:
            return cleaned_data

        compatible_groups = COMPATIBLE_DONOR_GROUPS.get(blood_request.blood_group, ())
        if donor.blood_group not in compatible_groups:
            raise forms.ValidationError('The selected candidate is not compatible with this request.')

        return cleaned_data


class BloodBankCentreAdminForm(forms.Form):
    name = forms.CharField(
        max_length=160,
        label='Blood Bank Name',
        widget=forms.TextInput(attrs={'class': 'form-control'}),
    )
    district = forms.ChoiceField(
        choices=[('', 'Select district')] + TAMIL_NADU_DISTRICTS,
        label='District',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    phone = forms.CharField(
        max_length=15,
        label='Phone Number',
        widget=forms.TextInput(attrs={'class': 'form-control', 'type': 'tel'}),
    )
    address = forms.CharField(
        label='Address',
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
    )
    centre_type = forms.ChoiceField(
        choices=Hospital.CENTRE_TYPES,
        label='Blood Bank Type',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone and len(phone) < 10:
            raise forms.ValidationError('Phone number must be at least 10 digits.')
        return phone


class HospitalCentreAdminForm(forms.Form):
    hospital_id = forms.CharField(
        max_length=30,
        label='Hospital ID',
        widget=forms.TextInput(attrs={'class': 'form-control'}),
    )
    name = forms.CharField(
        max_length=160,
        label='Hospital Name',
        widget=forms.TextInput(attrs={'class': 'form-control'}),
    )
    district = forms.ChoiceField(
        choices=[('', 'Select district')] + TAMIL_NADU_DISTRICTS,
        label='District',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    address = forms.CharField(
        label='Address',
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
    )
    email = forms.EmailField(
        label='Email Address',
        widget=forms.EmailInput(attrs={'class': 'form-control'}),
    )
    centre_type = forms.ChoiceField(
        choices=Hospital.CENTRE_TYPES,
        label='Hospital Type',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email and Hospital.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('This email is already registered.')
        return email
