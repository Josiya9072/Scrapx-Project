from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    ROLE_CHOICES = (
        ('customer', 'Customer'),
        ('collector', 'Collector'),
        ('admin', 'Admin'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')
    phone = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    points = models.IntegerField(default=0)
    carbon_saved = models.DecimalField(max_digits=10, decimal_places=2, default=0) # in kg
    
    # Online Payment Details
    upi_id = models.CharField(max_length=100, blank=True, null=True, help_text="UPI ID for online payment")
    bank_details = models.TextField(blank=True, null=True, help_text="Bank Name, Acc No, IFSC")
    
    vehicle_type = models.CharField(max_length=50, blank=True, null=True)
    service_area = models.CharField(max_length=100, blank=True, null=True)
    
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.role}"

class ScrapCategory(models.Model):
    name = models.CharField(max_length=100)
    price_per_kg = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True, null=True)
    recycling_uses = models.TextField(blank=True, null=True, help_text="Common uses for recycled material")
    environmental_benefits = models.TextField(blank=True, null=True, help_text="Impact of recycling this material")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class ScrapRequest(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('completed', 'Completed'),
    )
    TIME_CHOICES = (
        ('morning', 'Morning (9 AM - 12 PM)'),
        ('afternoon', 'Afternoon (12 PM - 4 PM)'),
        ('evening', 'Evening (4 PM - 7 PM)'),
    )
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='scrap_requests')
    category = models.ForeignKey(ScrapCategory, on_delete=models.CASCADE, null=True, blank=True)
    weight = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    address = models.TextField()
    pickup_date = models.DateField(null=True, blank=True)
    
    preferred_time = models.CharField(max_length=20, choices=TIME_CHOICES, default='morning')
    image = models.ImageField(upload_to='scrap_images/', blank=True, null=True)  # File upload feature
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)   # Map integration
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)  # Map integration
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    assigned_collector = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_jobs')
    is_paid = models.BooleanField(default=False)
    paid_at = models.DateTimeField(null=True, blank=True)
    weight_verified = models.BooleanField(default=False)  # Track collector verification
    points_awarded = models.BooleanField(default=False)    # Gamification
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def total_price(self):
        # Calculate sum of all items in this request
        items = self.items.all()
        if items.exists():
            return sum(item.subtotal for item in items)
        # Fallback for old requests
        if self.category and self.weight:
            return self.category.price_per_kg * self.weight
        return 0

    @property
    def total_weight(self):
        from decimal import Decimal
        items = self.items.all()
        if items.exists():
            return sum(Decimal(str(item.weight or 0)) for item in items)
        return Decimal(str(self.weight or 0))

    @property
    def has_review(self):
        return hasattr(self, 'review')

    def __str__(self):
        return f"Request #{self.id} - {self.customer.username}"

class ScrapItem(models.Model):
    request = models.ForeignKey(ScrapRequest, on_delete=models.CASCADE, related_name='items')
    category = models.ForeignKey(ScrapCategory, on_delete=models.CASCADE)
    weight = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='scrap_images/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def subtotal(self):
        from decimal import Decimal
        return Decimal(str(self.category.price_per_kg or 0)) * Decimal(str(self.weight or 0))

    def __str__(self):
        return f"{self.category.name} ({self.weight}kg) for Request #{self.request.id}"

class PickupHistory(models.Model):
    request = models.ForeignKey(ScrapRequest, on_delete=models.CASCADE)
    collector = models.ForeignKey(User, on_delete=models.CASCADE)
    earnings = models.DecimalField(max_digits=10, decimal_places=2)
    completed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"History #{self.id} for Request #{self.request.id}"

class Notification(models.Model):
    NOTIFICATION_TYPES = (
        ('approval', 'Account Approval'),
        ('assignment', 'New Job Assignment'),
        ('status_update', 'Request Status Update'),
        ('payment', 'Payment Received'),
        ('system', 'System Message'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES, default='system')
    link = models.CharField(max_length=255, blank=True, null=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notification for {self.user.username}: {self.title}"

class Review(models.Model):
    request = models.OneToOneField(ScrapRequest, on_delete=models.CASCADE, related_name='review')
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews_given')
    collector = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews_received')
    rating = models.IntegerField(default=5) # 1 to 5
    feedback = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review for Request #{self.request.id} - {self.rating} Stars"
