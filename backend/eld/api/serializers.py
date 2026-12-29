from rest_framework import serializers


class PlanTripRequestSerializer(serializers.Serializer):
    current_location = serializers.CharField(min_length=2, max_length=255)
    pickup_location = serializers.CharField(min_length=2, max_length=255)
    dropoff_location = serializers.CharField(min_length=2, max_length=255)
    current_cycle_used_hrs = serializers.FloatField(default=0.0, min_value=0.0, max_value=70.0)
