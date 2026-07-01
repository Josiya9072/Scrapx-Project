import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from scrapp.models import ScrapRequest, User

user = User.objects.filter(username='Sreeshna').first()
if user:
    print(f"User {user.username} found.")
    requests = ScrapRequest.objects.filter(customer=user)
    print(f"Number of requests for {user.username}: {requests.count()}")
    for req in requests:
        print(f"Request ID: {req.id}, Status: {req.status}, Created at: {req.created_at}")
        items = req.items.all()
        print(f"  Items count: {items.count()}")
        for item in items:
            print(f"    Item: {item.category.name if item.category else 'No Cat'}, Weight: {item.weight}")
else:
    print("User 'Sreeshna' not found.")
