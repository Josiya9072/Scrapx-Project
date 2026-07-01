import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from scrapp.models import ScrapRequest

requests = ScrapRequest.objects.all().order_by('-created_at')[:10]
print(f"Total requests in DB: {ScrapRequest.objects.count()}")
for req in requests:
    print(f"ID: {req.id}, Customer: {req.customer.username}, Created: {req.created_at}, Items: {req.items.count()}")
