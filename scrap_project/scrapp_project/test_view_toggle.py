import os
import django
from django.test import RequestFactory
from django.contrib.auth.models import User

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from scrapp.views import admin_toggle_category
from scrapp.models import ScrapCategory

# Mock user (admin)
admin_user = User.objects.get(username='admin')

rf = RequestFactory()
request = rf.post('/admin/category/toggle/1/')
request.user = admin_user

# Find cat 1
cat = ScrapCategory.objects.get(id=1)
initial_state = cat.is_active
print(f"Initial state of cat 1: {initial_state}")

try:
    response = admin_toggle_category(request, 1)
    # Reload from DB
    cat.refresh_from_db()
    new_state = cat.is_active
    print(f"State after POST to view: {new_state}")
    
    # Toggle back
    cat.is_active = initial_state
    cat.save()
    print("Reset cat 1 to initial state.")
except Exception as e:
    print(f"Error calling view: {e}")
