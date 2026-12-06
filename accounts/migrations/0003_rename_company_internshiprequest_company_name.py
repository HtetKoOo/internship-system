from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ('accounts', '0002_internshiprequest'),
    ]

    operations = [
        migrations.RenameField(
            model_name='internshiprequest',
            old_name='company',
            new_name='company_name',
        ),
    ]
