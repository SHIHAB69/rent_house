from django import forms
from .models import Property, PropertyImage


class PropertyCreateForm(forms.ModelForm):
    """Form for creating properties"""
    class Meta:
        model = Property
        fields = [
            'title', 'description', 'property_type', 'category', 'status',
            'sub_area', 'sector_no', 'road_no', 'house_no', 'short_address',
            'bedrooms', 'bathrooms', 'balconies', 'floor_no', 'size_sqft',
            'monthly_rent', 'advance_payment',
            'gender_preference', 'available_from',
            'contact_phone', 'contact_email'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
            'available_from': forms.DateInput(attrs={'type': 'date'}),
            'short_address': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make some fields required
        self.fields['contact_phone'].required = True
        self.fields['available_from'].required = True


class PropertyUpdateForm(forms.ModelForm):
    """Form for updating properties"""
    class Meta:
        model = Property
        fields = [
            'title', 'description', 'property_type', 'category', 'status',
            'sub_area', 'sector_no', 'road_no', 'house_no', 'short_address',
            'bedrooms', 'bathrooms', 'balconies', 'floor_no', 'size_sqft',
            'monthly_rent', 'advance_payment',
            'gender_preference', 'available_from',
            'contact_phone', 'contact_email'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
            'available_from': forms.DateInput(attrs={'type': 'date'}),
            'short_address': forms.Textarea(attrs={'rows': 2}),
        }


class PropertyImageForm(forms.ModelForm):
    """Form for uploading property images"""
    class Meta:
        model = PropertyImage
        fields = ['image', 'caption', 'is_primary', 'order']


# Formset for multiple images
PropertyImageFormSet = forms.inlineformset_factory(
    Property,
    PropertyImage,
    form=PropertyImageForm,
    extra=3,  # Show 3 extra empty forms
    can_delete=True,
    min_num=0,
    validate_min=False
)

