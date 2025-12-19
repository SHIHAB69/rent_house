from rest_framework import generics
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Division, District, Area, SubArea
from .serializers import (
    DivisionSerializer, DistrictSerializer, AreaSerializer, SubAreaSerializer
)


class DivisionListAPIView(generics.ListAPIView):
    """API endpoint for listing divisions"""
    queryset = Division.objects.all().order_by('name')
    serializer_class = DivisionSerializer


class DistrictListAPIView(generics.ListAPIView):
    """API endpoint for listing districts"""
    queryset = District.objects.all()
    serializer_class = DistrictSerializer
    
    def get_queryset(self):
        queryset = District.objects.all().order_by('name')
        division_id = self.request.query_params.get('division', None)
        if division_id is not None:
            queryset = queryset.filter(division_id=division_id).order_by('name')
        return queryset


class AreaListAPIView(generics.ListAPIView):
    """API endpoint for listing areas"""
    queryset = Area.objects.all()
    serializer_class = AreaSerializer
    
    def get_queryset(self):
        queryset = Area.objects.all().order_by('name')
        district_id = self.request.query_params.get('district', None)
        if district_id is not None:
            queryset = queryset.filter(district_id=district_id).order_by('name')
        return queryset


class SubAreaListAPIView(generics.ListAPIView):
    """API endpoint for listing sub-areas"""
    queryset = SubArea.objects.all()
    serializer_class = SubAreaSerializer
    
    def get_queryset(self):
        queryset = SubArea.objects.all().order_by('name')
        area_id = self.request.query_params.get('area', None)
        if area_id is not None:
            queryset = queryset.filter(area_id=area_id).order_by('name')
        return queryset

