from django.contrib.auth.models import User
from django.db import models


TAMIL_NADU_DISTRICTS = [
	('ariyalur', 'Ariyalur'),
	('chennai','chennai'),
	('chengalpattu', 'Chengalpattu'),
	('chidambaranar', 'Chidambaranar'),
	('cuddalore', 'Cuddalore'),
	('dharmapuri', 'Dharmapuri'),
	('dindigul', 'Dindigul'),
	('erode', 'Erode'),
	('kallakurichi', 'Kallakurichi'),
	('kanchipuram', 'Kanchipuram'),
	('kanyakumari', 'Kanyakumari'),
	('karur', 'Karur'),
	('krishnagiri', 'Krishnagiri'),
	('madurai', 'Madurai'),
	('mayiladuthurai', 'Mayiladuthurai'),
	('nagapattinam', 'Nagapattinam'),
	('namakkal', 'Namakkal'),
	('nilgiris', 'Nilgiris'),
	('perambalur', 'Perambalur'),
	('pudukkottai', 'Pudukkottai'),
	('ramanathapuram', 'Ramanathapuram'),
	('ranipet', 'Ranipet'),
	('salem', 'Salem'),
	('samayapuram', 'Samayapuram'),
	('sivaganga', 'Sivaganga'),
	('tenkasi', 'Tenkasi'),
	('thanjavur', 'Thanjavur'),
	('theni', 'Theni'),
	('thiruvallur', 'Thiruvallur'),
	('thiruvannamalai', 'Thiruvannamalai'),
	('thiruppur', 'Thiruppur'),
	('tirunelveli', 'Tirunelveli'),
	('tirupathur', 'Tirupathur'),
	('tiruvannamalai', 'Tiruvannamalai'),
	('trichy', 'Trichy'),
	('vellore', 'Vellore'),
	('villupuram', 'Villupuram'),
	('virudhunagar', 'Virudhunagar'),
	('coimbatore', 'Coimbatore'),
	('kanniyakumari', 'Kanniyakumari'),
]


class Hospital(models.Model):
	VERIFICATION_CHOICES = [('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected')]
	CENTRE_TYPES = [('public', 'Government'), ('private', 'Private')]
	DISTRICTS = TAMIL_NADU_DISTRICTS

	hospital_id = models.CharField(max_length=30, blank=True, default='')
	user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='hospital_profile', blank=True, null=True)
	name = models.CharField(max_length=160)
	address = models.TextField(blank=True, default='')
	centre_type = models.CharField(max_length=10, choices=CENTRE_TYPES, default='public')
	district = models.CharField(max_length=50, choices=TAMIL_NADU_DISTRICTS)
	phone = models.CharField(max_length=15, blank=True, default='')
	email = models.EmailField(blank=True, default='')
	verification_status = models.CharField(max_length=20, choices=VERIFICATION_CHOICES, default='pending')

	def __init__(self, *args, **kwargs):
		city = kwargs.pop('city', None)
		if city is not None and 'district' not in kwargs:
			kwargs['district'] = city
		super().__init__(*args, **kwargs)

	@property
	def city(self):
		return self.district

	@city.setter
	def city(self, value):
		self.district = value

	def __str__(self):
		return self.name


class HospitalNotification(models.Model):
	STATUS_CHOICES = [('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected')]
	STATUS_MESSAGES = {
		'pending': 'Hospital registration submitted and is pending admin approval.',
		'approved': 'Your hospital registration has been approved.',
		'rejected': 'Your hospital registration was rejected. Please review your details and submit the registration again.',
	}

	hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name='notifications')
	status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
	message = models.TextField(blank=True, default='')
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ['-created_at']

	@property
	def canonical_message(self):
		return self.STATUS_MESSAGES.get(self.status, self.message)

	def save(self, *args, **kwargs):
		self.message = self.canonical_message
		super().save(*args, **kwargs)

	def __str__(self):
		return f'{self.hospital.name} - {self.status}'


class BloodBank(models.Model):
	BLOOD_GROUPS = [
		('A+', 'A+'),
		('A-', 'A-'),
		('B+', 'B+'),
		('B-', 'B-'),
		('AB+', 'AB+'),
		('AB-', 'AB-'),
		('O+', 'O+'),
		('O-', 'O-'),
	]

	hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name='blood_inventory')
	blood_group = models.CharField(max_length=3, choices=BLOOD_GROUPS)
	units_available = models.PositiveIntegerField(default=0)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ['blood_group']
		constraints = [
			models.UniqueConstraint(
				fields=['hospital', 'blood_group'],
				name='one_inventory_row_per_group',
			),
		]

	def __str__(self):
		return f'{self.hospital.name} - {self.blood_group}'
