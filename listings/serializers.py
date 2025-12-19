from rest_framework import serializers
from django.contrib.auth.models import User
from locations.serializers import SubAreaSerializer
from locations.models import SubArea
from accounts.serializers import UserSerializer
from .models import Property, PropertyImage, Facility, PropertyFacility


class FacilitySerializer(serializers.ModelSerializer):
    """Serializer for Facility model"""
    class Meta:
        model = Facility
        fields = ['id', 'name', 'icon']
        read_only_fields = ['id']


class PropertyImageSerializer(serializers.ModelSerializer):
    """Serializer for PropertyImage model"""
    class Meta:
        model = PropertyImage
        fields = ['id', 'image', 'caption', 'is_primary', 'order', 'created_at']
        read_only_fields = ['id', 'created_at']


class PropertyFacilitySerializer(serializers.ModelSerializer):
    """Serializer for PropertyFacility model"""
    facility = FacilitySerializer(read_only=True)
    facility_id = serializers.PrimaryKeyRelatedField(
        queryset=Facility.objects.all(),
        source='facility',
        write_only=True,
        required=False
    )
    
    class Meta:
        model = PropertyFacility
        fields = ['id', 'facility', 'facility_id', 'is_available', 'notes']
        read_only_fields = ['id']


class PropertyListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for property list view"""
    sub_area_name = serializers.CharField(source='sub_area.name', read_only=True)
    area_name = serializers.CharField(source='sub_area.area.name', read_only=True)
    district_name = serializers.CharField(source='sub_area.area.district.name', read_only=True)
    division_name = serializers.CharField(source='sub_area.area.district.division.name', read_only=True)
    owner_username = serializers.CharField(source='owner.username', read_only=True)
    property_type_display = serializers.CharField(source='get_property_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    primary_image = serializers.SerializerMethodField()
    
    class Meta:
        model = Property
        fields = [
            'id', 'property_id', 'title', 'property_type', 'property_type_display',
            'monthly_rent', 'size_sqft', 'bedrooms', 'bathrooms',
            'sub_area_name', 'area_name', 'district_name', 'division_name',
            'short_address', 'status', 'status_display',
            'owner_username', 'created_at', 'primary_image'
        ]
        read_only_fields = ['id', 'property_id', 'created_at']
    
    def get_primary_image(self, obj):
        """Get primary image URL"""
        primary = obj.images.filter(is_primary=True).first()
        if not primary:
            primary = obj.images.first()
        if primary:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(primary.image.url)
            return primary.image.url
        return None


class PropertySerializer(serializers.ModelSerializer):
    """Full serializer for property detail view"""
    sub_area = SubAreaSerializer(read_only=True)
    sub_area_id = serializers.PrimaryKeyRelatedField(
        queryset=SubArea.objects.all(),
        source='sub_area',
        write_only=True,
        required=False
    )
    owner = UserSerializer(read_only=True)
    owner_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source='owner',
        write_only=True,
        required=False
    )
    images = PropertyImageSerializer(many=True, read_only=True)
    property_facilities = PropertyFacilitySerializer(many=True, read_only=True)
    property_type_display = serializers.CharField(source='get_property_type_display', read_only=True)
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    gender_preference_display = serializers.CharField(source='get_gender_preference_display', read_only=True)
    
    class Meta:
        model = Property
        fields = [
            'id', 'property_id', 'title', 'description',
            'property_type', 'property_type_display',
            'category', 'category_display',
            'status', 'status_display',
            'sub_area', 'sub_area_id',
            'sector_no', 'road_no', 'house_no', 'short_address',
            'bedrooms', 'bathrooms', 'balconies', 'floor_no', 'size_sqft',
            'monthly_rent', 'advance_payment',
            'gender_preference', 'gender_preference_display',
            'available_from',
            'owner', 'owner_id',
            'contact_phone', 'contact_email',
            'images', 'property_facilities',
            'is_featured', 'views_count',
            'created_at', 'updated_at', 'information_updated_at'
        ]
        read_only_fields = [
            'id', 'property_id', 'created_at', 'updated_at',
            'information_updated_at', 'views_count'
        ]
    


class PropertyCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating properties"""
    class Meta:
        model = Property
        fields = [
            'title', 'description', 'property_type', 'category', 'status',
            'sub_area', 'sector_no', 'road_no', 'house_no', 'short_address',
            'bedrooms', 'bathrooms', 'balconies', 'floor_no', 'size_sqft',
            'monthly_rent', 'advance_payment',
            'gender_preference', 'available_from',
            'contact_phone', 'contact_email'
        ]
    
    def create(self, validated_data):
        """Set owner to current user"""
        validated_data['owner'] = self.context['request'].user
        return super().create(validated_data)

