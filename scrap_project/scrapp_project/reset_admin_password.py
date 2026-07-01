import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from django.contrib.auth.models import User

admin_user = User.objects.get(username='admin')
admin_user.set_password('admin123')
admin_user.save()
print("Admin password reset to 'admin123'")
