from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from eld.api.serializers import PlanTripRequestSerializer
from eld.services.errors import ServiceDown, TripError
from eld.services.trip import plan_trip


class PlanTripView(APIView):
    """POST /api/plan-trip/ returns the route, its stops and a log sheet for each day."""

    def post(self, request):
        serializer = PlanTripRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Some fields are missing or wrong.", "details": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        trip = serializer.validated_data
        try:
            plan = plan_trip(
                trip["current_location"],
                trip["pickup_location"],
                trip["dropoff_location"],
                trip["current_cycle_used_hrs"],
            )
        except ServiceDown as error:
            return Response({"error": str(error)}, status=status.HTTP_502_BAD_GATEWAY)
        except TripError as error:
            return Response({"error": str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(plan)
