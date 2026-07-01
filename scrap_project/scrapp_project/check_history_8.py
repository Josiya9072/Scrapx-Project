import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from scrapp.models import ScrapRequest, PickupHistory

try:
    req = ScrapRequest.objects.get(pk=8)
    history = PickupHistory.objects.filter(request=req).first()
    if history:
        print(f"PickupHistory exists for Req #8: Earnings = {history.earnings}")
    else:
        print("No PickupHistory for Req #8.")
except ScrapRequest.DoesNotExist:
    print("Request #8 does not exist.")
