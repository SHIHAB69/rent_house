from rest_framework import serializers
from .models import Division, District, Area, SubArea


class DivisionSerializer(serializers.ModelSerializer):
    """Serializer for Division model"""
    class Meta:
        model = Division
        fields = ['id', 'name', 'created_at']
        read_only_fields = ['id', 'created_at']


class DistrictSerializer(serializers.ModelSerializer):
    """Serializer for District model"""
    division_name = serializers.CharField(source='division.name', read_only=True)
    
    class Meta:
        model = District
        fields = ['id', 'name', 'division', 'division_name', 'created_at']
        read_only_fields = ['id', 'created_at']


class AreaSerializer(serializers.ModelSerializer):
    """Serializer for Area model"""
    district_name = serializers.CharField(source='district.name', read_only=True)
    division_name = serializers.CharField(source='district.division.name', read_only=True)
    
    class Meta:
        model = Area
        fields = ['id', 'name', 'district', 'district_name', 'division_name', 'created_at']
        read_only_fields = ['id', 'created_at']


class SubAreaSerializer(serializers.ModelSerializer):
    """Serializer for SubArea model"""
    area_name = serializers.CharField(source='area.name', read_only=True)
    district_name = serializers.CharField(source='area.district.name', read_only=True)
    division_name = serializers.CharField(source='area.district.division.name', read_only=True)
    
    class Meta:
        model = SubArea
        fields = [
            'id', 'name', 'area', 'area_name',
            'district_name', 'division_name', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

