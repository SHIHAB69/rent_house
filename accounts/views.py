from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegistrationForm, UserProfileUpdateForm
from .models import UserProfile
from listings.models import Property


def register_view(request):
    """User registration view"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Create UserProfile
            UserProfile.objects.create(
                user=user,
                user_type='TENANT',  # Default to tenant
                phone_number='',  # Will be updated in profile
            )
            messages.success(request, 'Registration successful! Please log in.')
            return redirect('accounts:login')
    else:
        form = UserRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def profile_view(request):
    """View and update user profile"""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        # Create profile if it doesn't exist
        profile = UserProfile.objects.create(
            user=request.user,
            user_type='TENANT',
            phone_number='',
        )
    
    if request.method == 'POST':
        form = UserProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:profile')
    else:
        form = UserProfileUpdateForm(instance=profile)
    
    return render(request, 'accounts/profile.html', {'form': form, 'profile': profile})


@login_required
def saved_properties_view(request):
    """View saved properties"""
    from .models import SavedProperty
    saved_list = SavedProperty.objects.filter(user=request.user).select_related('property')
    properties = [item.property for item in saved_list]
    
    context = {
        'properties': properties,
    }
    return render(request, 'accounts/saved_properties.html', context)
