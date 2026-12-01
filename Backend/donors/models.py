from django.contrib.auth.models import User
from django.db import models


class Donor(models.Model):
	BLOOD_GROUPS = [(group, group) for group in ('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-')]

	user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='donor_profile', blank=True, null=True)
	donor_name = models.CharField(max_length=120, default='Donor')
	email = models.EmailField(default='')
	phone = models.CharField(max_length=15, blank=True, null=True, unique=True)
	blood_group = models.CharField(max_length=3, choices=BLOOD_GROUPS)
	DISTRICTS = [(district, district) for district in ('Ariyalur', 'Chengalpattu', 'Chennai', 'Coimbatore', 'Cuddalore', 'Dharmapuri', 'Dindigul', 'Erode', 'Kallakurichi', 'Kancheepuram', 'Kanyakumari', 'Karur', 'Krishnagiri', 'Madurai', 'Mayiladuthurai', 'Nagapattinam', 'Namakkal', 'Nilgiris', 'Perambalur', 'Pudukkottai', 'Ramanathapuram', 'Ranipet', 'Salem', 'Sivaganga', 'Tenkasi', 'Thanjavur', 'Theni', 'Thoothukudi', 'Tiruchirappalli', 'Tirunelveli', 'Tirupathur', 'Tiruppur', 'Tiruvallur', 'Tiruvannamalai', 'Tiruvarur', 'Vellore', 'Viluppuram', 'Virudhunagar')]
	district = models.CharField(max_length=40, choices=DISTRICTS)
	age = models.PositiveSmallIntegerField(default=18)
	available = models.BooleanField(default=True)
	last_donation = models.DateField(blank=True, null=True)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ['district', 'user__first_name']

	def display_name(self):
		if self.user_id:
			full_name = self.user.get_full_name().strip()
			if full_name:
				return full_name
			if self.user.username:
				return self.user.username
		return self.donor_name or 'Donor'

	def __str__(self):
		return f'{self.display_name()} ({self.blood_group})'


class Donation(models.Model):
	RECORD_STATUS_CHOICES = [('pending', 'Pending'), ('approved', 'Approved'), ('recorded', 'Recorded')]

	donor = models.ForeignKey(Donor, on_delete=models.CASCADE, related_name='donations')
	blood_group = models.CharField(max_length=3, choices=Donor.BLOOD_GROUPS)
	donation_date = models.DateField()
	donation_center = models.CharField(max_length=160)
	record_status = models.CharField(max_length=20, choices=RECORD_STATUS_CHOICES, default='pending')
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ['-donation_date', '-created_at']

	def __str__(self):
		return f'{self.donor.display_name()} - {self.blood_group} ({self.donation_date})'
