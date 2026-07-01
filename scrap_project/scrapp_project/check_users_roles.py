import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from django.contrib.auth.models import User
from scrapp.models import Profile

print("Existing Users and their Roles:")
print("-" * 30)
for user in User.objects.all():
    try:
        profile = user.profile
        role = profile.role
    except Profile.DoesNotExist:
        role = "No Profile"
    
    print(f"Username: {user.username} | Role: {role} | Superuser: {user.is_superuser}")
print("-" * 30)
