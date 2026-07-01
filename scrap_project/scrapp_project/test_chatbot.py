import os
import django
import json
from django.test import RequestFactory

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from scrapp.views import chatbot_api

rf = RequestFactory()
body = json.dumps({'message': 'hi'})
request = rf.post('/api/chatbot/', data=body, content_type='application/json')

# We'll call the logic directly to see the exception
try:
    data = json.loads(body)
    user_message = data.get('message', '').lower()
    print(f"User message: {user_message}")
    
    # Simulate DB access
    from scrapp.models import ScrapCategory
    categories = ScrapCategory.objects.filter(is_active=True)
    print(f"Active categories found: {categories.count()}")
    
    # Mocking authenticated user if needed
    from django.contrib.auth.models import User
    admin_user = User.objects.get(username='admin')
    request.user = admin_user
    
    # Now call the view
    response = chatbot_api(request)
    print(f"Response status: {response.status_code}")
    print(f"Response content: {response.content.decode()}")
except Exception as e:
    import traceback
    traceback.print_exc()
