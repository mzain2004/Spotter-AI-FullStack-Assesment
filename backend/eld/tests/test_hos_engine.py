import random

from django.test import TestCase
from eld.services.hos_engine import (
    calculate_hos_plan,
    OFF_DUTY,
    DRIVING,
    ON_DUTY_NOT_DRIVING
)

class HOSEngineTestCase(TestCase):
    
    def test_short_trip_single_day(self):
        """Short trip (200 total miles) fits in 1 day without violations or rests."""
        res = calculate_hos_plan(
            current_cycle_used_hrs=10.0,
            leg1_miles=100.0,
            leg2_miles=100.0,
            current_location="Chicago, IL",
            pickup_location="Gary, IN",
            dropoff_location="South Bend, IN"
        )
        self.assertEqual(len(res["daily_logs"]), 1)
        log = res["daily_logs"][0]
        # Totals for 24-hr period
        self.assertEqual(log["totals"]["total"], 24.0)
        # Driving time = 200 mi / 55 mph = ~3.64 hrs
        self.assertAlmostEqual(log["totals"]["driving"], 3.64, delta=0.1)
        # On duty = 1 hr pickup + 1 hr dropoff = 2.0 hrs
        self.assertAlmostEqual(log["totals"]["on_duty"], 2.0, delta=0.1)
        # Off duty = 24 - 3.64 - 2.0 = ~18.36 hrs
        self.assertAlmostEqual(log["totals"]["off_duty"], 18.36, delta=0.1)

    def test_trip_requiring_10hr_reset(self):
        """Trip > 11 driving hours (e.g. 700 miles driving ~12.7 hrs) requires 10-hr rest reset."""
        res = calculate_hos_plan(
            current_cycle_used_hrs=0.0,
            leg1_miles=350.0,  # ~6.36 hrs drive
            leg2_miles=350.0,  # ~6.36 hrs drive -> total drive ~12.72 hrs (> 11 hrs limit)
            current_location="Chicago, IL",
            pickup_location="Indianapolis, IN",
            dropoff_location="Nashville, TN"
        )
        # Check that a 10-hour rest block exists in events
        rest_events = [ev for ev in res["events"] if ev["status"] == OFF_DUTY and ev["duration"] >= 10.0]
        self.assertTrue(len(rest_events) >= 1)
        self.assertEqual(rest_events[0]["duration"], 10.0)
        self.assertIn("10-hour", rest_events[0]["label"])

    def test_trip_triggering_30min_break(self):
        """Trip with continuous driving > 8 hours triggers a 30-minute rest break."""
        res = calculate_hos_plan(
            current_cycle_used_hrs=0.0,
            leg1_miles=500.0,  # 500 / 55 = 9.09 hrs drive (> 8 hrs before pickup)
            leg2_miles=50.0,
            current_location="Dallas, TX",
            pickup_location="Houston, TX",
            dropoff_location="Galveston, TX"
        )
        break_events = [ev for ev in res["events"] if "30-minute" in ev["label"]]
        self.assertEqual(len(break_events), 1)
        self.assertEqual(break_events[0]["duration"], 0.5)

    def test_high_current_cycle_triggers_34hr_restart(self):
        """Trip where current cycle used is high (e.g. 65 hrs) forces an early 34-hr restart."""
        res = calculate_hos_plan(
            current_cycle_used_hrs=67.0,  # Only 3 hrs available before hitting 70 hrs limit
            leg1_miles=300.0,             # ~5.45 hrs drive needed
            leg2_miles=50.0,
            current_location="Denver, CO",
            pickup_location="Cheyenne, WY",
            dropoff_location="Laramie, WY"
        )
        restart_events = [ev for ev in res["events"] if "34-hour" in ev["label"]]
        self.assertTrue(len(restart_events) >= 1)
        self.assertEqual(restart_events[0]["duration"], 34.0)

    def test_trip_crossing_fuel_threshold(self):
        """Trip over 1,000 miles (e.g. 1,200 miles) triggers a fuel stop."""
        res = calculate_hos_plan(
            current_cycle_used_hrs=0.0,
            leg1_miles=1100.0,
            leg2_miles=100.0,
            current_location="Miami, FL",
            pickup_location="Richmond, VA",
            dropoff_location="Washington, DC"
        )
        fuel_events = [ev for ev in res["events"] if "Fuel Stop" in ev["label"]]
        self.assertTrue(len(fuel_events) >= 1)
        fuel_stops_in_meta = [s for s in res["stops"] if s["type"] == "fuel"]
        self.assertTrue(len(fuel_stops_in_meta) >= 1)

    def test_daily_logs_24hr_totals(self):
        """Every daily log sheet must sum to exactly 24.0 hours."""
        res = calculate_hos_plan(
            current_cycle_used_hrs=25.0,
            leg1_miles=600.0,
            leg2_miles=400.0
        )
        for log in res["daily_logs"]:
            self.assertEqual(log["totals"]["total"], 24.0)

    def test_trips_that_used_to_run_forever(self):
        """A rounding error of less than a second must not count as time left to drive."""
        for trip in [(46.0, 906.23, 1983.48), (10.0, 2471.09, 2184.09), (45.5, 648.36, 2870.42)]:
            self.assertGreater(calculate_hos_plan(*trip)["total_days"], 1)

    def test_no_random_trip_breaks_a_rule(self):
        rng = random.Random(1)
        for _ in range(2000):
            cycle, miles = rng.uniform(0, 70), (rng.uniform(0, 2500), rng.uniform(0, 3000))
            plan = calculate_hos_plan(cycle, *miles)
            duty = driving = since_break = 0.0
            driven = 0.0
            clock = 0.0
            for event in plan["events"]:
                self.assertAlmostEqual(event["start"], clock, places=6)
                clock = event["end"]
                hours = event["duration"]
                if event["status"] == OFF_DUTY:
                    if hours >= 34:
                        cycle = 0.0
                    duty = driving = since_break = 0.0
                    continue
                duty += hours
                cycle += hours
                if event["status"] == DRIVING:
                    driving += hours
                    since_break += hours
                    driven += hours * 55
                    # The limits are on driving. Finishing a fuel stop after them is allowed
                    self.assertLess(max(duty - 14, driving - 11, since_break - 8, cycle - 70), 0.001)
                else:
                    since_break = 0.0
            self.assertAlmostEqual(driven, sum(miles), delta=0.1)
            for log in plan["daily_logs"]:
                self.assertEqual(log["totals"]["total"], 24.0)
