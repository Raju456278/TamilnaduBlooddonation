# Generated migration to replace city with district and taluka fields

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('blood_requests', '0004_bloodrequest_priority_bloodrequest_quantity_and_more'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='bloodrequest',
            name='city',
        ),
        migrations.AddField(
            model_name='bloodrequest',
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
        migrations.AddField(
            model_name='bloodrequest',
            name='taluka',
            field=models.CharField(max_length=80, default='Salem'),
            preserve_default=False,
        ),
    ]
