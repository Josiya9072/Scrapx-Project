import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from scrapp.models import ScrapRequest, PickupHistory, Notification

def repair_req_8():
    try:
        req = ScrapRequest.objects.get(pk=8)
        print(f"Repairing Request #8...")
        
        # 1. Trigger the signal (now fixed) to award points
        # We need to save it again. Since it's already "completed", 
        # saving it should trigger the award_points_on_completion if points_awarded is False.
        req.save()
        print("Signal triggered (points should be awarded).")
        
        # 2. Add Pickup History if missing
        if not PickupHistory.objects.filter(request=req).exists():
            earnings = req.total_price
            PickupHistory.objects.create(
                request=req,
                collector=req.assigned_collector,
                earnings=earnings
            )
            print(f"PickupHistory created with earnings: ₹{earnings}")
        else:
            print("PickupHistory already exists.")
            
        print("Success!")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    repair_req_8()
