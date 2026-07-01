from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps

def role_required(allowed_roles=[]):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            
            # Superusers always count as admin
            user_role = getattr(request.user, 'profile', None)
            user_role = user_role.role if user_role else 'customer'
            if request.user.is_superuser:
                user_role = 'admin'

            if user_role in allowed_roles or request.user.is_superuser:
                return view_func(request, *args, **kwargs)
            else:
                messages.error(request, "You are not authorized to view this page.")
                if user_role == 'customer':
                    return redirect('customer_dashboard')
                elif user_role == 'collector':
                    return redirect('collector_dashboard')
                elif user_role == 'admin':
                    return redirect('admin_dashboard')
                return redirect('login')
        return _wrapped_view
    return decorator

def customer_required(view_func):
    return role_required(allowed_roles=['customer'])(view_func)

def collector_required(view_func):
    return role_required(allowed_roles=['collector'])(view_func)

def admin_required(view_func):
    return role_required(allowed_roles=['admin'])(view_func)
