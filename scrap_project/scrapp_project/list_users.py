import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
try:
    django.setup()
except Exception as e:
    print(f"Error setting up Django: {e}")
    exit(1)

from django.contrib.auth.models import User
from scrapp.models import Profile

print("LISTING USERS:")
for user in User.objects.all():
    username = user.username
    role = "None"
    approved = "N/A"
    try:
        profile = user.profile
        role = profile.role
        approved = str(profile.is_approved)
    except:
        pass
    print(f"{username} | {role} | {approved}")
