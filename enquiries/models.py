from django.db import models
from django.contrib.auth.models import User
from listings.models import Property


class Enquiry(models.Model):
    """
    Messages/Inquiries from tenants to landlords about properties
    """
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('REPLIED', 'Replied'),
        ('CLOSED', 'Closed'),
    ]
    
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='enquiries')
    from_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_enquiries')
    to_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_enquiries')
    
    subject = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    
    created_at = models.DateTimeField(auto_now_add=True)
    replied_at = models.DateTimeField(blank=True, null=True)
    
    def __str__(self):
        return f"Enquiry from {self.from_user.username} about {self.property.property_id}"
    
    class Meta:
        verbose_name_plural = "Enquiries"
        ordering = ['-created_at']
