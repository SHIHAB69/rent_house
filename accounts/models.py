from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    """
    Extends Django's built-in User model with additional profile information.
    This uses a OneToOne relationship - each User has exactly one UserProfile.
    """
    
    # Choices for user type
    USER_TYPE_CHOICES = [
        ('LANDLORD', 'Property Owner (Landlord)'),
        ('TENANT', 'Looking for Rent (Tenant)'),
        ('BOTH', 'Both (Can rent out and looking for rent)'),
    ]
    
    # One-to-One: One User = One Profile
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    
    # User type determines what they can do
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, default='TENANT')
    
    # Contact information
    phone_number = models.CharField(max_length=20)
    alternative_phone = models.CharField(max_length=20, blank=True, null=True)
    
    # Profile picture (stored in media/uploads/profiles/)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    
    # Additional info
    date_of_birth = models.DateField(blank=True, null=True)
    bio = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Verification (optional - for future use)
    is_verified = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.user.username} - {self.get_user_type_display()}"
    
    class Meta:
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"


class SavedProperty(models.Model):
    """
    Model to save favorite properties for users
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='saved_properties')
    property = models.ForeignKey('listings.Property', on_delete=models.CASCADE, related_name='saved_by_users')
    saved_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'property']
        verbose_name = "Saved Property"
        verbose_name_plural = "Saved Properties"
        ordering = ['-saved_at']
    
    def __str__(self):
        return f"{self.user.username} saved {self.property.property_id}"
