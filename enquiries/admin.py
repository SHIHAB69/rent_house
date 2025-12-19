from django.contrib import admin
from .models import Enquiry


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ['property', 'from_user', 'to_user', 'subject', 'status', 'created_at']
    list_filter = ['status', 'created_at', 'replied_at']
    search_fields = ['subject', 'message', 'property__property_id', 'property__title', 
                     'from_user__username', 'to_user__username']
    readonly_fields = ['created_at', 'replied_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Enquiry Information', {
            'fields': ('property', 'from_user', 'to_user', 'subject', 'message', 'status')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'replied_at'),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        """Auto-set to_user to property owner if not set"""
        if not change and not obj.to_user_id:
            obj.to_user = obj.property.owner
        super().save_model(request, obj, form, change)
