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
            'available_from': forms.DateInput(attrs={'type': 'date', 'min': ''}),  # Min will be set via JS
            'short_address': forms.Textarea(attrs={'rows': 2}),
            'bedrooms': forms.NumberInput(attrs={'min': '0', 'max': '50', 'step': '1'}),
            'bathrooms': forms.NumberInput(attrs={'min': '0', 'max': '50', 'step': '1'}),
            'balconies': forms.NumberInput(attrs={'min': '0', 'max': '20', 'step': '1'}),
            'size_sqft': forms.NumberInput(attrs={'min': '1', 'step': '1'}),
            'monthly_rent': forms.NumberInput(attrs={'min': '1', 'step': '0.01'}),
            'advance_payment': forms.NumberInput(attrs={'min': '0', 'step': '0.01'}),
            'contact_phone': forms.TextInput(attrs={'pattern': '01[3-9]\\d{8}', 'placeholder': '01712345678'}),
            'contact_email': forms.EmailInput(attrs={'placeholder': 'example@email.com'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make some fields required
        self.fields['contact_phone'].required = True
        self.fields['available_from'].required = True
        
        # Set default status if not provided
        if not self.instance.pk and 'status' not in self.initial:
            self.fields['status'].initial = 'AVAILABLE'
        
        # Make sub_area optional in form (will be handled via area selection in view)
        self.fields['sub_area'].required = False
        self.fields['sub_area'].widget = forms.HiddenInput()
        
        # Add modern CSS classes to all fields
        for field_name, field in self.fields.items():
            if field.widget.attrs.get('class'):
                field.widget.attrs['class'] += ' modern-input'
            else:
                field.widget.attrs['class'] = 'modern-input'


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
        widgets = {
            'order': forms.HiddenInput(),
            'is_primary': forms.HiddenInput(),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set default values for hidden fields if this is a new form
        if not self.instance.pk:
            if 'order' not in self.initial:
                self.fields['order'].initial = 0
            if 'is_primary' not in self.initial:
                self.fields['is_primary'].initial = False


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

