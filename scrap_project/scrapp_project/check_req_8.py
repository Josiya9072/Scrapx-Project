import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from scrapp.models import ScrapRequest

try:
    req = ScrapRequest.objects.get(pk=8)
    print(f"Request #8:")
    print(f"  Status: {req.status}")
    print(f"  Collector: {req.assigned_collector}")
    print(f"  Points Awarded: {req.points_awarded}")
except ScrapRequest.DoesNotExist:
    print("Request #8 does not exist.")
