import os, django
from decimal import Decimal
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from scrapp.models import Profile, ScrapRequest

def catch_up_gamification():
    requests = ScrapRequest.objects.filter(status='completed', points_awarded=False)
    print(f"Found {requests.count()} historical requests to process...")
    
    co2_factors = {
        'Paper': 0.5,
        'Plastic': 1.2,
        'Metal': 2.5,
        'Iron': 1.8,
        'Copper': 3.5,
        'Aluminum': 4.0,
        'E-waste': 2.0,
    }
    
    for req in requests:
        try:
            profile = req.customer.profile
            points = int(req.weight * 10)
            
            factor = Decimal('1.0')
            for name, val in co2_factors.items():
                if name.lower() in req.category.name.lower():
                    factor = Decimal(str(val))
                    break
            
            carbon = req.weight * factor
            
            profile.points += points
            profile.carbon_saved += carbon
            profile.save()
            
            req.points_awarded = True
            req.save()
            print(f"Processed Request #{req.id} for {req.customer.username}: +{points} pts")
        except Exception as e:
            print(f"Error processing request #{req.id}: {e}")

if __name__ == "__main__":
    catch_up_gamification()
