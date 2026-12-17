import datetime

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models
from django.db.models.functions import Lower, Upper


def uppercase_status(apps, schema_editor):
    apps.get_model('internships', 'InternshipRequest').objects.update(status=Upper('status'))


def lowercase_status(apps, schema_editor):
    apps.get_model('internships', 'InternshipRequest').objects.update(status=Lower('status'))


class Migration(migrations.Migration):

    dependencies = [
        ('internships', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        # Lab 05 requests have no dates, so they get placeholders to correct later.
        migrations.AddField(
            model_name='internshiprequest',
            name='start_date',
            field=models.DateField(default=datetime.date(2000, 1, 1)),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='internshiprequest',
            name='end_date',
            field=models.DateField(default=datetime.date(2000, 1, 2)),
            preserve_default=False,
        ),
        migrations.AlterField(
            model_name='internshiprequest',
            name='company_name',
            field=models.CharField(max_length=200),
        ),
        migrations.AlterField(
            model_name='internshiprequest',
            name='status',
            field=models.CharField(choices=[('PENDING', 'Pending'), ('APPROVED', 'Approved'), ('REJECTED', 'Rejected')], default='PENDING', max_length=20),
        ),
        migrations.AlterField(
            model_name='internshiprequest',
            name='student',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='internships', to=settings.AUTH_USER_MODEL),
        ),
        migrations.RunPython(uppercase_status, lowercase_status),
    ]
