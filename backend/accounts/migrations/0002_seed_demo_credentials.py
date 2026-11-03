from django.db import migrations
from django.contrib.auth.hashers import make_password


def seed_demo_credentials(apps, schema_editor):
    Profile = apps.get_model('accounts', 'Profile')

    demo_accounts = (
        ('student', 'debo@gmail.com', '1234'),
        ('teacher', 'teacher@gmail.com', '1234'),
    )

    for role, email, password in demo_accounts:
        profile = (
            Profile.objects
            .filter(role=role)
            .select_related('user')
            .order_by('id')
            .first()
        )
        if profile is None:
            continue

        profile.user.email = email
        profile.user.password = make_password(password)
        profile.user.save(update_fields=('email', 'password'))


class Migration(migrations.Migration):
    dependencies = [
        ('accounts', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_demo_credentials, migrations.RunPython.noop),
    ]
