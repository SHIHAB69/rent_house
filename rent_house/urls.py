"""
URL configuration for rent_house project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

def home_view(request):
    from listings.models import Property
    from django.shortcuts import render
    # Show latest added properties automatically (all available properties, ordered by most recent)
    latest_properties = Property.objects.filter(status='AVAILABLE').order_by('-created_at')[:6]
    return render(request, 'home/index.html', {'featured_properties': latest_properties})

urlpatterns = [
    path("", home_view, name="home"),
    path("admin/", admin.site.urls),
    
    # App URLs (Template views)
    path("accounts/", include("accounts.urls")),
    path("listings/", include("listings.urls")),
    path("enquiries/", include("enquiries.urls")),
    
    # API URLs
    path("api/locations/", include("locations.urls")),
    # Note: API endpoints for listings, enquiries, accounts are in their respective app URLs
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
