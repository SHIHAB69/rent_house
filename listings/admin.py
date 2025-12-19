from django.contrib import admin
from .models import Property, PropertyImage, Facility, PropertyFacility


class PropertyImageInline(admin.TabularInline):
    """Inline admin for Property Images"""
    model = PropertyImage
    extra = 1
    fields = ['image', 'caption', 'is_primary', 'order']


class PropertyFacilityInline(admin.TabularInline):
    """Inline admin for Property Facilities"""
    model = PropertyFacility
    extra = 1
    fields = ['facility', 'is_available', 'notes']


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ['property_id', 'title', 'property_type', 'monthly_rent', 'status', 'owner', 'created_at']
    list_filter = ['property_type', 'status', 'category', 'gender_preference', 'is_featured', 'created_at']
    search_fields = ['title', 'property_id', 'description', 'owner__username', 'owner__email']
    readonly_fields = ['property_id', 'created_at', 'updated_at', 'information_updated_at', 'views_count']
    inlines = [PropertyImageInline, PropertyFacilityInline]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('property_id', 'title', 'description', 'property_type', 'category', 'status')
        }),
        ('Location', {
            'fields': ('sub_area', 'sector_no', 'road_no', 'house_no', 'short_address')
        }),
        ('Property Details', {
            'fields': ('bedrooms', 'bathrooms', 'balconies', 'floor_no', 'size_sqft')
        }),
        ('Rent & Financial', {
            'fields': ('monthly_rent', 'advance_payment')
        }),
        ('Tenant Preferences', {
            'fields': ('gender_preference', 'available_from')
        }),
        ('Owner Information', {
            'fields': ('owner', 'contact_phone', 'contact_email')
        }),
        ('Additional Information', {
            'fields': ('is_featured', 'views_count')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'information_updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        """Auto-set owner to current user if not set"""
        if not change:  # Only for new objects
            if not obj.owner_id:
                obj.owner = request.user
        super().save_model(request, obj, form, change)


@admin.register(Facility)
class FacilityAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon']
    search_fields = ['name']
    ordering = ['name']


@admin.register(PropertyImage)
class PropertyImageAdmin(admin.ModelAdmin):
    list_display = ['property', 'image', 'is_primary', 'order', 'created_at']
    list_filter = ['is_primary', 'created_at']
    search_fields = ['property__property_id', 'property__title', 'caption']
    ordering = ['property', 'order', 'created_at']


@admin.register(PropertyFacility)
class PropertyFacilityAdmin(admin.ModelAdmin):
    list_display = ['property', 'facility', 'is_available', 'notes']
    list_filter = ['is_available', 'facility']
    search_fields = ['property__property_id', 'property__title', 'facility__name']
