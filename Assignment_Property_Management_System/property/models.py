from django.db import models


# Property model represents the properties
# managed by the property management system.
# Each property has a name and an address.
class Property(models.Model):
    name = models.CharField(max_length=100)
    address = models.TextField()



# Unit model represents the individual units within a property.
# Each unit has a unit number, monthly rent, 
# and a status indicating whether it is available or occupied.
class Unit(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = 'available', 'Available'
        OCCUPIED = 'occupied', 'Occupied'
    property = models.ForeignKey(Property,on_delete=models.CASCADE)
    unit_number = models.CharField(max_length=10)
    monthly_rent = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=Status.choices, 
                              default=Status.AVAILABLE)
