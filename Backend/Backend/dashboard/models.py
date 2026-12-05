from django.db import models

from blood_requests.models import BloodRequest
from donors.models import Donor


class CustomerFeedback(models.Model):
	RATING_CHOICES = [(value, f'{value} out of 5') for value in range(1, 6)]

	name = models.CharField(max_length=100, blank=True, default='')
	email = models.EmailField(blank=True, null=True, unique=True)
	rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES)
	message = models.TextField(max_length=2000)
	submitted_at = models.DateTimeField(auto_now_add=True)
	is_approved = models.BooleanField(default=False)

	class Meta:
		ordering = ['-submitted_at']

	def __str__(self):
		return f'Feedback ({self.rating}/5) - {self.name or "Guest"}'


class BloodMatch(models.Model):
	STATUS_CHOICES = [
		('suggested', 'Suggested'),
		('contacted', 'Contacted'),
		('confirmed', 'Confirmed'),
		('closed', 'Closed'),
	]

	blood_request = models.ForeignKey(BloodRequest, on_delete=models.CASCADE, related_name='matches')
	donor = models.ForeignKey(Donor, on_delete=models.CASCADE, related_name='blood_matches')
	is_local = models.BooleanField(default=False)
	status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='suggested')
	admin_notes = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ['-is_local', '-created_at']
		constraints = [
			models.UniqueConstraint(fields=['blood_request', 'donor'], name='unique_request_donor_match'),
		]

	@property
	def candidate_name(self):
		return self.donor.display_name()

	@property
	def candidate_blood_group(self):
		return self.donor.blood_group

	@property
	def candidate_district(self):
		return self.donor.district

	@property
	def candidate_contact(self):
		return self.donor.phone or 'Not provided'

	def __str__(self):
		return f'{self.blood_request} - {self.candidate_name}'
