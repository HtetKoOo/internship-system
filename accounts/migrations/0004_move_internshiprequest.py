from django.db import migrations


class Migration(migrations.Migration):
    """Hand InternshipRequest over to the internships app, keeping its rows.

    The table is renamed, not dropped; internships/0001 then adopts it.
    """

    dependencies = [
        ('accounts', '0003_rename_company_internshiprequest_company_name'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.AlterModelTable('InternshipRequest', 'internships_internshiprequest'),
            ],
            state_operations=[
                migrations.DeleteModel('InternshipRequest'),
            ],
        ),
    ]
