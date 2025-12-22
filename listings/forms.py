from django import forms
from .models import Property, PropertyImage
from locations.models import Division, District, Area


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
    division = forms.ModelChoiceField(queryset=Division.objects.all(), required=False)
    district = forms.ModelChoiceField(queryset=District.objects.all(), required=False)
    area = forms.ModelChoiceField(queryset=Area.objects.all(), required=False)
    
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
            'available_from': forms.DateInput(attrs={'type': 'date', 'min': ''}),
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
        
        # Make sub_area optional in form (will be handled via area selection in view)
        self.fields['sub_area'].required = False
        self.fields['sub_area'].widget = forms.HiddenInput()
        
        # Pre-populate location fields if instance exists
        if self.instance and self.instance.pk:
            if hasattr(self.instance, 'sub_area') and self.instance.sub_area:
                sub_area = self.instance.sub_area
                if hasattr(sub_area, 'area') and sub_area.area:
                    area = sub_area.area
                    self.fields['area'].initial = area
                    if hasattr(area, 'district') and area.district:
                        district = area.district
                        self.fields['district'].initial = district
                        if hasattr(district, 'division') and district.division:
                            division = district.division
                            self.fields['division'].initial = division
                            # Update district queryset based on selected division
                            self.fields['district'].queryset = District.objects.filter(division=division)
                            # Update area queryset based on selected district
                            self.fields['area'].queryset = Area.objects.filter(district=district)
                            # Update sub_area queryset based on selected area
                            self.fields['sub_area'].queryset = self.instance.sub_area.area.sub_areas.all()
        
        # Add modern CSS classes to all fields
        for field_name, field in self.fields.items():
            if field.widget.attrs.get('class'):
                field.widget.attrs['class'] += ' modern-input'
            else:
                field.widget.attrs['class'] = 'modern-input'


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
        # Make image field optional (not required) - images can be added later
        self.fields['image'].required = False
        # Allow empty forms in formsets (for forms with no data)
        self.empty_permitted = True
        # Set default values for hidden fields if this is a new form
        if not self.instance.pk:
            if 'order' not in self.initial:
                self.fields['order'].initial = 0
            if 'is_primary' not in self.initial:
                self.fields['is_primary'].initial = False
    
    def clean(self):
        """Override clean to allow empty forms (for formset)"""
        cleaned_data = super().clean()
        # If this is a new form (no instance) and no image is provided, it's OK
        # Empty forms are allowed in formsets - they will be skipped
        return cleaned_data
    
    def has_changed(self):
        """Override to allow empty forms to be skipped in formset"""
        # For existing instances, always use parent's method
        if self.instance.pk:
            return super().has_changed()
        
        # For new forms (no instance), check if there's a file upload or other data
        if self.is_bound:
            # Check if image field has a file - Django binds files to forms in formsets
            # The files dict should contain the file if uploaded
            if hasattr(self, 'files') and self.files:
                if 'image' in self.files and self.files['image']:
                    # File exists - form has changed
                    return True
            
            # Also check if caption or other fields have values
            # This ensures forms with captions but no images are still processed
            if hasattr(self, 'data') and self.data:
                for field_name, field in self.fields.items():
                    if field_name not in ['order', 'is_primary', 'image']:
                        # Get the field's HTML name to check in POST data
                        field_html_name = self.add_prefix(field_name) if hasattr(self, 'add_prefix') else field_name
                        if field_html_name in self.data and self.data[field_html_name]:
                            return True
        
        # No changes detected
        return False
    
    def save(self, commit=True):
        """Override save to ensure files are properly handled"""
        instance = super().save(commit=False)
        if commit:
            instance.save()
        return instance


# Formset for multiple images
PropertyImageFormSet = forms.inlineformset_factory(
    Property,
    PropertyImage,
    form=PropertyImageForm,
    extra=3,  # Show 3 extra empty forms
    can_delete=True,
    min_num=0,
    validate_min=False,
    max_num=3,  # Maximum 3 images total
    can_order=False
)

