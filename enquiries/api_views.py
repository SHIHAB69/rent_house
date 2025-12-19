from rest_framework import generics, permissions
from .models import Enquiry
from .serializers import EnquirySerializer, EnquiryCreateSerializer


class EnquiryListCreateAPIView(generics.ListCreateAPIView):
    """
    API endpoint for listing and creating enquiries.
    
    GET: List enquiries (filtered by user - sent or received)
    POST: Create a new enquiry (requires authentication)
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return EnquiryCreateSerializer
        return EnquirySerializer
    
    def get_queryset(self):
        enquiry_type = self.request.query_params.get('type', 'received')
        
        if enquiry_type == 'sent':
            return Enquiry.objects.filter(from_user=self.request.user)
        else:
            return Enquiry.objects.filter(to_user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(from_user=self.request.user)


class EnquiryDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    """
    API endpoint for retrieving, updating, or deleting an enquiry.
    
    GET: Retrieve enquiry details
    PUT/PATCH: Update enquiry status
    DELETE: Delete enquiry (only by owner)
    """
    serializer_class = EnquirySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Users can only access enquiries they sent or received
        return Enquiry.objects.filter(
            from_user=self.request.user
        ) | Enquiry.objects.filter(
            to_user=self.request.user
        )

