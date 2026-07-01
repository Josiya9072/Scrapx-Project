import os
import django
from django.utils import timezone
from datetime import timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from scrapp.models import ScrapRequest

today = timezone.now().date()
requests = ScrapRequest.objects.filter(created_at__date=today)
print(f"Requests created today ({today}): {requests.count()}")
for req in requests:
    print(f"ID: {req.id}, Customer: {req.customer.username}, Items: {req.items.count()}")
