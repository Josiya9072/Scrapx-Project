from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    
    # Password Reset URLs
    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='scrapp/password_reset_form.html'), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='scrapp/password_reset_done.html'), name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='scrapp/password_reset_confirm.html'), name='password_reset_confirm'),
    path('password-reset-complete/', auth_views.PasswordResetCompleteView.as_view(template_name='scrapp/password_reset_complete.html'), name='password_reset_complete'),

    path('dashboard/', views.dashboard_redirect, name='dashboard'),
    path('dashboard/customer/', views.customer_dashboard, name='customer_dashboard'),
    path('dashboard/collector/', views.collector_dashboard, name='collector_dashboard'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('request/create/', views.create_request, name='create_request'),
    path('request/history/', views.history_view, name='history'),
    path('profile/', views.profile_view, name='profile'),
    path('request/accept/<int:pk>/', views.accept_request, name='accept_request'),
    path('request/complete/<int:pk>/', views.complete_request, name='complete_request'),
    path('request/assign/<int:pk>/', views.assign_request, name='assign_request'),
    path('request/rate/<int:pk>/', views.rate_collector, name='rate_collector'),
    # Admin-specific management URLs
    path('management/category/add/', views.admin_add_category, name='admin_add_category'),
    path('management/category/toggle/<int:pk>/', views.admin_toggle_category, name='admin_toggle_category'),
    path('management/request/status/<int:pk>/', views.admin_override_status, name='admin_override_status'),
    path('management/request/pay/<int:pk>/', views.admin_pay_user, name='admin_pay_user'),
    path('management/users/', views.admin_users_view, name='admin_users'),
    path('management/user/approve/<int:pk>/', views.admin_approve_user, name='admin_approve_user'),
    path('management/user/delete/<int:pk>/', views.admin_delete_user, name='admin_delete_user'),
    path('management/requests/', views.admin_requests_view, name='admin_requests'),
    path('best-prices/', views.best_prices_view, name='best_prices'),
    path('eco-impact/', views.eco_impact_view, name='eco_impact'),
    path('api/chatbot/', views.chatbot_api, name='chatbot_api'),
    path('invoice/<int:pk>/', views.view_invoice, name='view_invoice'),
    path('notification/read/<int:pk>/', views.mark_notification_read, name='mark_notification_read'),
    path('notification/read-all/', views.mark_all_notifications_read, name='mark_all_notifications_read'),
    path('management/reports/', views.admin_reports_view, name='admin_reports'),
    path('management/reports/user/<int:pk>/', views.generate_user_report, name='generate_user_report'),
    path('collector/report/', views.collector_report, name='collector_report'),
    path('customer/report/', views.customer_report, name='customer_report'),
    path('', views.home_view, name='home'),
]
