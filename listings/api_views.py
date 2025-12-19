from rest_framework import generics, filters
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django_filters.rest_framework import DjangoFilterBackend
from .models import Property
from .serializers import (
    PropertySerializer, PropertyListSerializer, PropertyCreateSerializer
)
from .permissions import IsOwnerOrReadOnly


class PropertyListAPIView(generics.ListCreateAPIView):
    """
    API endpoint for listing and creating properties.
    
    GET: List all available properties (filtered by status='AVAILABLE')
    POST: Create a new property (requires authentication)
    """
    queryset = Property.objects.filter(status='AVAILABLE').order_by('-created_at')
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['property_type', 'category', 'status', 'sub_area']
    search_fields = ['title', 'description', 'short_address']
    ordering_fields = ['monthly_rent', 'created_at', 'size_sqft']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PropertyCreateSerializer
        return PropertyListSerializer
    
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class PropertyDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    """
    API endpoint for retrieving, updating, or deleting a property.
    
    GET: Retrieve property details
    PUT/PATCH: Update property (owner only)
    DELETE: Delete property (owner only)
    """
    queryset = Property.objects.all()
    serializer_class = PropertySerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    lookup_field = 'pk'

