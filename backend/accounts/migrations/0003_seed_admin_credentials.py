from django.contrib.auth.hashers import make_password
from django.db import migrations


def seed_admin_credentials(apps, schema_editor):
    Profile = apps.get_model('accounts', 'Profile')
    profile = (
        Profile.objects
        .filter(role='admin')
        .select_related('user')
        .order_by('id')
        .first()
    )
    if profile is None:
        return

    profile.user.email = 'admin@gmail.com'
    profile.user.password = make_password('1234')
    profile.user.save(update_fields=('email', 'password'))


class Migration(migrations.Migration):
    dependencies = [
        ('accounts', '0002_seed_demo_credentials'),
    ]

    operations = [
        migrations.RunPython(seed_admin_credentials, migrations.RunPython.noop),
    ]
