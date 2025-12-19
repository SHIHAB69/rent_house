from django.urls import path
from .api_views import (
    DivisionListAPIView, DistrictListAPIView,
    AreaListAPIView, SubAreaListAPIView
)

app_name = 'locations'

urlpatterns = [
    # API endpoints only (locations managed via admin)
    path('divisions/', DivisionListAPIView.as_view(), name='division_list_api'),
    path('districts/', DistrictListAPIView.as_view(), name='district_list_api'),
    path('areas/', AreaListAPIView.as_view(), name='area_list_api'),
    path('sub-areas/', SubAreaListAPIView.as_view(), name='subarea_list_api'),
]

