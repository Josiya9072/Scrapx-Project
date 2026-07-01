import os
import django
from django.test import RequestFactory
from django.contrib.auth.models import User
from django.contrib.messages.storage.fallback import FallbackStorage

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from scrapp.views import admin_toggle_category
from scrapp.models import ScrapCategory

def test_view():
    admin_user = User.objects.get(username='admin')
    rf = RequestFactory()
    request = rf.post('/admin/category/toggle/1/')
    request.user = admin_user
    
    # Needs messages framework
    setattr(request, '_messages', FallbackStorage(request))
    
    cat = ScrapCategory.objects.get(id=1)
    initial_state = cat.is_active
    print(f"Initial state: {initial_state}")
    
    response = admin_toggle_category(request, 1)
    
    cat.refresh_from_db()
    print(f"New state: {cat.is_active}")
    
    # Restore
    cat.is_active = initial_state
    cat.save()

if __name__ == "__main__":
    test_view()
