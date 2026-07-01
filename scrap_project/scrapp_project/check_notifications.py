import os
import django
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from scrapp.models import Notification

today = timezone.now().date()
notifications = Notification.objects.filter(created_at__date=today).order_by('-created_at')
print(f"Notifications created today ({today}): {notifications.count()}")
for n in notifications:
    print(f"User: {n.user.username}, Title: {n.title}, Message: {n.message}")
