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
	('trichy', 'Trichy'),
	('vellore', 'Vellore'),
	('villupuram', 'Villupuram'),
	('virudhunagar', 'Virudhunagar'),
	('coimbatore', 'Coimbatore'),
	('kanniyakumari', 'Kanniyakumari'),
]

DISTRICT_TALUKA = {
	'ariyalur': ['Ariyalur', 'Annamangalam', 'Jayamkonda', 'Sendurai'],
	'chennai': ['Aminjikarai', 'Egmore', 'Guindy', 'Mylapore', 'Perambur', 'Tondiarpet'],
	'chengalpattu': ['Chengalpattu', 'Maduranthakam', 'Thiruporur', 'Tambaram', 'Kanchipuram'],
	'chidambaranar': ['Uthiramerur', 'Tirupathichira', 'Vandalur', 'Kanchipuram'],
	'cuddalore': ['Cuddalore', 'Panruti', 'Vriddhachalam', 'Cheyyar', 'Tirutani'],
	'dharmapuri': ['Dharmapuri', 'Harur', 'Palacode', 'Pennagaram'],
	'dindigul': ['Dindigul', 'Natham', 'Nilakottai', 'Oddanchatram'],
	'erode': ['Erode', 'Bhavani', 'Gobichettipalayam', 'Modakurichi', 'Perundurai'],
	'kallakurichi': ['Kallakurichi', 'Chengam', 'Sankaridurg'],
	'kanchipuram': ['Kanchipuram', 'Sriperumbudur', 'Taluks', 'Cheyyar'],
	'kanyakumari': ['Kanyakumari', 'Padmanabhapuram', 'Vilavancode', 'Kaliyakkavilai'],
	'karur': ['Karur', 'Aravakurichi', 'Kulithalai', 'Manmangalam'],
	'krishnagiri': ['Krishnagiri', 'Hosur', 'Denkanikotta', 'Shoolagiri'],
	'madurai': ['Madurai', 'Melur', 'Usilampatti', 'Tirumangalam', 'Thirupparankundram'],
	'mayiladuthurai': ['Mayiladuthurai', 'Kumaratchi', 'Sirkali', 'Taluks'],
	'nagapattinam': ['Nagapattinam', 'Sirkali', 'Vedaranyam', 'Tiruppur'],
	'namakkal': ['Namakkal', 'Komarapalayam', 'Rasipuram', 'Tiruchengode'],
	'nilgiris': ['Ooty', 'Coonoor', 'Udagamandalam', 'Kotagiri'],
	'perambalur': ['Perambalur', 'Alathur', 'Vaiyavur', 'Vembakkam'],
	'pudukkottai': ['Pudukkottai', 'Arantangi', 'Karambakudi', 'Ponnamaravati', 'Thirumayam'],
	'ramanathapuram': ['Ramanathapuram', 'Tiruchuli', 'Pamban', 'Mandapam'],
	'ranipet': ['Ranipet', 'Chittoor', 'Tirupati', 'Kaveripakkam'],
	'salem': ['Salem', 'Attur', 'Omalur', 'Sangagiri', 'Yercaud'],
	'samayapuram': ['Samayapuram', 'Taluks'],
	'sivaganga': ['Sivaganga', 'Ilayangudi', 'Karaikudi', 'Madurai'],
	'tenkasi': ['Tenkasi', 'Alangulam', 'Cheranmahadevi', 'Rajapalayam'],
	'thanjavur': ['Thanjavur', 'Kumbakonam', 'Papanasam', 'Thiruvaiyaru', 'Orathanadu'],
	'theni': ['Theni', 'Andipatti', 'Cumbum', 'Periakulam'],
	'thiruvallur': ['Thiruvallur', 'Ranipet', 'Tiruttani', 'Ponneri'],
	'thiruvannamalai': ['Thiruvannamalai', 'Chengam', 'Polur', 'Tiruppur'],
	'thiruppur': ['Thiruppur', 'Udumalpet', 'Avinashi', 'Palladam'],
	'tirunelveli': ['Tirunelveli', 'Ambasamudram', 'Cheranmahadevi', 'Alangulam'],
	'tirupathur': ['Tirupathur', 'Gudiyatham'],
	'trichy': ['Trichy', 'Lalgudi', 'Musiri', 'Srirangam', 'Villupuram'],
	'vellore': ['Vellore', 'Katpadi', 'Ranipet', 'Tirupathur'],
	'villupuram': ['Villupuram', 'Chengam', 'Tiruvannamalai', 'Kaveripakkam'],
	'virudhunagar': ['Virudhunagar', 'Aruppukottai', 'Rajapalayam', 'Sathur'],
	'coimbatore': ['Coimbatore', 'Pollachi', 'Mettupalayam', 'Madukkarai'],
	'kanniyakumari': ['Kanniyakumari', 'Kanyakumari', 'Padmanabhapuram'],
}


class BloodRequest(models.Model):
	STATUS_CHOICES = [('open', 'Open'), ('fulfilled', 'Fulfilled'), ('closed', 'Closed')]
	PRIORITY_CHOICES = [('normal', 'Normal'), ('urgent', 'Urgent'), ('emergency', 'Emergency')]

	requester = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blood_requests')
	patient_name = models.CharField(max_length=120)
	blood_group = models.CharField(max_length=3, choices=[(group, group) for group in ('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-')])
	units = models.PositiveSmallIntegerField(default=1)
	quantity = models.PositiveSmallIntegerField(default=1)
	hospital = models.CharField(max_length=160)
	district = models.CharField(max_length=50, choices=TAMIL_NADU_DISTRICTS)
	taluka = models.CharField(max_length=80)
	contact_phone = models.CharField(max_length=15)
	request_date = models.DateField(auto_now_add=True)
	needed_by = models.DateField()
	priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='normal')
	notes = models.TextField(blank=True)
	status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='open')
	created_at = models.DateTimeField(auto_now_add=True)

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
		
	class Meta:
		ordering = ['status', 'needed_by', '-created_at']

	def __str__(self):
		return f'{self.blood_group} needed at {self.hospital}'
