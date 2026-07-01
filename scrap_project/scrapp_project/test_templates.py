import os
import django
from django.template import loader
from django.test import RequestFactory

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from django.contrib.auth.models import User
from scrapp.models import ScrapRequest, ScrapCategory

def test_render():
    templates = ['scrapp/admin_requests.html', 'scrapp/admin_dashboard.html', 'scrapp/customer_dashboard.html']
    for template_name in templates:
        try:
            t = loader.get_template(template_name)
            context = {
                'all_requests': ScrapRequest.objects.all(),
                'collectors': User.objects.filter(profile__role='collector'),
                'status_filter': '',
                'total_users': 0,
                'total_requests': 0,
                'pending_requests': 0,
                'completed_requests': 0,
                'categories': [],
                'all_profiles': [],
            }
            html = t.render(context)
            print(f"Successfully rendered {template_name}")
        except Exception as e:
            print(f"Error rendering {template_name}: {e}")

if __name__ == "__main__":
    test_render()
