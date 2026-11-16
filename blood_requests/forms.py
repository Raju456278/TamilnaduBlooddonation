from django import forms

from .models import BloodRequest, TAMIL_NADU_DISTRICTS, DISTRICT_TALUKA


class BloodRequestForm(forms.ModelForm):
    patient_name = forms.CharField(required=True, label='Patient name')
    notes = forms.CharField(required=False, label='Additional notes (optional)', widget=forms.Textarea)
    blood_group = forms.ChoiceField(choices=[(group, group) for group in ('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-',)])
    district = forms.ChoiceField(choices=[('', 'Select District')] + TAMIL_NADU_DISTRICTS, required=True)
    taluka = forms.ChoiceField(choices=[('', 'Select Taluka')], required=True)

    class Meta:
        model = BloodRequest
        exclude = ('requester', 'status', 'created_at', 'request_date', 'quantity')
        widgets = {'needed_by': forms.DateInput(attrs={'type': 'date'})}

    def __init__(self, *args, **kwargs):
        self.requester = kwargs.pop('requester', None)
        super().__init__(*args, **kwargs)

        selected_district = (
            self.data.get('district')
            if self.data else None
        ) or self.initial.get('district') or getattr(self.instance, 'district', None)

        taluka_choices = [('', 'Select Taluka')]
        if selected_district:
            taluka_choices += [(t, t) for t in DISTRICT_TALUKA.get(selected_district, [])]

        self.fields['taluka'].choices = taluka_choices
        self.fields['taluka'].widget.attrs['id'] = 'id_taluka'
        self.fields['district'].widget.attrs['id'] = 'id_district'
        self.fields['district'].widget.attrs['onchange'] = 'updateTaluka()'

    def clean(self):
        cleaned_data = super().clean()

        if not self.requester:
            return cleaned_data

        required_fields = ['patient_name', 'blood_group', 'hospital', 'district', 'taluka', 'needed_by']
        if not all(cleaned_data.get(field) for field in required_fields):
            return cleaned_data

        duplicate_request = BloodRequest.objects.filter(
            requester=self.requester,
            patient_name__iexact=cleaned_data['patient_name'],
            blood_group=cleaned_data['blood_group'],
            hospital__iexact=cleaned_data['hospital'],
            district=cleaned_data['district'],
            taluka=cleaned_data['taluka'],
            needed_by=cleaned_data['needed_by'],
            status__in=['open', 'fulfilled'],
        )

        if self.instance and self.instance.pk:
            duplicate_request = duplicate_request.exclude(pk=self.instance.pk)

        if duplicate_request.exists():
            raise forms.ValidationError(
                'You already have an active or fulfilled request with the same details. '
                'Please update that request or submit different details.'
            )

        return cleaned_data
