from django.core.management import execute_from_command_line
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from scrapp.models import ScrapCategory

print("Categories:")
for cat in ScrapCategory.objects.all():
    print(f"ID: {cat.id}, Name: {cat.name}, Active: {cat.is_active}, Price: {cat.price_per_kg}")
