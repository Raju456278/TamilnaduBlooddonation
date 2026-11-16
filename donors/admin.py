from django import forms
from django.contrib import admin

from .models import Donation, Donor


class DonationAdminForm(forms.ModelForm):
    class Meta:
        model = Donation
        fields = ('id', 'donor', 'donation_date', 'blood_group', 'donation_center', 'record_status')
        labels = {
            'id': 'Donation ID',
            'donor': 'Donor ID',
            'donation_date': 'Donation Date',
            'blood_group': 'Blood Group',
            'donation_center': 'Donation Center',
            'record_status': 'Record Status',
        }


@admin.register(Donor)
class DonorAdmin(admin.ModelAdmin):
	list_display = ('donor_name', 'blood_group', 'age', 'district', 'phone', 'available', 'last_donation')
	list_filter = ('blood_group', 'district', 'available')
	search_fields = ('donor_name', 'phone', 'user__username', 'user__email')
	list_editable = ('available',)
	ordering = ('district', 'donor_name')
	list_per_page = 25


@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    form = DonationAdminForm
    readonly_fields = ('id',)
    fields = ('id', 'donor', 'donation_date', 'blood_group', 'donation_center', 'record_status')
    list_display = ('id', 'donor', 'donation_date', 'blood_group', 'donation_center', 'record_status')
    list_filter = ('blood_group', 'record_status', 'donation_date')
    search_fields = ('donation_center', 'donor__donor_name', 'donor__user__username')
    ordering = ('-donation_date', '-id')
