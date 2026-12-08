from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models
from Assignment_Property_Management_System.accounts.models import User
# Create your models here.

# Members represent the tenants or individuals who are part of the property management system.
# Each member has a full name, a unique email address, and is associated with a user account.
class Members(models.Model):
    full_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    user = models.OneToOneField(User,on_delete=models.PROTECT)


# Contract model represents the rental or lease agreements between members and properties.
# Each contract is associated with a member and
# contains details such as the start and end dates of
class Contract(models.Model):
    memeber = models.ForeignKey(Members,on_delete=models.PROTECT,related_name='contracts')
    start_date = models.DateField()
    end_date = models.DateField()
    unit = models.ForeignKey('property.Unit',on_delete=models.PROTECT,related_name='contracts')

    def clean(self):
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({"end_date": "End date must be on or after start date."})

    @property
    def duration_months(self) -> int:
        """Number of billed months between start_date and end_date."""
        if not self.start_date or not self.end_date:
            return 0

        months = (
            (self.end_date.year - self.start_date.year) * 12
            + (self.end_date.month - self.start_date.month)
        )
        # Count a partial final month (e.g. Jan 1 → Dec 31 = 12 months)
        if self.end_date.day > self.start_date.day:
            months += 1

        return max(months, 0)

    @property
    def total_contract_value(self) -> Decimal:
        """Automatically calculated: unit monthly rent × contract duration."""
        if not self.unit_id:
            return Decimal("0.00")
        return self.unit.monthly_rent * self.duration_months
