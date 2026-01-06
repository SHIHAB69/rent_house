from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Max
from django.db import transaction
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from accounts.models import UserProfile
from .models import Property, PropertyImage
from .forms import PropertyCreateForm, PropertyUpdateForm, PropertyImageFormSet
import re


def property_list_view(request):
    """List all properties with pagination and filtering"""
    properties = Property.objects.filter(status='AVAILABLE').order_by('-is_featured', '-created_at')
    
    # Text-based keyword search using regex (searches in title, description, address, and property_id)
    search_query = request.GET.get('search', '').strip()
    if search_query:
        # Split search query into individual keywords (split by whitespace)
        keywords = [keyword.strip() for keyword in search_query.split() if keyword.strip()]
        
        if keywords:
            # Escape special regex characters in each keyword and join with '|' (OR operator)
            # This creates a pattern like: (keyword1|keyword2|keyword3)
            escaped_keywords = [re.escape(keyword) for keyword in keywords]
            regex_pattern = '|'.join(escaped_keywords)
            
            # Use regex to match any of the keywords in any of the fields
            # __iregex performs case-insensitive regex matching
            properties = properties.filter(
                Q(title__iregex=regex_pattern) |
                Q(description__iregex=regex_pattern) |
                Q(short_address__iregex=regex_pattern) |
                Q(property_id__iregex=regex_pattern)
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
            'full_flat': 'FULL_FLAT',
            'single_room': 'SINGLE_ROOM',
            'single_seat': 'SINGLE_SEAT',
            'sublet': 'SUBLET',
            'office': 'OFFICE',
            'hostel': 'HOSTEL',
            'shop': 'SHOP',
            'bachelor': 'BACHELOR',
            'family': 'FAMILY',
        }
        if category in category_map:
            properties = properties.filter(property_type=category_map[category])
    
    # Location filters
    division_id = request.GET.get('division', '')
    district_id = request.GET.get('district', '')
    area_id = request.GET.get('area', '')
    sub_area_id = request.GET.get('sub_area', '')
    
    if sub_area_id:
        properties = properties.filter(sub_area_id=sub_area_id)
    elif area_id:
        properties = properties.filter(sub_area__area_id=area_id)
    elif district_id:
        properties = properties.filter(sub_area__area__district_id=district_id)
    elif division_id:
        properties = properties.filter(sub_area__area__district__division_id=division_id)
    
    # Filter by max rent
    max_rent = request.GET.get('max_rent', '') or request.GET.get('max_price', '')
    if max_rent:
        try:
            properties = properties.filter(monthly_rent__lte=float(max_rent))
        except ValueError:
            pass
    
    # Filter by min rent
    min_rent = request.GET.get('min_price', '')
    if min_rent:
        try:
            properties = properties.filter(monthly_rent__gte=float(min_rent))
        except ValueError:
            pass
    
    # Price sorting
    price_sort = request.GET.get('price_sort', '')
    if price_sort == 'low_high':
        properties = properties.order_by('monthly_rent')
    elif price_sort == 'high_low':
        properties = properties.order_by('-monthly_rent')
    else:
        # Default ordering (featured first, then by date)
        properties = properties.order_by('-is_featured', '-created_at')
    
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
        'min_price': min_rent,
        'price_sort': price_sort,
        'property_types': Property.PROPERTY_TYPE_CHOICES,
        'featured_properties': featured_properties,
        'division_id': division_id,
        'district_id': district_id,
        'area_id': area_id,
        'sub_area_id': request.GET.get('sub_area', ''),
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
    from locations.models import Area, SubArea
    
    if request.method == 'POST':
        # Handle location fields before creating form
        area_id = request.POST.get('area')
        sub_area_id = request.POST.get('sub_area')
        
        # Create mutable copy of POST data
        post_data = request.POST.copy()
        
        # If area is selected but no sub_area, get first sub_area from that area
        if area_id and not sub_area_id:
            try:
                area = Area.objects.get(pk=area_id)
                first_sub_area = area.sub_areas.first()
                if first_sub_area:
                    post_data['sub_area'] = str(first_sub_area.id)
                else:
                    # If no sub_area exists, create a default one
                    default_sub_area = SubArea.objects.create(
                        name=area.name,
                        area=area
                    )
                    post_data['sub_area'] = str(default_sub_area.id)
            except Area.DoesNotExist:
                messages.error(request, f'Invalid area selected: {area_id}')
            except Exception as e:
                messages.error(request, f'Error processing location: {str(e)}')
        
        # Create form with modified POST data
        form = PropertyCreateForm(post_data)
        image_formset = PropertyImageFormSet(request.POST, request.FILES)
        
        # Check if any images were uploaded
        has_images = False
        if request.FILES:
            # Check if any file fields have data
            for key in request.FILES:
                if 'image' in key:
                    has_images = True
                    break
        
        # Images are optional - only validate formset if images were provided
        images_valid = True
        if has_images:
            images_valid = image_formset.is_valid()
        # If no images, skip formset validation (images are optional)
        
        if form.is_valid() and images_valid:
            property_obj = form.save(commit=False)
            property_obj.owner = request.user
            
            # Double-check sub_area is set
            if not property_obj.sub_area_id and area_id:
                try:
                    area = Area.objects.get(pk=area_id)
                    first_sub_area = area.sub_areas.first()
                    if first_sub_area:
                        property_obj.sub_area = first_sub_area
                    else:
                        default_sub_area = SubArea.objects.create(
                            name=area.name,
                            area=area
                        )
                        property_obj.sub_area = default_sub_area
                except Exception as e:
                    messages.error(request, f'Error setting location: {str(e)}')
                    context = {
                        'form': form,
                        'image_formset': image_formset,
                    }
                    return render(request, 'listings/property_create.html', context)
            
            # Validate that sub_area is set
            if not property_obj.sub_area_id:
                messages.error(request, 'Please select a valid location (Division, District, and Area are required).')
                context = {
                    'form': form,
                    'image_formset': image_formset,
                }
                return render(request, 'listings/property_create.html', context)
            
            # Set contact info from profile if not provided
            if not property_obj.contact_phone:
                try:
                    property_obj.contact_phone = request.user.profile.phone_number
                except UserProfile.DoesNotExist:
                    pass
            
            if not property_obj.contact_email:
                property_obj.contact_email = request.user.email
            
            # Save property
            try:
                with transaction.atomic():
                    # Ensure status is set (default to AVAILABLE if not provided)
                    if not property_obj.status:
                        property_obj.status = 'AVAILABLE'
                    property_obj.save()
                    
                    # Save images only if images were provided and formset is valid
                    if has_images and images_valid:
                        image_formset.instance = property_obj
                        # Set order for each image before saving
                        for idx, form in enumerate(image_formset):
                            if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                                if 'order' not in form.cleaned_data or not form.cleaned_data['order']:
                                    form.cleaned_data['order'] = idx
                        image_formset.save()
                
                messages.success(request, 'Property listed successfully!')
                return redirect('listings:property_detail', pk=property_obj.pk)
            except Exception as e:
                messages.error(request, f'Error saving property: {str(e)}')
                context = {
                    'form': form,
                    'image_formset': image_formset,
                }
                return render(request, 'listings/property_create.html', context)
        else:
            # Display form errors
            if not form.is_valid():
                for field, errors in form.errors.items():
                    for error in errors:
                        messages.error(request, f'{field}: {error}')
            if not images_valid:
                for form_item in image_formset:
                    if form_item.errors:
                        for field, errors in form_item.errors.items():
                            for error in errors:
                                messages.error(request, f'Image {field}: {error}')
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
    from locations.models import Area, SubArea
    
    property_obj = get_object_or_404(Property, pk=pk)
    
    # Check if user is the owner
    if property_obj.owner != request.user:
        messages.error(request, 'You do not have permission to edit this property.')
        return redirect('listings:property_detail', pk=pk)
    
    if request.method == 'POST':
        # Handle location fields before creating form
        area_id = request.POST.get('area')
        sub_area_id = request.POST.get('sub_area')
        
        # Create mutable copy of POST data
        post_data = request.POST.copy()
        
        # If area is selected but no sub_area, get first sub_area from that area
        if area_id and not sub_area_id:
            try:
                area = Area.objects.get(pk=area_id)
                first_sub_area = area.sub_areas.first()
                if first_sub_area:
                    post_data['sub_area'] = str(first_sub_area.id)
                else:
                    # If no sub_area exists, create a default one
                    default_sub_area = SubArea.objects.create(
                        name=area.name,
                        area=area
                    )
                    post_data['sub_area'] = str(default_sub_area.id)
            except Area.DoesNotExist:
                messages.error(request, f'Invalid area selected: {area_id}')
            except Exception as e:
                messages.error(request, f'Error processing location: {str(e)}')
        
        form = PropertyUpdateForm(post_data, instance=property_obj)
        # Limit formset to max 3 forms (existing + new)
        # Convert to list to avoid "Cannot filter a query once a slice has been taken" error
        all_existing_images = property_obj.images.all().order_by('order', 'created_at')
        existing_images_list = list(all_existing_images[:3])
        # Create queryset from the list
        if existing_images_list:
            image_ids = [img.id for img in existing_images_list]
            existing_images = PropertyImage.objects.filter(id__in=image_ids).order_by('order', 'created_at')
        else:
            existing_images = PropertyImage.objects.none()
        
        image_formset = PropertyImageFormSet(request.POST, request.FILES, instance=property_obj, queryset=existing_images)
        
        # Check if any images were uploaded
        has_images = False
        if request.FILES:
            for key in request.FILES:
                if 'image' in key:
                    has_images = True
                    break
        
        # Always validate image formset if it's bound (has data), even if no new images uploaded
        # This is necessary to process deletions of existing images and new uploads
        # Images are optional, so we only validate if the formset is bound
        images_valid = True
        if image_formset.is_bound:
            import logging
            logger = logging.getLogger(__name__)
            
            # For each form in the formset, check if it has a file and make it required if so
            for form_item in image_formset:
                if form_item.fields.get('image'):
                    # Check if this form has a file upload
                    has_file = False
                    if hasattr(form_item, 'files') and form_item.files:
                        if 'image' in form_item.files and form_item.files['image']:
                            has_file = True
                    
                    # Also check request.FILES as fallback
                    if not has_file and form_item.prefix:
                        for key in request.FILES.keys():
                            if form_item.prefix in key and 'image' in key:
                                has_file = True
                                break
                    
                    # If form has a file, make it required; otherwise optional
                    if has_file and not form_item.instance.pk:
                        form_item.fields['image'].required = True
                        logger.info(f'Form {form_item.prefix} has file - making image required')
                    else:
                        form_item.fields['image'].required = False
            
            images_valid = image_formset.is_valid()
            
            # Debug: Log validation errors if any
            if not images_valid:
                logger.error(f'Image formset validation errors: {image_formset.errors}')
                logger.error(f'Image formset non-form errors: {image_formset.non_form_errors()}')
                # Log all file keys for debugging
                logger.error(f'Files in request.FILES: {list(request.FILES.keys())}')
                # Also log which forms have files
                for idx, form_item in enumerate(image_formset):
                    logger.error(f'Form {idx} prefix: {form_item.prefix}, has instance: {bool(form_item.instance.pk)}')
                    if form_item.prefix:
                        for key in request.FILES.keys():
                            if form_item.prefix in key:
                                logger.error(f'Form {idx} ({form_item.prefix}) has file key: {key}')
        
        if form.is_valid() and images_valid:
            property_obj = form.save(commit=False)
            
            # Double-check sub_area is set
            if not property_obj.sub_area_id and area_id:
                try:
                    area = Area.objects.get(pk=area_id)
                    first_sub_area = area.sub_areas.first()
                    if first_sub_area:
                        property_obj.sub_area = first_sub_area
                    else:
                        default_sub_area = SubArea.objects.create(
                            name=area.name,
                            area=area
                        )
                        property_obj.sub_area = default_sub_area
                except Exception as e:
                    messages.error(request, f'Error setting location: {str(e)}')
            
            property_obj.save()
            
            # Always save image formset if it's bound (to process deletions and new uploads)
            if image_formset.is_bound and images_valid:
                # Ensure the formset instance is set to the property
                image_formset.instance = property_obj
                
                # Save the formset - ensure all forms with files are saved
                try:
                    import logging
                    logger = logging.getLogger(__name__)
                    
                    # Before saving, check which forms have files for debugging
                    forms_with_files = []
                    for idx, form_item in enumerate(image_formset):
                        if not form_item.instance.pk:  # New form
                            has_file = False
                            if hasattr(form_item, 'files') and form_item.files:
                                if 'image' in form_item.files and form_item.files['image']:
                                    has_file = True
                            if not has_file and form_item.prefix:
                                for key in request.FILES.keys():
                                    if form_item.prefix in key and 'image' in key:
                                        has_file = True
                                        break
                            if has_file:
                                forms_with_files.append((idx, form_item.prefix))
                    
                    logger.info(f'Forms with files before save: {len(forms_with_files)}')
                    
                    # Save the formset
                    saved_instances = image_formset.save()
                    logger.info(f'Formset saved {len(saved_instances)} instances')
                    
                    # Check if any forms with files weren't saved (fallback)
                    # This can happen if has_changed() returns False
                    for idx, form_item in enumerate(image_formset):
                        if not form_item.instance.pk:  # Still no instance after save
                            has_file = False
                            file_obj = None
                            
                            if hasattr(form_item, 'files') and form_item.files:
                                if 'image' in form_item.files and form_item.files['image']:
                                    has_file = True
                                    file_obj = form_item.files['image']
                            
                            if not has_file and form_item.prefix:
                                for key in request.FILES.keys():
                                    if form_item.prefix in key and 'image' in key:
                                        has_file = True
                                        file_obj = request.FILES[key]
                                        break
                            
                            if has_file and file_obj:
                                # This form has a file but wasn't saved - save it manually
                                caption = form_item.cleaned_data.get('caption', '') if form_item.cleaned_data else ''
                                max_order = PropertyImage.objects.filter(property=property_obj).aggregate(
                                    max_order=Max('order')
                                )['max_order'] or -1
                                
                                new_image = PropertyImage.objects.create(
                                    property=property_obj,
                                    image=file_obj,
                                    caption=caption,
                                    order=max_order + 1,
                                    is_primary=False
                                )
                                logger.info(f'Manually saved image {new_image.id} for form {form_item.prefix}')
                    
                    # After saving, reorder all images to ensure sequential ordering
                    all_images = PropertyImage.objects.filter(property=property_obj).order_by('order', 'created_at')
                    for idx, img in enumerate(all_images):
                        if img.order != idx:
                            img.order = idx
                            img.save(update_fields=['order'])
                    
                    # Limit to 3 images total - delete any excess images (keep first 3)
                    excess_images = PropertyImage.objects.filter(property=property_obj).order_by('order', 'created_at')[3:]
                    if excess_images.exists():
                        excess_count = excess_images.count()
                        excess_images.delete()
                        messages.info(request, f'Removed {excess_count} excess image(s). Maximum 3 images allowed.')
                    
                except Exception as e:
                    import logging
                    logger = logging.getLogger(__name__)
                    logger.error(f'Error saving image formset: {str(e)}', exc_info=True)
                    logger.error(f'Formset errors: {image_formset.errors}')
                    messages.error(request, f'Error saving images: {str(e)}')
                    # Re-render form with errors
                    context = {
                        'form': form,
                        'image_formset': image_formset,
                        'property': property_obj,
                    }
                    return render(request, 'listings/property_update.html', context)
            
            messages.success(request, 'Property updated successfully!')
            return redirect('listings:property_detail', pk=property_obj.pk)
        else:
            # Display form errors
            if not form.is_valid():
                for field, errors in form.errors.items():
                    for error in errors:
                        messages.error(request, f'{field}: {error}')
            if not images_valid:
                for form_item in image_formset:
                    if form_item.errors:
                        for field, errors in form_item.errors.items():
                            for error in errors:
                                messages.error(request, f'Image {field}: {error}')
    else:
        form = PropertyUpdateForm(instance=property_obj)
        # Limit formset to show max 3 forms (existing images + empty slots)
        # If there are more than 3 existing images, only show first 3
        # Convert to list to avoid "Cannot filter a query once a slice has been taken" error
        all_existing_images = property_obj.images.all().order_by('order', 'created_at')
        existing_images_list = list(all_existing_images[:3])
        # Create queryset from the list
        from django.db.models import Q
        if existing_images_list:
            image_ids = [img.id for img in existing_images_list]
            existing_images = PropertyImage.objects.filter(id__in=image_ids).order_by('order', 'created_at')
        else:
            existing_images = PropertyImage.objects.none()
        
        image_formset = PropertyImageFormSet(instance=property_obj, queryset=existing_images)
        
        # If there are more than 3 images, delete the excess ones
        excess_images = all_existing_images[3:]
        if excess_images.exists():
            excess_count = excess_images.count()
            excess_images.delete()
            if excess_count > 0:
                messages.info(request, f'Removed {excess_count} excess image(s). Maximum 3 images allowed.')
    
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
    search_query = request.GET.get('q', '').strip()
    property_type = request.GET.get('type', '')
    min_rent = request.GET.get('min_rent', '')
    max_rent = request.GET.get('max_rent', '')
    sub_area_id = request.GET.get('sub_area', '')
    
    # Apply filters with regex-based keyword search
    if search_query:
        # Split search query into individual keywords
        keywords = [keyword.strip() for keyword in search_query.split() if keyword.strip()]
        
        if keywords:
            # Escape special regex characters and create OR pattern
            escaped_keywords = [re.escape(keyword) for keyword in keywords]
            regex_pattern = '|'.join(escaped_keywords)
            
            # Use regex to match any of the keywords
            properties = properties.filter(
                Q(title__iregex=regex_pattern) |
                Q(description__iregex=regex_pattern) |
                Q(short_address__iregex=regex_pattern) |
                Q(property_id__iregex=regex_pattern)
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
