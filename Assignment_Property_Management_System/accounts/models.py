from django.db import models


# Staff login identity for the property management system.
class User(models.Model):
    username = models.CharField(max_length=150, unique=True, default="")
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128, default="")

    def __str__(self):
        return f"{self.username} ({self.email})"
