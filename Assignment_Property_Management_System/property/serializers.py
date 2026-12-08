from rest_framework import serializers
from .models import Property, Unit

class PropertySerializer(serializers.ModelSerializer):
    class Meta:
        model = Property
        fields = '__all__'

class UnitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit
        fields = '__all__'
        # property comes from the url so dont take it from body
        read_only_fields = ('property',)
