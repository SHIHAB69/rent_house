from django.db import models


class Division(models.Model):
    """
    Top-level location: e.g., "Dhaka", "Chittagong", "Rajshahi"
    """
    name = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']


class District(models.Model):
    """
    Second-level: Districts within a Division
    e.g., "Dhaka District", "Gazipur District"
    """
    name = models.CharField(max_length=100)
    division = models.ForeignKey(Division, on_delete=models.CASCADE, related_name='districts')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name}, {self.division.name}"
    
    class Meta:
        unique_together = ['name', 'division']
        ordering = ['name']


class Area(models.Model):
    """
    Third-level: Areas/Thanas within a District
    e.g., "Dhanmondi", "Gulshan", "Uttara"
    """
    name = models.CharField(max_length=100)
    district = models.ForeignKey(District, on_delete=models.CASCADE, related_name='areas')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name}, {self.district.name}"
    
    class Meta:
        unique_together = ['name', 'district']
        ordering = ['name']


class SubArea(models.Model):
    """
    Fourth-level: Sub-areas within an Area
    e.g., "Dhanmondi 27", "Gulshan-2"
    """
    name = models.CharField(max_length=100)
    area = models.ForeignKey(Area, on_delete=models.CASCADE, related_name='sub_areas')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name}, {self.area.name}"
    
    class Meta:
        unique_together = ['name', 'area']
        ordering = ['name']
