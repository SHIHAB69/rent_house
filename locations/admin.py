from django.contrib import admin
from .models import Division, District, Area, SubArea


class DistrictInline(admin.StackedInline):
    """Inline admin for Districts in Division admin"""
    model = District
    extra = 1
    show_change_link = True


class AreaInline(admin.StackedInline):
    """Inline admin for Areas in District admin"""
    model = Area
    extra = 1
    show_change_link = True


class SubAreaInline(admin.StackedInline):
    """Inline admin for SubAreas in Area admin"""
    model = SubArea
    extra = 1
    show_change_link = True


@admin.register(Division)
class DivisionAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']
    inlines = [DistrictInline]
    ordering = ['name']


@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    list_display = ['name', 'division', 'created_at']
    list_filter = ['division', 'created_at']
    search_fields = ['name', 'division__name']
    inlines = [AreaInline]
    ordering = ['division__name', 'name']


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    list_display = ['name', 'district', 'get_division', 'created_at']
    list_filter = ['district__division', 'created_at']
    search_fields = ['name', 'district__name']
    inlines = [SubAreaInline]
    ordering = ['district__name', 'name']
    
    def get_division(self, obj):
        return obj.district.division.name
    get_division.short_description = 'Division'
    get_division.admin_order_field = 'district__division'


@admin.register(SubArea)
class SubAreaAdmin(admin.ModelAdmin):
    list_display = ['name', 'area', 'get_district', 'get_division', 'created_at']
    list_filter = ['area__district__division', 'created_at']
    search_fields = ['name', 'area__name', 'area__district__name']
    ordering = ['area__district__name', 'area__name', 'name']
    
    def get_district(self, obj):
        return obj.area.district.name
    get_district.short_description = 'District'
    get_district.admin_order_field = 'area__district'
    
    def get_division(self, obj):
        return obj.area.district.division.name
    get_division.short_description = 'Division'
    get_division.admin_order_field = 'area__district__division'
