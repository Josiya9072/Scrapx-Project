from django import forms
from django.contrib.auth.models import User
from .models import Profile, ScrapRequest, ScrapCategory, ScrapItem

import re

VEHICLE_CHOICES = [
    ('', 'Select Vehicle Type'),
    ('bicycle', 'Bicycle'),
    ('motorcycle', 'Motorcycle'),
    ('three_wheeler', 'Three Wheeler (Rickshaw)'),
    ('mini_truck', 'Mini Truck (Pick-up)'),
    ('truck', 'Truck'),
]

AREA_CHOICES = [
    ('', 'Select Service Area'),
    ('north', 'North Zone'),
    ('south', 'South Zone'),
    ('east', 'East Zone'),
    ('west', 'West Zone'),
    ('central', 'Central City'),
    ('suburbs', 'Suburbs'),
]

class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control form-control-scrapp', 'placeholder': 'Password'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control form-control-scrapp', 'placeholder': 'Confirm Password'}))
    role = forms.ChoiceField(choices=[('customer', 'Customer'), ('collector', 'Collector')], widget=forms.Select(attrs={'class': 'form-select form-select-scrapp', 'id': 'id_role'}))
    phone = forms.CharField(max_length=15, widget=forms.TextInput(attrs={'class': 'form-control form-control-scrapp', 'placeholder': 'Phone Number'}))
    address = forms.CharField(required=False, widget=forms.Textarea(attrs={'class': 'form-control form-control-scrapp', 'placeholder': 'Address', 'rows': 2}))
    city = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-scrapp', 'placeholder': 'City'}))
    vehicle_type = forms.ChoiceField(choices=VEHICLE_CHOICES, required=False, widget=forms.Select(attrs={'class': 'form-select form-select-scrapp'}))
    service_area = forms.ChoiceField(choices=AREA_CHOICES, required=False, widget=forms.Select(attrs={'class': 'form-select form-select-scrapp'}))

    class Meta:
        model = User
        fields = ['first_name', 'username', 'email', 'password']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control form-control-scrapp', 'placeholder': 'Full Name'}),
            'username': forms.TextInput(attrs={'class': 'form-control form-control-scrapp', 'placeholder': 'Username'}),
            'email': forms.EmailInput(attrs={'class': 'form-control form-control-scrapp', 'placeholder': 'Email'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Email already exists.")
        return email

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if not re.match(r'^\+?1?\d{9,15}$', phone):
            raise forms.ValidationError("Enter a valid phone number.")
        return phone

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        role = cleaned_data.get("role")
        
        if password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match")
            
        if role == 'customer':
            if not cleaned_data.get('address'):
                self.add_error('address', "Address is required for customers.")
        elif role == 'collector':
            if not cleaned_data.get('vehicle_type'):
                self.add_error('vehicle_type', "Vehicle Type is required for collectors.")
            if not cleaned_data.get('service_area'):
                self.add_error('service_area', "Service Area is required for collectors.")
                
        return cleaned_data

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['phone', 'address', 'city', 'vehicle_type', 'service_area', 'upi_id', 'bank_details']
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control form-control-scrapp', 'placeholder': 'Phone Number'}),
            'address': forms.Textarea(attrs={'class': 'form-control form-control-scrapp', 'placeholder': 'Full Address', 'rows': 3}),
            'city': forms.TextInput(attrs={'class': 'form-control form-control-scrapp', 'placeholder': 'City'}),
            'vehicle_type': forms.Select(choices=VEHICLE_CHOICES, attrs={'class': 'form-select form-select-scrapp'}),
            'service_area': forms.Select(choices=AREA_CHOICES, attrs={'class': 'form-select form-select-scrapp'}),
            'upi_id': forms.TextInput(attrs={'class': 'form-control form-control-scrapp', 'placeholder': 'UPI ID (e.g. name@okaxis)'}),
            'bank_details': forms.Textarea(attrs={'class': 'form-control form-control-scrapp', 'placeholder': 'Account Number, IFSC, Bank Name', 'rows': 2}),
        }

class ScrapRequestForm(forms.ModelForm):
    class Meta:
        model = ScrapRequest
        fields = ['address', 'pickup_date', 'preferred_time', 'latitude', 'longitude']
        widgets = {
            'address': forms.Textarea(attrs={'class': 'form-control form-control-scrapp', 'placeholder': 'Pickup Address', 'rows': 3, 'required': 'required'}),
            'pickup_date': forms.DateInput(attrs={'class': 'form-control form-control-scrapp', 'type': 'date', 'required': 'required'}),
            'preferred_time': forms.Select(attrs={'class': 'form-select form-select-scrapp', 'required': 'required'}),
            'latitude': forms.HiddenInput(attrs={'id': 'id_latitude'}),
            'longitude': forms.HiddenInput(attrs={'id': 'id_longitude'}),
        }

class ScrapItemForm(forms.ModelForm):
    class Meta:
        model = ScrapItem
        fields = ['category', 'weight', 'image']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select form-select-scrapp', 'required': 'required'}),
            'weight': forms.NumberInput(attrs={'class': 'form-control form-control-scrapp', 'placeholder': 'Weight (kg)', 'required': 'required'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control form-control-scrapp'}),
        }

class ScrapCategoryForm(forms.ModelForm):
    class Meta:
        model = ScrapCategory
        fields = ['name', 'price_per_kg', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Category Name'}),
            'price_per_kg': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Price per kg'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
