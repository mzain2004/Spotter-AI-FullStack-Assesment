from rest_framework import serializers

class PlanTripRequestSerializer(serializers.Serializer):
    current_location = serializers.CharField(required=True, min_length=2, max_length=255)
    pickup_location = serializers.CharField(required=True, min_length=2, max_length=255)
    dropoff_location = serializers.CharField(required=True, min_length=2, max_length=255)
    current_cycle_used_hrs = serializers.FloatField(required=False, default=0.0, min_value=0.0, max_value=70.0)

    def validate_current_cycle_used_hrs(self, value):
        if value < 0 or value > 70.0:
            raise serializers.ValidationError("Current cycle used hours must be between 0.0 and 70.0 hours.")
        return value
