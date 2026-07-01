import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from django.contrib.auth.models import User
from scrapp.models import Profile

def create_user(username, password, role):
    user, created = User.objects.get_or_create(username=username)
    user.set_password(password)
    user.save()
    
    profile, p_created = Profile.objects.get_or_create(user=user)
    profile.role = role
    profile.is_approved = True # Auto-approve for test
    profile.save()
    
    print(f"User {username} created/updated with role {role} and password {password}")

# Create users
create_user('test_customer', 'password123', 'customer')
create_user('test_collector', 'password123', 'collector')
create_user('test_admin', 'password123', 'admin')
