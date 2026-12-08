from rest_framework import serializers
from .models import Contract, Members

class MemberSerializer(serializers.ModelSerializer):
    class Meta:
        model = Members
        fields = '__all__'

class ContractSerializer(serializers.ModelSerializer):
    duration_months = serializers.IntegerField(read_only=True)
    total_contract_value = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    monthly_rent = serializers.DecimalField(max_digits=10, decimal_places=2, required=False, allow_null=True)

    class Meta:
        model = Contract
        fields = ('id','memeber','unit','start_date','end_date','monthly_rent','duration_months','total_contract_value')

    def validate(self, attrs):
        start_date = attrs.get('start_date') or getattr(self.instance, 'start_date', None)
        end_date = attrs.get('end_date') or getattr(self.instance, 'end_date', None)
        unit = attrs.get('unit') or getattr(self.instance, 'unit', None)

        # check dates
        if start_date and end_date and end_date < start_date:
            raise serializers.ValidationError({'end_date': 'End date must be on or after start date.'})

        # check overlapping booking on same unit
        if unit and start_date and end_date:
            overlapping = Contract.objects.filter(
                unit=unit,
                start_date__lte=end_date,
                end_date__gte=start_date,
            )
            if self.instance:
                overlapping = overlapping.exclude(pk=self.instance.pk)
            if overlapping.exists():
                raise serializers.ValidationError({'unit': 'Unit is already booked for overlapping dates.'})

        return attrs

    def create(self, validated_data):
        # if monthly rent not given, use unit rent
        if validated_data.get('monthly_rent') is None:
            validated_data['monthly_rent'] = validated_data['unit'].monthly_rent
        return super().create(validated_data)
