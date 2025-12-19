from django.urls import path
from . import views
from .api_views import PropertyListAPIView, PropertyDetailAPIView

app_name = 'listings'

urlpatterns = [
    # Function-based views
    path('', views.property_list_view, name='property_list'),
    path('search/', views.property_search_view, name='property_search'),
    path('create/', views.property_create_view, name='property_create'),
    path('<int:pk>/', views.property_detail_view, name='property_detail'),
    path('<int:pk>/edit/', views.property_update_view, name='property_update'),
    path('<int:pk>/delete/', views.property_delete_view, name='property_delete'),
    path('<int:pk>/toggle-save/', views.toggle_save_property, name='toggle_save'),
    
    # Class-based views
    path('cbv/', views.PropertyListView.as_view(), name='property_list_cbv'),
    path('cbv/<int:pk>/', views.PropertyDetailView.as_view(), name='property_detail_cbv'),
    path('cbv/create/', views.PropertyCreateView.as_view(), name='property_create_cbv'),
    path('cbv/<int:pk>/edit/', views.PropertyUpdateView.as_view(), name='property_update_cbv'),
    path('cbv/<int:pk>/delete/', views.PropertyDeleteView.as_view(), name='property_delete_cbv'),
    
    # API endpoints
    path('api/', PropertyListAPIView.as_view(), name='property_list_api'),
    path('api/<int:pk>/', PropertyDetailAPIView.as_view(), name='property_detail_api'),
]

