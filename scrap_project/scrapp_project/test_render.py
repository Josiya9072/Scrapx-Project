import os, django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "scrapp_project.settings")
django.setup()

from django.test import RequestFactory
from django.contrib.auth.models import User
from scrapp.views import profile_view

try:
    user = User.objects.get(username='admin') # assuming there is an admin user
except User.DoesNotExist:
    user = User.objects.first()

rf = RequestFactory()
request = rf.get('/profile/')
request.user = user

from django.contrib.messages.storage.fallback import FallbackStorage
setattr(request, 'session', 'session')
messages = FallbackStorage(request)
setattr(request, '_messages', messages)

response = profile_view(request)
with open('output_profile.html', 'wb') as f:
    f.write(response.content)
print("SUCCESS!")
