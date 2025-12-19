from rest_framework import serializers
from listings.serializers import PropertyListSerializer
from listings.models import Property
from accounts.serializers import UserSerializer
from .models import Enquiry


class EnquirySerializer(serializers.ModelSerializer):
    """Serializer for Enquiry model"""
    property = PropertyListSerializer(read_only=True)
    property_id = serializers.PrimaryKeyRelatedField(
        queryset=Property.objects.all(),
        source='property',
        write_only=True,
        required=False
    )
    from_user = UserSerializer(read_only=True)
    to_user = UserSerializer(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Enquiry
        fields = [
            'id', 'property', 'property_id',
            'from_user', 'to_user',
            'subject', 'message', 'status', 'status_display',
            'created_at', 'replied_at'
        ]
        read_only_fields = ['id', 'created_at', 'replied_at']
    


class EnquiryCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating enquiries"""
    class Meta:
        model = Enquiry
        fields = ['property', 'subject', 'message']
    
    def create(self, validated_data):
        """Set from_user and to_user"""
        validated_data['from_user'] = self.context['request'].user
        validated_data['to_user'] = validated_data['property'].owner
        return super().create(validated_data)

