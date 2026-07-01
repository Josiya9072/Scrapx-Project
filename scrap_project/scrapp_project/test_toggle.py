from django.core.management import execute_from_command_line
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from scrapp.models import ScrapCategory

# Try to add a test category
try:
    cat = ScrapCategory.objects.create(name="Test Material", price_per_kg=10.50, is_active=True)
    print(f"Created category: {cat.name} (ID: {cat.id})")
    
    # Now try to toggle it
    cat.is_active = not cat.is_active
    cat.save()
    print(f"Toggled category {cat.id} is_active: {cat.is_active}")
    
    # Cleanup
    cat.delete()
    print("Deleted test category.")
except Exception as e:
    print(f"Error: {e}")
