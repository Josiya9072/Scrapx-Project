import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from django.contrib.auth.models import User
from scrapp.models import Profile

print("Users and Roles:")
for user in User.objects.all():
    role = "No Profile"
    if hasattr(user, 'profile'):
        role = user.profile.role
    print(f"Username: {user.username}, Is Superuser: {user.is_superuser}, Role: {role}")
