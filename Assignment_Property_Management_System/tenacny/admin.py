from django.contrib import admin

from .models import Contract, Members

admin.site.register(Members)
admin.site.register(Contract)
