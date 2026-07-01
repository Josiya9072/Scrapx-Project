from decimal import Decimal
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Profile, ScrapRequest

@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        # Superusers automatically get the 'admin' role and are pre-approved
        # Superusers and Customers are pre-approved. Collectors still need manual approval.
        role = 'admin' if instance.is_superuser or instance.is_staff else 'customer'
        is_approved = True if role in ['admin', 'customer'] else False
        Profile.objects.create(user=instance, role=role, is_approved=is_approved)

@receiver(post_save, sender=User)
def save_profile(sender, instance, **kwargs):
    # Only try to save if the profile already exists
    if hasattr(instance, 'profile'):
        profile = instance.profile
        # Keep superuser roles enforced
        if instance.is_superuser or instance.is_staff:
            if profile.role != 'admin':
                profile.role = 'admin'
        profile.save()

@receiver(post_save, sender=ScrapRequest)
def award_points_on_completion(sender, instance, **kwargs):
    """Award points and calculate carbon savings when a request is marked completed."""
    if instance.status == 'completed' and not instance.points_awarded:
        try:
            profile = instance.customer.profile
            from decimal import Decimal
            
            # Use the total_weight property (which handles both old and itemized requests)
            # Ensure it's a Decimal type for calculations
            try:
                total_weight = Decimal(str(instance.total_weight or 0))
            except:
                total_weight = Decimal('0.0')
            
            # Simple scoring logic: 10 points per kg
            award_points = int(total_weight * 10)
            
            # Carbon saved calculation constants
            co2_factors = {
                'Paper': 0.5,
                'Plastic': 1.2,
                'Metal': 2.5,
                'Iron': 1.8,
                'Copper': 3.5,
                'Aluminum': 4.0,
                'E-waste': 2.0,
            }
            
            total_carbon_kg = Decimal('0.0')
            
            # Check for itemized categories
            items = instance.items.all()
            if items.exists():
                for item in items:
                    factor = Decimal('1.0') # Default
                    for name, val in co2_factors.items():
                        if name.lower() in item.category.name.lower():
                            factor = Decimal(str(val))
                            break
                    total_carbon_kg += item.weight * factor
            else:
                # Fallback for old requests
                factor = Decimal('1.0')
                if instance.category:
                    for name, val in co2_factors.items():
                        if name.lower() in instance.category.name.lower():
                            factor = Decimal(str(val))
                            break
                total_carbon_kg = total_weight * factor
            
            # Award to profile
            profile.points += award_points
            profile.carbon_saved += total_carbon_kg
            profile.save()
            
            # Mark request so we don't double award
            ScrapRequest.objects.filter(pk=instance.pk).update(points_awarded=True)
            
        except Profile.DoesNotExist:
            pass
