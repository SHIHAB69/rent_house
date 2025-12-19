from django.urls import path
from . import views
from .api_views import EnquiryListCreateAPIView, EnquiryDetailAPIView

app_name = 'enquiries'

urlpatterns = [
    # Template views
    path('create/<int:property_id>/', views.create_enquiry_view, name='create_enquiry'),
    path('list/', views.enquiry_list_view, name='enquiry_list'),
    
    # API endpoints
    path('api/', EnquiryListCreateAPIView.as_view(), name='enquiry_list_api'),
    path('api/<int:pk>/', EnquiryDetailAPIView.as_view(), name='enquiry_detail_api'),
]

