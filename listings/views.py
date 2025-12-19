from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from accounts.models import UserProfile
from .models import Property, PropertyImage
from .forms import PropertyCreateForm, PropertyUpdateForm, PropertyImageFormSet


def property_list_view(request):
    """List all properties with pagination and filtering"""
    properties = Property.objects.filter(status='AVAILABLE').order_by('-is_featured', '-created_at')
    
    # Search by Property ID
    property_id = request.GET.get('property_id', '')
    if property_id:
        properties = properties.filter(property_id__icontains=property_id)
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        properties = properties.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(short_address__icontains=search_query)
        )
    
    # Filter by property type
    property_type = request.GET.get('property_type', '')
    if property_type:
        properties = properties.filter(property_type=property_type)
    
    # Category filter (matches the filter buttons)
    category = request.GET.get('category', '')
    if category:
        # Map category names to property types
        category_map = {
            'family': 'FAMILY',
            'bachelor': 'BACHELOR',
            'office': 'OFFICE',
            'sublet': 'SUBLET',
            'hostel': 'HOSTEL',
            'shop': 'SHOP',
        }
        if category in category_map:
            properties = properties.filter(property_type=category_map[category])
    
    # Location filters
    division_id = request.GET.get('division', '')
    district_id = request.GET.get('district', '')
    area_id = request.GET.get('area', '')
    
    if area_id:
        properties = properties.filter(sub_area__area_id=area_id)
    elif district_id:
        properties = properties.filter(sub_area__area__district_id=district_id)
    elif division_id:
        properties = properties.filter(sub_area__area__district__division_id=division_id)
    
    # Filter by max rent
    max_rent = request.GET.get('max_rent', '')
    if max_rent:
        try:
            properties = properties.filter(monthly_rent__lte=float(max_rent))
        except ValueError:
            pass
    
    # Pagination
    paginator = Paginator(properties, 12)  # Show 12 properties per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get featured properties
    featured_properties = Property.objects.filter(status='AVAILABLE', is_featured=True).order_by('-created_at')[:6]
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'property_type': property_type,
        'category': category,
        'max_rent': max_rent,
        'property_id': property_id,
        'property_types': Property.PROPERTY_TYPE_CHOICES,
        'featured_properties': featured_properties,
    }
    return render(request, 'listings/property_list.html', context)


def property_detail_view(request, pk):
    """View single property details"""
    property_obj = get_object_or_404(Property, pk=pk)
    
    # Increment views count
    property_obj.views_count += 1
    property_obj.save(update_fields=['views_count'])
    
    # Get images
    images = property_obj.images.all()
    
    # Get primary image
    primary_image = images.filter(is_primary=True).first()
    if not primary_image:
        primary_image = images.first()
    
    # Check if property is saved by user
    is_saved = False
    if request.user.is_authenticated:
        is_saved = property_obj.saved_by_users.filter(user=request.user).exists()
    
    context = {
        'property': property_obj,
        'images': images,
        'primary_image': primary_image,
        'is_saved': is_saved,
    }
    return render(request, 'listings/property_detail.html', context)


@login_required
def property_create_view(request):
    """Create new property"""
    if request.method == 'POST':
        form = PropertyCreateForm(request.POST)
        image_formset = PropertyImageFormSet(request.POST, request.FILES)
        
        if form.is_valid() and image_formset.is_valid():
            property_obj = form.save(commit=False)
            property_obj.owner = request.user
            
            # Set contact info from profile if not provided
            if not property_obj.contact_phone:
                try:
                    property_obj.contact_phone = request.user.profile.phone_number
                except UserProfile.DoesNotExist:
                    pass
            
            if not property_obj.contact_email:
                property_obj.contact_email = request.user.email
            
            property_obj.save()
            
            # Save images
            image_formset.instance = property_obj
            image_formset.save()
            
            messages.success(request, 'Property listed successfully!')
            return redirect('listings:property_detail', pk=property_obj.pk)
    else:
        form = PropertyCreateForm()
        image_formset = PropertyImageFormSet()
    
    context = {
        'form': form,
        'image_formset': image_formset,
    }
    return render(request, 'listings/property_create.html', context)


@login_required
def property_update_view(request, pk):
    """Update existing property (owner only)"""
    property_obj = get_object_or_404(Property, pk=pk)
    
    # Check if user is the owner
    if property_obj.owner != request.user:
        messages.error(request, 'You do not have permission to edit this property.')
        return redirect('listings:property_detail', pk=pk)
    
    if request.method == 'POST':
        form = PropertyUpdateForm(request.POST, instance=property_obj)
        image_formset = PropertyImageFormSet(request.POST, request.FILES, instance=property_obj)
        
        if form.is_valid() and image_formset.is_valid():
            property_obj = form.save()
            image_formset.save()
            messages.success(request, 'Property updated successfully!')
            return redirect('listings:property_detail', pk=property_obj.pk)
    else:
        form = PropertyUpdateForm(instance=property_obj)
        image_formset = PropertyImageFormSet(instance=property_obj)
    
    context = {
        'form': form,
        'image_formset': image_formset,
        'property': property_obj,
    }
    return render(request, 'listings/property_update.html', context)


@login_required
def property_delete_view(request, pk):
    """Delete property (owner only)"""
    property_obj = get_object_or_404(Property, pk=pk)
    
    # Check if user is the owner
    if property_obj.owner != request.user:
        messages.error(request, 'You do not have permission to delete this property.')
        return redirect('listings:property_detail', pk=pk)
    
    if request.method == 'POST':
        property_obj.delete()
        messages.success(request, 'Property deleted successfully!')
        return redirect('listings:property_list')
    
    return render(request, 'listings/property_delete.html', {'property': property_obj})


def property_search_view(request):
    """Advanced search view"""
    properties = Property.objects.filter(status='AVAILABLE')
    
    # Get filter parameters
    search_query = request.GET.get('q', '')
    property_type = request.GET.get('type', '')
    min_rent = request.GET.get('min_rent', '')
    max_rent = request.GET.get('max_rent', '')
    sub_area_id = request.GET.get('sub_area', '')
    
    # Apply filters
    if search_query:
        properties = properties.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(short_address__icontains=search_query)
        )
    
    if property_type:
        properties = properties.filter(property_type=property_type)
    
    if min_rent:
        try:
            properties = properties.filter(monthly_rent__gte=float(min_rent))
        except ValueError:
            pass
    
    if max_rent:
        try:
            properties = properties.filter(monthly_rent__lte=float(max_rent))
        except ValueError:
            pass
    
    if sub_area_id:
        properties = properties.filter(sub_area_id=sub_area_id)
    
    properties = properties.order_by('-created_at')
    
    # Pagination
    paginator = Paginator(properties, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'property_types': Property.PROPERTY_TYPE_CHOICES,
    }
    return render(request, 'listings/property_search.html', context)


@login_required
def toggle_save_property(request, pk):
    """Save or unsave a property"""
    from accounts.models import SavedProperty
    property_obj = get_object_or_404(Property, pk=pk)
    
    saved_property, created = SavedProperty.objects.get_or_create(
        user=request.user,
        property=property_obj
    )
    
    if not created:
        # Already saved, unsave it
        saved_property.delete()
        messages.info(request, 'Property removed from saved list.')
        is_saved = False
    else:
        messages.success(request, 'Property saved to your list.')
        is_saved = True
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        # AJAX request
        from django.http import JsonResponse
        return JsonResponse({'is_saved': is_saved})
    
    return redirect('listings:property_detail', pk=pk)




# ========== Class-Based Views ==========

class PropertyListView(ListView):
    """Class-based view for listing properties"""
    model = Property
    template_name = 'listings/property_list_cbv.html'
    context_object_name = 'properties'
    paginate_by = 12
    ordering = ['-created_at']
    
    def get_queryset(self):
        queryset = Property.objects.filter(status='AVAILABLE')
        
        # Search functionality
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) |
                Q(description__icontains=search_query) |
                Q(short_address__icontains=search_query)
            )
        
        # Filter by property type
        property_type = self.request.GET.get('property_type', '')
        if property_type:
            queryset = queryset.filter(property_type=property_type)
        
        # Filter by max rent
        max_rent = self.request.GET.get('max_rent', '')
        if max_rent:
            try:
                queryset = queryset.filter(monthly_rent__lte=float(max_rent))
            except ValueError:
                pass
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['property_types'] = Property.PROPERTY_TYPE_CHOICES
        context['search_query'] = self.request.GET.get('search', '')
        context['property_type'] = self.request.GET.get('property_type', '')
        context['max_rent'] = self.request.GET.get('max_rent', '')
        return context


class PropertyDetailView(DetailView):
    """Class-based view for property detail"""
    model = Property
    template_name = 'listings/property_detail_cbv.html'
    context_object_name = 'property'
    
    def get_object(self):
        obj = super().get_object()
        # Increment views count
        obj.views_count += 1
        obj.save(update_fields=['views_count'])
        return obj
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        property_obj = self.get_object()
        images = property_obj.images.all()
        context['images'] = images
        context['primary_image'] = images.filter(is_primary=True).first() or images.first()
        return context


class PropertyCreateView(LoginRequiredMixin, CreateView):
    """Class-based view for creating properties"""
    model = Property
    form_class = PropertyCreateForm
    template_name = 'listings/property_create_cbv.html'
    
    def form_valid(self, form):
        property_obj = form.save(commit=False)
        property_obj.owner = self.request.user
        
        # Set contact info from profile if not provided
        try:
            if not property_obj.contact_phone:
                property_obj.contact_phone = self.request.user.profile.phone_number
        except UserProfile.DoesNotExist:
            pass
        
        if not property_obj.contact_email:
            property_obj.contact_email = self.request.user.email
        
        property_obj.save()
        messages.success(self.request, 'Property listed successfully!')
        return redirect('listings:property_detail_cbv', pk=property_obj.pk)


class PropertyOwnerMixin(UserPassesTestMixin):
    """Mixin to check if user is the property owner"""
    def test_func(self):
        property_obj = self.get_object()
        return property_obj.owner == self.request.user


class PropertyUpdateView(LoginRequiredMixin, PropertyOwnerMixin, UpdateView):
    """Class-based view for updating properties"""
    model = Property
    form_class = PropertyUpdateForm
    template_name = 'listings/property_update_cbv.html'
    
    def form_valid(self, form):
        messages.success(self.request, 'Property updated successfully!')
        return super().form_valid(form)


class PropertyDeleteView(LoginRequiredMixin, PropertyOwnerMixin, DeleteView):
    """Class-based view for deleting properties"""
    model = Property
    template_name = 'listings/property_delete_cbv.html'
    success_url = '/listings/'  # Will be overridden by URL
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Property deleted successfully!')
        return super().delete(request, *args, **kwargs)
