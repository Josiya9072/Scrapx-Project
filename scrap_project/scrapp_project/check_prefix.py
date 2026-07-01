import os
import django
from django.forms import inlineformset_factory

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scrapp_project.settings')
django.setup()

from scrapp.models import ScrapRequest, ScrapItem
from scrapp.forms import ScrapItemForm

ScrapItemFormSet = inlineformset_factory(ScrapRequest, ScrapItem, form=ScrapItemForm, extra=1)
formset = ScrapItemFormSet()
print(f"Default formset prefix: {formset.prefix}")
