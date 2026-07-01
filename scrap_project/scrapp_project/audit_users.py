import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from django.contrib.auth.models import User
from scrapp.models import Profile

print("Existing Users, Roles, and Approval Status:")
print("-" * 50)
for user in User.objects.all():
    try:
        profile = user.profile
        role = profile.role
        approved = profile.is_approved
    except Profile.DoesNotExist:
        role = "No Profile"
        approved = "N/A"
    
    print(f"Username: {user.username} | Role: {role} | Approved: {approved} | Superuser: {user.is_superuser}")
print("-" * 50)
