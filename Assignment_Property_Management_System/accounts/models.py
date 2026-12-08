from django.db import models

# Create your models here.
# user/staff
class User(models.Model):
    email = models.EmailField(unique=True)


class Members(models.Model):
    full_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    user = models.ForeignKey(User,on_delete=models.CASCADE)
