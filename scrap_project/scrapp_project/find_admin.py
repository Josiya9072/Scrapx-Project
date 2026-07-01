import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from django.contrib.auth.models import User
from scrapp.models import Profile

print("Superusers:")
for user in User.objects.filter(is_superuser=True):
    print(f"Username: {user.username}, Is Superuser: {user.is_superuser}")

print("Admins:")
for profile in Profile.objects.filter(role='admin'):
    print(f"Username: {profile.user.username}, Role: {profile.role}")
