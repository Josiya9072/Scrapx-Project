from django.contrib import admin
from .models import Profile, ScrapCategory, ScrapRequest, PickupHistory

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'city', 'created_at']
    list_filter = ['role', 'city']
    search_fields = ['user__username', 'phone', 'city']

@admin.register(ScrapCategory)
class ScrapCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'price_per_kg', 'is_active']
    list_editable = ['price_per_kg', 'is_active']
    search_fields = ['name']

@admin.register(ScrapRequest)
class ScrapRequestAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'category', 'weight', 'status', 'assigned_collector', 'created_at']
    list_filter = ['status', 'category', 'created_at']
    search_fields = ['customer__username', 'address', 'assigned_collector__username']
    actions = ['mark_as_completed']

    def mark_as_completed(self, request, queryset):
        queryset.update(status='completed')
    mark_as_completed.short_description = "Mark selected requests as completed"

@admin.register(PickupHistory)
class PickupHistoryAdmin(admin.ModelAdmin):
    list_display = ['request', 'collector', 'earnings', 'completed_at']
    list_filter = ['completed_at']
    search_fields = ['collector__username', 'request__id']
    readonly_fields = ['completed_at']
