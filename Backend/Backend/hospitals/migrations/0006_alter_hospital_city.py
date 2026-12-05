# Generated migration to replace city with district field

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('hospitals', '0005_alter_hospital_verification_status_and_more'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='hospital',
            name='city',
        ),
        migrations.AddField(
            model_name='hospital',
            name='district',
            field=models.CharField(
                choices=[
                    ('ariyalur', 'Ariyalur'),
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
                ],
                max_length=50,
                default='salem'
            ),
            preserve_default=False,
        ),
    ]
