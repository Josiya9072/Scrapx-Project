import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from scrapp.models import Profile, User

user = User.objects.get(username='Sreeshna')
print(f"User: {user.username}, Role: {user.profile.role}, Approved: {user.profile.is_approved}")
