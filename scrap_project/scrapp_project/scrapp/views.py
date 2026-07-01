import json
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Count, Sum
from django.forms import inlineformset_factory
from .forms import UserRegistrationForm, ProfileForm, ScrapRequestForm, ScrapCategoryForm, ScrapItemForm
from .models import Profile, ScrapCategory, ScrapRequest, ScrapItem, PickupHistory, Notification
from .decorators import customer_required, collector_required, admin_required

def home_view(request):
    return render(request, 'scrapp/index.html')

def best_prices_view(request):
    categories = ScrapCategory.objects.filter(is_active=True).order_by('-price_per_kg')
    highest_paying = categories.first()
    
    # Simple smart logic for eco impact (made up constants)
    # CO2 saved per kg (approximate)
    co2_factors = {
        'Paper': 0.5,
        'Plastic': 1.2,
        'Metal': 2.5,
        'Iron': 1.8,
        'Copper': 3.5,
        'Aluminum': 4.0,
        'E-waste': 2.0,
    }
    
    import json
    base_template = 'base.html'
    if request.user.is_authenticated and request.user.profile.role == 'admin':
        base_template = 'admin_base.html'

    context = {
        'categories': categories,
        'highest_paying': highest_paying,
        'co2_factors_json': json.dumps(co2_factors),
        'base_template': base_template,
    }
    return render(request, 'scrapp/best_prices.html', context)

def eco_impact_view(request):
    # System-wide statistics
    completed_requests = ScrapRequest.objects.filter(status='completed').select_related('category')
    total_weight = float(completed_requests.aggregate(Sum('weight'))['weight__sum'] or 0)
    
    # Simple CO2 calculation logic
    co2_factors = {
        'Paper': 0.5,
        'Plastic': 1.2,
        'Metal': 2.5,
        'Iron': 1.8,
        'Copper': 3.5,
        'Aluminum': 4.0,
        'E-waste': 2.0,
    }
    
    total_co2 = 0.0
    for req in completed_requests:
        items = req.items.all()
        if items.exists():
            for item in items:
                factor = 1.0
                for key, val in co2_factors.items():
                    if key in item.category.name:
                        factor = val
                        break
                total_co2 += float(item.weight) * factor
        elif req.category and req.weight: # Fallback for old requests
            factor = 1.0
            for key, val in co2_factors.items():
                if key in req.category.name:
                    factor = val
                    break
            total_co2 += float(req.weight) * factor
        
    # User specific statistics
    user_weight = 0.0
    user_co2 = 0.0
    green_score = 0
    badge = "Bronze Recycler"
    
    if request.user.is_authenticated:
        profile = request.user.profile
        user_requests = completed_requests.filter(customer=request.user)
        user_weight = float(user_requests.aggregate(Sum('weight'))['weight__sum'] or 0)
        user_co2 = float(profile.carbon_saved)
        green_score = profile.points
        
        if green_score > 1000:
            badge = "Diamond Guardian"
        elif green_score > 500:
            badge = "Gold Earth-Saver"
        elif green_score > 200:
            badge = "Silver Eco-Warrior"

    # Data for a simple impact chart (Weight by Category)
    category_data = completed_requests.values('category__name').annotate(total=Sum('weight')).order_by('-total')
    labels = [c['category__name'] or 'Uncategorized' for c in category_data]
    values = [float(c['total'] or 0) for c in category_data]

    base_template = 'base.html'
    if request.user.is_authenticated and request.user.profile.role == 'admin':
        base_template = 'admin_base.html'

    context = {
        'total_weight': float(f"{total_weight:.1f}"),
        'total_co2': float(f"{total_co2:.1f}"),
        'user_weight': float(f"{user_weight:.1f}"),
        'user_co2': float(f"{user_co2:.1f}"),
        'green_score': green_score,
        'badge': badge,
        'chart_labels': json.dumps(labels),
        'chart_values': json.dumps(values),
        'base_template': base_template,
    }
    return render(request, 'scrapp/eco_impact.html', context)

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            
            # Signals automatically create the profile, so we just update the specific fields
            profile = user.profile
            profile.role = form.cleaned_data.get('role')
            profile.phone = form.cleaned_data.get('phone')
            profile.address = form.cleaned_data.get('address')
            profile.city = form.cleaned_data.get('city')
            profile.vehicle_type = form.cleaned_data.get('vehicle_type')
            profile.service_area = form.cleaned_data.get('service_area')
            profile.save()
            
            # Registration successful!
            role_type = form.cleaned_data.get('role')
            if role_type == 'customer':
                messages.success(request, "Registration successful! You can now login and start selling.")
            else:
                messages.success(request, "Registration successful! Your collector account is pending admin approval. You will be able to login once an administrator approves your request.")
            return redirect('login')
    else:
        form = UserRegistrationForm()
    return render(request, 'scrapp/register.html', {'form': form, 'is_auth_page': True})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        login_data = request.POST.copy()
        username_or_email = login_data.get('username')
        
        # Check if login is email vs username
        if '@' in username_or_email:
            try:
                user_obj = User.objects.get(email=username_or_email)
                login_data['username'] = user_obj.username
            except User.DoesNotExist:
                pass
        
        form = AuthenticationForm(data=login_data)
        if form.is_valid():
            user = form.get_user()
            profile = getattr(user, 'profile', None)
            
            # Customers and Admins can log in. Collectors need approval.
            if profile and profile.role == 'collector' and not profile.is_approved:
                messages.error(request, "Your collector account is pending admin approval. Please wait for an administrator to activate it.")
                return redirect('login')
                
            login(request, user)
            role_name = (profile.role if profile else "User").capitalize()
            messages.success(request, f"Welcome back, {user.username}! Logged in as {role_name}.")
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'scrapp/login.html', {'form': form, 'is_auth_page': True})

@login_required
def logout_view(request):
    logout(request)
    return redirect('home')

@login_required
def dashboard_redirect(request):
    try:
        profile = request.user.profile
    except Profile.DoesNotExist:
        # Create profile if it somehow doesn't exist
        profile = Profile.objects.create(user=request.user)
        
    role = profile.role
    if role == 'customer':
        return redirect('customer_dashboard')
    elif role == 'collector':
        return redirect('collector_dashboard')
    elif role == 'admin' or request.user.is_superuser:
        return redirect('admin_dashboard')
    return redirect('customer_dashboard') # Default fallback

@login_required
@customer_required
def customer_dashboard(request):
    requests = ScrapRequest.objects.filter(customer=request.user).order_by('-created_at')
    total_requests = requests.count()
    completed_requests = requests.filter(status='completed').count()
    pending_requests = requests.filter(status='pending').count()
    
    import json
    co2_factors = {
        'Paper': 0.5,
        'Plastic': 1.2,
        'Metal': 2.5,
        'Iron': 1.8,
        'Copper': 3.5,
        'Aluminum': 4.0,
        'E-waste': 2.0,
    }
    categories = ScrapCategory.objects.filter(is_active=True).order_by('-price_per_kg')
    
    context = {
        'total_requests': total_requests,
        'completed_requests': completed_requests,
        'pending_requests': pending_requests,
        'recent_requests': requests[:5],
        'categories': categories,
        'co2_factors_json': json.dumps(co2_factors),
    }
    return render(request, 'scrapp/customer_dashboard.html', context)

@login_required
@collector_required
def collector_dashboard(request):
    from django.utils import timezone
    from datetime import timedelta
    from django.db.models import Avg

    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Only requests assigned to that collector are visible
    assigned_jobs = ScrapRequest.objects.filter(assigned_collector=request.user, status='accepted').order_by('-created_at')
    # Requests specifically assigned by admin but not yet accepted by collector
    new_assignments = ScrapRequest.objects.filter(assigned_collector=request.user, status='pending').order_by('-created_at')
    
    completed_jobs = ScrapRequest.objects.filter(assigned_collector=request.user, status='completed')
    earnings_history = PickupHistory.objects.filter(collector=request.user).select_related('request', 'request__category', 'request__customer').order_by('-completed_at')
    total_earnings = earnings_history.aggregate(Sum('earnings'))['earnings__sum'] or 0

    # 1. Daily Progress
    daily_goal = 5 # Default goal
    today_completed_count = completed_jobs.filter(created_at__gte=today_start).count()
    progress_percentage = min(100, int((today_completed_count / daily_goal) * 100))
    # Circle circumference is ~440. Offset = 440 - (440 * percentage / 100)
    dash_offset = 440 - (440 * progress_percentage / 100)

    # 2. Earnings Trends (Last 7 days vs Previous 7 days)
    last_7_days = now - timedelta(days=7)
    prev_7_days_start = now - timedelta(days=14)
    
    current_week_earnings = earnings_history.filter(completed_at__gte=last_7_days).aggregate(Sum('earnings'))['earnings__sum'] or 0
    prev_week_earnings = earnings_history.filter(completed_at__gte=prev_7_days_start, completed_at__lt=last_7_days).aggregate(Sum('earnings'))['earnings__sum'] or 0
    earnings_delta = float(current_week_earnings - prev_week_earnings)

    # 3. Chart Data (Last 7 days daily)
    days = []
    daily_earnings = []
    for i in range(6, -1, -1):
        day = (now - timedelta(days=i)).date()
        days.append(day.strftime('%a'))
        day_start = timezone.make_aware(timezone.datetime.combine(day, timezone.datetime.min.time()))
        day_end = timezone.make_aware(timezone.datetime.combine(day, timezone.datetime.max.time()))
        amt = earnings_history.filter(completed_at__range=(day_start, day_end)).aggregate(Sum('earnings'))['earnings__sum'] or 0
        daily_earnings.append(float(amt))

    # 4. Ratings & Feedback
    from .models import Review
    reviews = Review.objects.filter(collector=request.user).order_by('-created_at')
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 5.0
    
    context = {
        'assigned_jobs': assigned_jobs,
        'new_assignments': new_assignments,
        'completed_jobs_count': completed_jobs.count(),
        'completed_jobs': completed_jobs.order_by('-created_at')[:10],  # Recent completed
        'total_earnings': float(total_earnings),
        'recent_earnings': earnings_history[:5],
        
        # New Analytics
        'daily_goal': daily_goal,
        'today_completed': today_completed_count,
        'progress_percentage': progress_percentage,
        'dash_offset': dash_offset,
        'current_week_earnings': float(current_week_earnings),
        'prev_week_earnings': float(prev_week_earnings),
        'earnings_delta': earnings_delta,
        'chart_days': json.dumps(days),
        'chart_earnings': json.dumps(daily_earnings),
        'avg_rating': round(float(avg_rating), 1),
        'recent_reviews': reviews[:5]
    }
    return render(request, 'scrapp/collector_dashboard.html', context)

@login_required
@admin_required
def admin_dashboard(request):
    total_users = Profile.objects.exclude(role='admin').count()
    total_requests = ScrapRequest.objects.count()
    pending_requests = ScrapRequest.objects.filter(status='pending').count()
    completed_requests = ScrapRequest.objects.filter(status='completed').count()
    
    categories = ScrapCategory.objects.all().order_by('name')
    # List of all requests for admin to view
    all_requests = ScrapRequest.objects.all().select_related('customer', 'category', 'assigned_collector').order_by('-created_at')
    # Collectors for assignment dropdown
    collectors = User.objects.filter(profile__role='collector').order_by('username')
    all_profiles = Profile.objects.exclude(role='admin').select_related('user').order_by('-created_at')
    
    unpaid_requests = ScrapRequest.objects.filter(status='completed', is_paid=False).count()
    pending_users_count = Profile.objects.filter(is_approved=False).count()

    # Calculate total revenue from completed requests
    completed_jobs = ScrapRequest.objects.filter(status='completed')
    total_revenue = sum(req.total_price for req in completed_jobs)

    context = {
        'total_users': total_users,
        'total_requests': total_requests,
        'pending_requests': pending_requests,
        'completed_requests': completed_requests,
        'categories': categories,
        'all_requests': all_requests,
        'collectors': collectors,
        'all_profiles': all_profiles,
        'unpaid_requests': unpaid_requests,
        'pending_users_count': pending_users_count,
        'total_revenue': total_revenue,
    }
    return render(request, 'scrapp/admin_dashboard.html', context)

@login_required
@admin_required
def assign_request(request, pk):
    if request.method == 'POST':
        collector_id = request.POST.get('collector')
        scrap_request = get_object_or_404(ScrapRequest, pk=pk)
        collector = get_object_or_404(User, pk=collector_id)
        
        scrap_request.assigned_collector = collector
        scrap_request.save()
        
        # Notify Collector
        Notification.objects.create(
            user=collector,
            title="New Job Assigned",
            message=f"You have been assigned to Scrap Request #{pk} for {scrap_request.customer.username}.",
            notification_type='assignment',
            link='/dashboard/collector/'
        )
        
        messages.success(request, f"Request #{pk} assigned to {collector.username}")
    return redirect('admin_dashboard')

@login_required
@customer_required
def create_request(request):
    ScrapItemFormSet = inlineformset_factory(ScrapRequest, ScrapItem, form=ScrapItemForm, extra=0, can_delete=True, min_num=1, validate_min=True)
    
    if request.method == 'POST':
        form = ScrapRequestForm(request.POST)
        formset = ScrapItemFormSet(request.POST, request.FILES)
        
        if form.is_valid() and formset.is_valid():
            scrap_request = form.save(commit=False)
            scrap_request.customer = request.user
            scrap_request.save()
            
            formset.instance = scrap_request
            formset.save()

            # Notify all Admins
            from .models import User
            admins = User.objects.filter(profile__role='admin')
            for admin in admins:
                Notification.objects.create(
                    user=admin,
                    title="New Pickup Request",
                    message=f"{request.user.username} has submitted a new scrap pickup request with {scrap_request.items.count()} items.",
                    notification_type='system',
                    link='/management/requests/'
                )

            messages.success(request, "Pickup request created successfully!")
            return redirect('customer_dashboard')
    else:
        form = ScrapRequestForm()
        formset = ScrapItemFormSet()
        
    return render(request, 'scrapp/create_request.html', {
        'form': form,
        'formset': formset
    })

@login_required
def history_view(request):
    if request.user.profile.role == 'customer':
        history = ScrapRequest.objects.filter(customer=request.user).order_by('-created_at')
    elif request.user.profile.role == 'collector':
        history = ScrapRequest.objects.filter(assigned_collector=request.user).order_by('-created_at')
    else:
        history = ScrapRequest.objects.all().order_by('-created_at')
        
    base_template = 'base.html'
    if request.user.profile.role == 'admin':
        base_template = 'admin_base.html'
        
    return render(request, 'scrapp/history.html', {
        'history': history,
        'base_template': base_template,
    })

@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user.profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('profile')
    else:
        form = ProfileForm(instance=request.user.profile)
    base_template = 'base.html'
    extra_context = {}
    if request.user.profile.role == 'admin':
        base_template = 'admin_base.html'
        # Add some admin-specific stats for the profile page
        extra_context = {
            'total_users_count': User.objects.count(),
            'total_categories_count': ScrapCategory.objects.count(),
            'platform_requests_count': ScrapRequest.objects.count(),
        }
        
    context = {
        'form': form,
        'base_template': base_template,
    }
    context.update(extra_context)
    return render(request, 'scrapp/profile.html', context)

@login_required
@collector_required
def accept_request(request, pk):
    scrap_request = get_object_or_404(ScrapRequest, pk=pk, status='pending')
    scrap_request.assigned_collector = request.user
    scrap_request.status = 'accepted'
    scrap_request.save()
    
    # Notify Customer
    Notification.objects.create(
        user=scrap_request.customer,
        title="Collector Accepted Pickup",
        message=f"{request.user.username} has accepted your scrap pickup request and will arrive soon.",
        notification_type='status_update',
        link='/request/history/'
    )
    
    messages.success(request, "Job accepted successfully!")
    return redirect('collector_dashboard')

@login_required
@collector_required
def complete_request(request, pk):
    # Allow looking up requests that are either 'accepted' or already 'completed' 
    # to handle retries gracefully.
    scrap_request = get_object_or_404(ScrapRequest, pk=pk, assigned_collector=request.user)
    
    if scrap_request.status == 'completed':
        messages.info(request, "This job has already been marked as completed.")
        return redirect('collector_dashboard')

    if scrap_request.status != 'accepted':
        messages.error(request, "Only accepted jobs can be completed.")
        return redirect('collector_dashboard')
    
    if request.method == 'POST':
        # Update weights for each item if they exist
        items = scrap_request.items.all()
        if items.exists():
            for item in items:
                weight_key = f'weight_{item.id}'
                new_weight = request.POST.get(weight_key)
                if new_weight:
                    try:
                        item.weight = Decimal(str(new_weight))
                        item.save()
                    except (ValueError, TypeError):
                        pass
        else:
            # Fallback for legacy requests
            legacy_weight = request.POST.get('legacy_weight')
            if legacy_weight:
                try:
                    scrap_request.weight = Decimal(str(legacy_weight))
                    scrap_request.save()
                except (ValueError, TypeError):
                    pass

        scrap_request.status = 'completed'
        scrap_request.weight_verified = True
        scrap_request.save()
        
        # Notify Customer
        Notification.objects.create(
            user=scrap_request.customer,
            title="Pickup Completed! ✅",
            message=f"Your scrap request #{pk} has been completed. The collector has verified the weight and updated your bill.",
            notification_type='status_update',
            link='/request/history/'
        )
        
        # Calculate earnings from total price (which sums all updated items)
        earnings = scrap_request.total_price
        PickupHistory.objects.create(
            request=scrap_request,
            collector=request.user,
            earnings=earnings
        )
        
        messages.success(request, f"Job marked as completed! Final weight verified and ₹{earnings} earned.")
        return redirect('collector_dashboard')
    
    # If somehow reached via GET, redirect back
    return redirect('collector_dashboard')

# ── ADMIN-ONLY VIEWS ─────────────────────────────────────────────────────────

@login_required
@admin_required
def admin_add_category(request):
    """Admin can add a new scrap category with name, price, and active status."""
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        price_per_kg = request.POST.get('price_per_kg', '').strip()
        description = request.POST.get('description', '').strip()
        recycling_uses = request.POST.get('recycling_uses', '').strip()
        environmental_benefits = request.POST.get('environmental_benefits', '').strip()
        is_active = request.POST.get('is_active') == 'on'
        
        if name and price_per_kg:
            ScrapCategory.objects.create(
                name=name,
                price_per_kg=price_per_kg,
                description=description,
                recycling_uses=recycling_uses,
                environmental_benefits=environmental_benefits,
                is_active=is_active
            )
            messages.success(request, f"Category '{name}' added successfully!")
        else:
            messages.error(request, 'Name and price are required.')
    return redirect('admin_dashboard')

@login_required
@admin_required
def admin_toggle_category(request, pk):
    """Toggle a scrap category's active/inactive status."""
    if request.method == 'POST':
        category = get_object_or_404(ScrapCategory, pk=pk)
        category.is_active = not category.is_active
        category.save()
        state = 'activated' if category.is_active else 'deactivated'
        messages.success(request, f"Category '{category.name}' {state}.")
    return redirect('admin_dashboard')

@login_required
@admin_required
def admin_override_status(request, pk):
    """Admin can override a request's status to any value."""
    if request.method == 'POST':
        scrap_request = get_object_or_404(ScrapRequest, pk=pk)
        new_status = request.POST.get('status')
        if new_status in ['pending', 'accepted', 'completed']:
            old_status = scrap_request.status
            scrap_request.status = new_status
            scrap_request.save()
            messages.success(request, f"Request #{pk} status changed from '{old_status}' to '{new_status}'.")
        else:
            messages.error(request, 'Invalid status value.')
    return redirect('admin_requests')
    
@login_required
@admin_required
def admin_pay_user(request, pk):
    """Mark a scrap request as paid to the customer."""
    if request.method == 'POST':
        scrap_request = get_object_or_404(ScrapRequest, pk=pk, status='completed')
        scrap_request.is_paid = True
        from django.utils import timezone
        scrap_request.paid_at = timezone.now()
        scrap_request.save()
        
        # Notify Customer with link to invoice
        from django.urls import reverse
        invoice_link = reverse('view_invoice', kwargs={'pk': pk})
        Notification.objects.create(
            user=scrap_request.customer,
            title="Payment Received 💰",
            message=f"Your payment of ₹{scrap_request.total_price} for Request #{pk} has been processed. Download your invoice here.",
            notification_type='payment',
            link=invoice_link
        )
        
        messages.success(request, f"Payment for Request #{pk} marked as PAID to {scrap_request.customer.username}. Invoice generated.")
    return redirect('admin_requests')

@login_required
def view_invoice(request, pk):
    """Render a printable invoice for a paid request."""
    scrap_request = get_object_or_404(ScrapRequest, pk=pk, is_paid=True)
    
    # Ensure only the customer or admin can see the invoice
    if not request.user.profile.role == 'admin' and scrap_request.customer != request.user:
        messages.error(request, "You do not have permission to view this invoice.")
        return redirect('dashboard')
        
    context = {
        'req': scrap_request,
        'total_amount': scrap_request.total_price,
    }
    return render(request, 'scrapp/invoice.html', context)

@login_required
@admin_required
def admin_users_view(request):
    """Full user management – list all customers and collectors with details."""
    customers = Profile.objects.filter(role='customer').select_related('user').order_by('-created_at')
    collectors = Profile.objects.filter(role='collector').select_related('user').order_by('-created_at')
    context = {
        'customers': customers,
        'collectors': collectors,
        'total_customers': customers.count(),
        'total_collectors': collectors.count(),
    }
    return render(request, 'scrapp/admin_users.html', context)

@login_required
@admin_required
def admin_requests_view(request):
    """Full request management with filtering and status override."""
    status_filter = request.GET.get('status', '')
    all_requests = ScrapRequest.objects.select_related('customer', 'category', 'assigned_collector').order_by('-created_at')
    if status_filter in ['pending', 'accepted', 'completed']:
        all_requests = all_requests.filter(status=status_filter)
    elif status_filter == 'unpaid':
        all_requests = all_requests.filter(status='completed', is_paid=False)
    
    collectors = User.objects.filter(profile__role='collector')
    context = {
        'all_requests': all_requests,
        'collectors': collectors,
        'status_filter': status_filter,
        'total': all_requests.count(),
    }
    return render(request, 'scrapp/admin_requests.html', context)
@login_required
@admin_required
def admin_approve_user(request, pk):
    """Admin can approve a pending user registration."""
    if request.method == 'POST':
        profile = get_object_or_404(Profile, pk=pk)
        profile.is_approved = True
        profile.save()
        
        # Notify User
        Notification.objects.create(
            user=profile.user,
            title="Account Approved! 🎉",
            message="Your ScrapMarket account has been approved by the administrator. You can now login and start selling!",
            notification_type='approval',
            link='/login/'
        )
        
        messages.success(request, f"User '{profile.user.username}' has been approved and can now log in.")
    return redirect('admin_users')

@login_required
@admin_required
def admin_delete_user(request, pk):
    """Admin can delete a customer or collector."""
    if request.method == 'POST':
        profile = get_object_or_404(Profile, pk=pk)
        username = profile.user.username
        # Prevent admins from deleting other admins through this view
        if profile.role == 'admin':
            messages.error(request, "Administrators cannot be deleted from here.")
        else:
            profile.user.delete()
            messages.success(request, f"User '{username}' has been deleted successfully.")
    return redirect('admin_users')

@csrf_exempt
def chatbot_api(request):
    """Handle chatbot queries using simple rule-based logic."""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '').lower()
            
            response = "I'm sorry, I didn't catch that. I can help with prices, how to sell, and tracking requests! Try asking 'What are the rates?'"
            
            if any(word in user_message for word in ['price', 'rate', 'cost', 'money']):
                categories = ScrapCategory.objects.filter(is_active=True)
                if categories.exists():
                    price_list = "\n".join([f"• {c.name}: ₹{c.price_per_kg}/kg" for c in categories])
                    response = f"Current Scrap Rates:\n{price_list}"
                else:
                    response = "Prices are currently being updated. Please check back soon!"
            
            elif any(word in user_message for word in ['sell', 'request', 'pickup', 'how to']):
                response = "Selling is easy! \n1. Go to Dashboard\n2. Click 'Sell Scrap'\n3. Fill in the details\nA collector will be assigned to visit you."
                
            elif any(word in user_message for word in ['hi', 'hello', 'hey', 'help']):
                response = "Hello! I'm ScrapBot 🤖. I can help you with prices, selling scrap, and tracking your orders. How can I help you today?"
            
            elif any(word in user_message for word in ['track', 'status', 'order', 'my request']):
                if request.user.is_authenticated:
                    latest_req = ScrapRequest.objects.filter(customer=request.user).order_by('-created_at').first()
                    if latest_req:
                        response = f"Your latest request (#{latest_req.pk}) is: {latest_req.status.upper()}. Check 'My Requests' for history."
                    else:
                        response = "You haven't made any requests yet! Click 'Sell Scrap' to start."
                else:
                    response = "Please log in to track your specific requests."

            return JsonResponse({'status': 'success', 'message': response})
        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'message': 'Invalid JSON body.'}, status=400)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': f'Internal error: {str(e)}'}, status=500)
    return JsonResponse({'status': 'error', 'message': 'Only POST allowed'}, status=405)
@login_required
def mark_notification_read(request, pk):
    """Mark a notification as read via AJAX or Redirect."""
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.is_read = True
    notification.save()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success'})
        
    next_url = request.GET.get('next', 'dashboard')
    return redirect(next_url)

@login_required
def mark_all_notifications_read(request):
    """Mark all unread notifications for the user as read."""
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    next_url = request.GET.get('next', 'dashboard')
    return redirect(next_url)

@login_required
@customer_required
def rate_collector(request, pk):
    """Handle rating submission for a completed collector job."""
    if request.method == 'POST':
        scrap_request = get_object_or_404(ScrapRequest, pk=pk, customer=request.user, status='completed')
        rating = request.POST.get('rating')
        feedback = request.POST.get('feedback', '')
        
        if rating:
            from .models import Review
            Review.objects.update_or_create(
                request=scrap_request,
                defaults={
                    'customer': request.user,
                    'collector': scrap_request.assigned_collector,
                    'rating': int(rating),
                    'feedback': feedback
                }
            )
            messages.success(request, "Thank you for your feedback!")
        else:
            messages.error(request, "Please provide a rating.")
            
    return redirect('history')

@login_required
@admin_required
def admin_reports_view(request):
    """Admin pickup reports with filters – table view of all requests."""
    all_requests = ScrapRequest.objects.all().select_related('customer', 'category', 'assigned_collector').order_by('-created_at')

    # Apply filters
    status_filter = request.GET.get('status', '')
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')
    category_id = request.GET.get('category', '')
    collector_id = request.GET.get('collector', '')
    payment_status = request.GET.get('payment_status', '')
    customer_search = request.GET.get('customer', '')

    if status_filter in ['pending', 'accepted', 'completed']:
        all_requests = all_requests.filter(status=status_filter)
    if start_date:
        all_requests = all_requests.filter(created_at__date__gte=start_date)
    if end_date:
        all_requests = all_requests.filter(created_at__date__lte=end_date)
    if category_id:
        all_requests = all_requests.filter(category_id=category_id)
    if collector_id:
        all_requests = all_requests.filter(assigned_collector_id=collector_id)
    if payment_status == 'paid':
        all_requests = all_requests.filter(is_paid=True)
    elif payment_status == 'unpaid':
        all_requests = all_requests.filter(is_paid=False)
    if customer_search:
        all_requests = all_requests.filter(customer__username__icontains=customer_search)

    # Data for dropdowns
    categories = ScrapCategory.objects.all().order_by('name')
    collectors = User.objects.filter(profile__role='collector').order_by('username')

    # Determine dynamic report heading based on filters
    report_heading = "Pickup Reports"
    if payment_status == 'unpaid':
        report_heading = "Unpaid Reports"
    elif payment_status == 'paid':
        report_heading = "Paid Reports"
    elif status_filter == 'pending':
        report_heading = "Pending Reports"
    elif status_filter == 'accepted':
        report_heading = "Accepted Reports"
    elif status_filter == 'completed':
        report_heading = "Completed Reports"

    context = {
        'report_heading': report_heading,
        'all_requests': all_requests,
        'total_count': all_requests.count(),
        'status_filter': status_filter,
        'start_date': start_date,
        'end_date': end_date,
        'selected_category': category_id,
        'selected_collector': collector_id,
        'payment_status': payment_status,
        'customer_search': customer_search,
        'categories': categories,
        'collectors': collectors,
    }
    return render(request, 'scrapp/admin_reports.html', context)

@login_required
@admin_required
def generate_user_report(request, pk):
    """Generate a printable report for a specific user."""
    from django.utils import timezone
    from datetime import timedelta

    user = get_object_or_404(User, pk=pk)
    profile = user.profile
    all_requests = ScrapRequest.objects.filter(customer=user).select_related('category', 'assigned_collector').order_by('-created_at')

    total_requests = all_requests.count()
    completed_requests = all_requests.filter(status='completed')
    pending_requests = all_requests.filter(status='pending')
    accepted_requests = all_requests.filter(status='accepted')

    # Financial summary
    total_amount = sum(req.total_price for req in completed_requests)
    paid_amount = sum(req.total_price for req in completed_requests.filter(is_paid=True))
    unpaid_amount = sum(req.total_price for req in completed_requests.filter(is_paid=False))

    # Weight summary
    total_weight = sum(float(req.total_weight) for req in completed_requests)

    # Category breakdown
    category_breakdown = {}
    for req in completed_requests:
        items = req.items.all()
        if items.exists():
            for item in items:
                cat_name = item.category.name
                cat_weight = float(item.weight or 0)
                cat_amount = float(item.subtotal or 0)
                if cat_name not in category_breakdown:
                    category_breakdown[cat_name] = {'weight': 0, 'amount': 0, 'count': 0}
                category_breakdown[cat_name]['weight'] += cat_weight
                category_breakdown[cat_name]['amount'] += cat_amount
                category_breakdown[cat_name]['count'] += 1
        elif req.category:
            cat_name = req.category.name
            cat_weight = float(req.weight or 0)
            cat_amount = float(req.total_price or 0)
            if cat_name not in category_breakdown:
                category_breakdown[cat_name] = {'weight': 0, 'amount': 0, 'count': 0}
            category_breakdown[cat_name]['weight'] += cat_weight
            category_breakdown[cat_name]['amount'] += cat_amount
            category_breakdown[cat_name]['count'] += 1

    context = {
        'report_user': user,
        'profile': profile,
        'all_requests': all_requests,
        'total_requests': total_requests,
        'completed_count': completed_requests.count(),
        'pending_count': pending_requests.count(),
        'accepted_count': accepted_requests.count(),
        'total_amount': total_amount,
        'paid_amount': paid_amount,
        'unpaid_amount': unpaid_amount,
        'total_weight': total_weight,
        'category_breakdown': category_breakdown,
        'generated_at': timezone.now(),
    }
    return render(request, 'scrapp/user_report.html', context)
@login_required
@collector_required
def collector_report(request):
    """Generate a filterable report for the logged-in collector."""

    collector = request.user
    all_jobs = ScrapRequest.objects.filter(assigned_collector=collector).select_related('customer', 'category').order_by('-created_at')

    # Apply filters
    status_filter = request.GET.get('status', '')
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')

    if status_filter in ['pending', 'accepted', 'completed']:
        all_jobs = all_jobs.filter(status=status_filter)
    if start_date:
        all_jobs = all_jobs.filter(created_at__date__gte=start_date)
    if end_date:
        all_jobs = all_jobs.filter(created_at__date__lte=end_date)

    report_heading = "Pickup Reports"
    if status_filter == 'pending':
        report_heading = "Pending Reports"
    elif status_filter == 'accepted':
        report_heading = "Accepted Reports"
    elif status_filter == 'completed':
        report_heading = "Completed Reports"

    context = {
        'report_heading': report_heading,
        'collector': collector,
        'all_jobs': all_jobs,
        'total_count': all_jobs.count(),
        'status_filter': status_filter,
        'start_date': start_date,
        'end_date': end_date,
    }
    return render(request, 'scrapp/collector_report.html', context)

@login_required
@customer_required
def customer_report(request):
    """Generate a filterable report for the logged-in customer."""

    user = request.user
    all_requests = ScrapRequest.objects.filter(customer=user).select_related('category', 'assigned_collector').order_by('-created_at')

    # Apply filters
    status_filter = request.GET.get('status', '')
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')

    if status_filter in ['pending', 'accepted', 'completed']:
        all_requests = all_requests.filter(status=status_filter)
    if start_date:
        all_requests = all_requests.filter(created_at__date__gte=start_date)
    if end_date:
        all_requests = all_requests.filter(created_at__date__lte=end_date)

    report_heading = "Pickup Reports"
    if status_filter == 'pending':
        report_heading = "Pending Reports"
    elif status_filter == 'accepted':
        report_heading = "Accepted Reports"
    elif status_filter == 'completed':
        report_heading = "Completed Reports"

    context = {
        'report_heading': report_heading,
        'report_user': user,
        'all_requests': all_requests,
        'total_count': all_requests.count(),
        'status_filter': status_filter,
        'start_date': start_date,
        'end_date': end_date,
    }
    return render(request, 'scrapp/customer_report.html', context)
