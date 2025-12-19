from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from locations.models import SubArea


class Facility(models.Model):
    """
    Facilities/Amenities that properties can have.
    Many-to-Many relationship: A property can have many facilities,
    and a facility can belong to many properties.
    """
    name = models.CharField(max_length=100, unique=True)
    icon = models.CharField(max_length=50, blank=True, help_text="Icon class name for UI")
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "Facilities"
        ordering = ['name']


class Property(models.Model):
    """
    Main model for all property listings (house, room, office, shop, etc.)
    This is the heart of your application.
    """
    
    # Property Type Choices
    PROPERTY_TYPE_CHOICES = [
        ('FULL_FLAT', 'Full Flat/Apartment'),
        ('SINGLE_ROOM', 'Single Room (in a flat)'),
        ('SINGLE_SEAT', 'Single Seat (in a room)'),
        ('SUBLET', 'Sublet'),
        ('OFFICE', 'Office Space'),
        ('HOSTEL', 'Hostel'),
        ('SHOP', 'Shop/Commercial'),
        ('BACHELOR', 'Bachelor Accommodation'),
        ('FAMILY', 'Family Accommodation'),
    ]
    
    # Category Choices
    CATEGORY_CHOICES = [
        ('RESIDENTIAL', 'Residential'),
        ('COMMERCIAL', 'Commercial'),
        ('MIXED', 'Mixed Use'),
    ]
    
    # Gender Preference Choices
    GENDER_PREFERENCE_CHOICES = [
        ('MALE', 'Male Only'),
        ('FEMALE', 'Female Only'),
        ('COUPLE', 'Couple'),
        ('FAMILY', 'Family Only'),
        ('ANY', 'No Preference'),
    ]
    
    # Status Choices
    STATUS_CHOICES = [
        ('AVAILABLE', 'Available'),
        ('PENDING', 'Pending'),
        ('RENTED', 'Rented'),
        ('INACTIVE', 'Inactive'),
    ]
    
    # ========== IDENTIFICATION ==========
    property_id = models.CharField(max_length=50, unique=True, editable=False)
    # Auto-generated unique ID like "PROP-2024-001234"
    
    # ========== BASIC INFORMATION ==========
    title = models.CharField(max_length=200)
    description = models.TextField()
    
    property_type = models.CharField(max_length=20, choices=PROPERTY_TYPE_CHOICES)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='RESIDENTIAL')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='AVAILABLE')
    
    # ========== LOCATION (Hierarchical) ==========
    sub_area = models.ForeignKey(SubArea, on_delete=models.PROTECT, related_name='properties')
    # Detailed address components
    sector_no = models.CharField(max_length=50, blank=True)
    road_no = models.CharField(max_length=50, blank=True)
    house_no = models.CharField(max_length=50, blank=True)
    short_address = models.CharField(max_length=200, help_text="Landmark or short address")
    
    # ========== PROPERTY DETAILS ==========
    # Room information
    bedrooms = models.PositiveIntegerField(default=0)
    bathrooms = models.PositiveIntegerField(default=0)
    balconies = models.PositiveIntegerField(default=0)
    floor_no = models.CharField(max_length=20, blank=True, help_text="e.g., '3rd Floor' or 'Ground Floor'")
    
    # Size (in square feet)
    size_sqft = models.PositiveIntegerField(help_text="Size in square feet")
    
    # ========== RENT & FINANCIAL ==========
    monthly_rent = models.DecimalField(max_digits=10, decimal_places=2)
    advance_payment = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    # Optional: Service charge, utility bills, etc.
    
    # ========== TENANT PREFERENCES ==========
    gender_preference = models.CharField(
        max_length=10, 
        choices=GENDER_PREFERENCE_CHOICES, 
        default='ANY'
    )
    available_from = models.DateField(help_text="Date from which property is available")
    
    # ========== OWNER INFORMATION ==========
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='properties')
    # Contact info (can be different from user profile)
    contact_phone = models.CharField(max_length=20)
    contact_email = models.EmailField(blank=True)
    
    # ========== FACILITIES ==========
    facilities = models.ManyToManyField(Facility, through='PropertyFacility', related_name='properties')
    
    # ========== TIMESTAMPS ==========
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    information_updated_at = models.DateTimeField(auto_now=True)
    
    # ========== ADDITIONAL FIELDS ==========
    is_featured = models.BooleanField(default=False)
    views_count = models.PositiveIntegerField(default=0)
    
    def __str__(self):
        return f"{self.property_id} - {self.title} ({self.property_type})"
    
    def save(self, *args, **kwargs):
        """
        Auto-generate property_id when creating a new property.
        Format: PROP-YYYY-NNNNNN (6-digit sequential number)
        """
        if not self.property_id:
            year = timezone.now().year
            last_property = Property.objects.filter(
                property_id__startswith=f'PROP-{year}-'
            ).order_by('-property_id').first()
            
            if last_property:
                try:
                    last_num = int(last_property.property_id.split('-')[-1])
                    new_num = last_num + 1
                except (ValueError, IndexError):
                    new_num = 1
            else:
                new_num = 1
            
            self.property_id = f'PROP-{year}-{new_num:06d}'
        
        super().save(*args, **kwargs)
    
    class Meta:
        verbose_name_plural = "Properties"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['property_type', 'status']),
            models.Index(fields=['monthly_rent']),
            models.Index(fields=['sub_area', 'status']),
        ]


class PropertyFacility(models.Model):
    """
    Junction table for Property-Facility many-to-many relationship.
    Allows adding additional info like "available" or "not available"
    """
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='property_facilities')
    facility = models.ForeignKey(Facility, on_delete=models.CASCADE)
    is_available = models.BooleanField(default=True)
    notes = models.CharField(max_length=200, blank=True)
    
    class Meta:
        unique_together = ['property', 'facility']
        verbose_name_plural = "Property Facilities"


class PropertyImage(models.Model):
    """
    Multiple images per property (One Property → Many Images)
    """
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='properties/')
    caption = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False, help_text="Main/cover image")
    order = models.PositiveIntegerField(default=0, help_text="Display order")
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Image for {self.property.property_id}"
    
    class Meta:
        ordering = ['order', 'created_at']
