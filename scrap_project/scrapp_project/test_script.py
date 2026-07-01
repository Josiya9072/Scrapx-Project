import os, django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "scrapp_project.settings")
django.setup()

from django.test import Client
from django.contrib.auth.models import User

# Create user or get existing
try:
    user = User.objects.get(username='test_dummy_user_123')
except User.DoesNotExist:
    user = User.objects.create_user(username='test_dummy_user_123', password='password123')

client = Client()
client.login(username='test_dummy_user_123', password='password123')
try:
    response = client.get('/profile/')
    with open('output.html', 'wb') as f:
        f.write(response.content)
    print("SUCCESS")
except Exception as e:
    print("FAILED", e)
