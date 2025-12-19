from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from listings.models import Property
from .models import Enquiry
from .forms import EnquiryForm


@login_required
def create_enquiry_view(request, property_id):
    """Create enquiry for a property"""
    property_obj = get_object_or_404(Property, pk=property_id)
    
    # Prevent users from enquiring about their own property
    if property_obj.owner == request.user:
        messages.error(request, 'You cannot enquire about your own property.')
        return redirect('listings:property_detail', pk=property_id)
    
    if request.method == 'POST':
        form = EnquiryForm(request.POST, property_obj=property_obj)
        if form.is_valid():
            enquiry = form.save(commit=False)
            enquiry.property = property_obj
            enquiry.from_user = request.user
            enquiry.to_user = property_obj.owner
            enquiry.save()
            messages.success(request, 'Enquiry sent successfully!')
            return redirect('listings:property_detail', pk=property_id)
    else:
        form = EnquiryForm(property_obj=property_obj)
    
    context = {
        'form': form,
        'property': property_obj,
    }
    return render(request, 'enquiries/create_enquiry.html', context)


@login_required
def enquiry_list_view(request):
    """List enquiries - sent or received"""
    enquiry_type = request.GET.get('type', 'received')  # 'sent' or 'received'
    
    if enquiry_type == 'sent':
        enquiries = Enquiry.objects.filter(from_user=request.user)
        title = 'Sent Enquiries'
    else:
        enquiries = Enquiry.objects.filter(to_user=request.user)
        title = 'Received Enquiries'
    
    enquiries = enquiries.order_by('-created_at')
    
    context = {
        'enquiries': enquiries,
        'enquiry_type': enquiry_type,
        'title': title,
    }
    return render(request, 'enquiries/enquiry_list.html', context)
