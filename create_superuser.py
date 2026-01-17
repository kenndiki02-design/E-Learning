import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'knd_project.settings')
django.setup()

from base.models import User

username = 'admin'
email = 'admin@example.com'
password = 'adminpassword123'

if not User.objects.filter(username=username).exists():
    User.objects.create_superuser(username=username, email=email, password=password, role='admin', is_approved=True)
    print(f"Superuser '{username}' created successfully.")
else:
    print(f"Superuser '{username}' already exists.")
