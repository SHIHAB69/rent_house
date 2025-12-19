from django import forms
from .models import Enquiry


class EnquiryForm(forms.ModelForm):
    """Form for creating enquiries"""
    class Meta:
        model = Enquiry
        fields = ['subject', 'message']
        widgets = {
            'subject': forms.TextInput(attrs={'placeholder': 'Enter subject'}),
            'message': forms.Textarea(attrs={
                'rows': 6,
                'placeholder': 'Write your message here...'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        property_obj = kwargs.pop('property_obj', None)
        super().__init__(*args, **kwargs)
        if property_obj:
            # Auto-generate subject if not provided
            if not self.initial.get('subject'):
                self.initial['subject'] = f"Enquiry about {property_obj.title}"

