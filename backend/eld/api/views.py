from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from eld.api.serializers import PlanTripRequestSerializer
from eld.services.geocoding import geocode
from eld.services.routing import get_route, interpolate_stop_location
from eld.services.hos_engine import calculate_hos_plan


class PlanTripView(APIView):
    """
    POST /api/plan-trip/
    Takes current_location, pickup_location, dropoff_location, current_cycle_used_hrs.
    Returns calculated route (geometry, stops, miles) and daily FMCSA log sheets.
    """
    def post(self, request):
        serializer = PlanTripRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"error": "Invalid request payload", "details": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        curr_name = data["current_location"]
        pick_name = data["pickup_location"]
        drop_name = data["dropoff_location"]
        cycle_hrs = data["current_cycle_used_hrs"]

        # Step 1: Geocode locations
        try:
            curr_lat, curr_lon = geocode(curr_name)
        except ValueError as e:
            return Response({"error": f"Current location error: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            pick_lat, pick_lon = geocode(pick_name)
        except ValueError as e:
            return Response({"error": f"Pickup location error: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            drop_lat, drop_lon = geocode(drop_name)
        except ValueError as e:
            return Response({"error": f"Dropoff location error: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        # Step 2: Calculate Route Geometry & Mileage
        try:
            route_info = get_route([
                (curr_lat, curr_lon),
                (pick_lat, pick_lon),
                (drop_lat, drop_lon)
            ])
        except ValueError as e:
            return Response({"error": f"Routing error: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        # Step 3: Run HOS Simulation Engine
        hos_plan = calculate_hos_plan(
            current_cycle_used_hrs=cycle_hrs,
            leg1_miles=route_info["leg1_miles"],
            leg2_miles=route_info["leg2_miles"],
            current_location=curr_name,
            pickup_location=pick_name,
            dropoff_location=drop_name
        )

        # Step 4: Enrich Stops with Lat/Lon for Map Markers
        total_miles = route_info["total_miles"]
        enriched_stops = []
        for stop in hos_plan["stops"]:
            s_type = stop["type"]
            if s_type == "current":
                enriched_stops.append({
                    "type": "current",
                    "location": curr_name,
                    "lat": curr_lat,
                    "lon": curr_lon,
                    "mile_marker": 0.0
                })
            elif s_type == "pickup":
                enriched_stops.append({
                    "type": "pickup",
                    "location": pick_name,
                    "lat": pick_lat,
                    "lon": pick_lon,
                    "mile_marker": route_info["leg1_miles"]
                })
            elif s_type == "dropoff":
                enriched_stops.append({
                    "type": "dropoff",
                    "location": drop_name,
                    "lat": drop_lat,
                    "lon": drop_lon,
                    "mile_marker": total_miles
                })
            elif s_type == "fuel":
                mile = stop.get("mile_marker", 0.0)
                ratio = (mile / total_miles) if total_miles > 0 else 0.5
                flat, flon = interpolate_stop_location(route_info["geometry"], ratio)
                enriched_stops.append({
                    "type": "fuel",
                    "location": f"Fuel Stop ({mile:.0f} mi)",
                    "lat": flat,
                    "lon": flon,
                    "mile_marker": round(mile, 1)
                })

        # Step 5: Format Final Response
        response_data = {
            "route": {
                "geometry": route_info["geometry"],
                "leg1_geometry": route_info["leg1_geometry"],
                "leg2_geometry": route_info["leg2_geometry"],
                "total_miles": route_info["total_miles"],
                "leg1_miles": route_info["leg1_miles"],
                "leg2_miles": route_info["leg2_miles"],
                "stops": enriched_stops
            },
            "daily_logs": hos_plan["daily_logs"],
            "summary": {
                "trip_duration_hrs": hos_plan["trip_duration_hrs"],
                "total_days": hos_plan["total_days"],
                "current_cycle_used_hrs": cycle_hrs
            }
        }

        return Response(response_data, status=status.HTTP_200_OK)
