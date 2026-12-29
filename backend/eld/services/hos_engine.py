"""Plans a trip under the US hours-of-service rules for property-carrying drivers.

The rules are in 49 CFR 395.3: 11 hours of driving and 14 hours on duty between two
10-hour rests, a 30-minute break after 8 hours of driving, and 70 hours on duty in
8 days unless the driver takes 34 hours off.
"""

import math
from dataclasses import dataclass, field

OFF_DUTY = "OFF_DUTY"
SLEEPER_BERTH = "SLEEPER_BERTH"
DRIVING = "DRIVING"
ON_DUTY_NOT_DRIVING = "ON_DUTY_NOT_DRIVING"

SPEED_MPH = 55.0
MAX_DRIVE_BEFORE_BREAK = 8.0
BREAK_DURATION = 0.5
MAX_DRIVE_IN_WINDOW = 11.0
MAX_DUTY_IN_WINDOW = 14.0
OFF_DUTY_RESET_DURATION = 10.0
MAX_CYCLE_HOURS = 70.0
RESTART_DURATION = 34.0
FUEL_STOP_INTERVAL_MILES = 1000.0
FUEL_STOP_DURATION = 0.5
PICKUP_ON_DUTY_HOURS = 1.0
DROPOFF_ON_DUTY_HOURS = 1.0

# Less than a second. Anything smaller is a rounding error, not time left to drive
TINY = 0.0002


@dataclass
class Driver:
    """The driver's clocks, and everything they have done so far."""

    cycle_hours: float
    clock: float = 0.0
    miles: float = 0.0
    window_duty: float = 0.0
    window_driving: float = 0.0
    driving_since_break: float = 0.0
    miles_since_fuel: float = 0.0
    events: list[dict] = field(default_factory=list)
    stops: list[dict] = field(default_factory=list)

    def record(self, status: str, hours: float, label: str, location: str) -> None:
        last = self.events[-1] if self.events else None
        if last and (last["status"], last["label"]) == (status, label):
            last["end"] += hours
            last["duration"] += hours
        else:
            self.events.append(
                {
                    "status": status,
                    "start": self.clock,
                    "end": self.clock + hours,
                    "duration": hours,
                    "label": label,
                    "location": location,
                }
            )
        self.clock += hours

    def _stop(self, kind: str, location: str) -> None:
        self.stops.append(
            {"type": kind, "location": location, "mile_marker": self.miles}
        )

    def _off_duty(self, hours: float, label: str, location: str) -> None:
        self.record(OFF_DUTY, hours, label, location)
        self.window_duty = 0.0
        self.window_driving = 0.0
        self.driving_since_break = 0.0

    def work(self, hours: float, label: str, location: str) -> None:
        """On duty but not driving. Half an hour of this also counts as the break."""
        self.record(ON_DUTY_NOT_DRIVING, hours, label, location)
        self.window_duty += hours
        self.cycle_hours += hours
        self.driving_since_break = 0.0

    def rest(self, location: str) -> None:
        self._stop("rest", location)
        self._off_duty(OFF_DUTY_RESET_DURATION, "10-hour Mandatory Rest Reset", location)

    def restart(self, location: str) -> None:
        self._stop("restart", location)
        self._off_duty(RESTART_DURATION, "34-hour Cycle Restart", location)
        self.cycle_hours = 0.0

    def visit(self, kind: str, name: str, location: str, hours: float) -> None:
        """Works at a stop, after a rest if the hours don't fit any more."""
        if self.cycle_hours + hours > MAX_CYCLE_HOURS + TINY:
            self.restart(location)
        elif self.window_duty + hours > MAX_DUTY_IN_WINDOW + TINY:
            self.rest(location)
        self._stop(kind, location)
        self.work(hours, f"{name} ({location})", location)

    def drive(self, leg_miles: float, label: str, start: str) -> None:
        """Drives one leg, and stops whenever a rule or the tank asks for it."""
        driven = 0.0
        while (leg_miles - driven) / SPEED_MPH > TINY:
            location = f"{driven:.0f} mi from {start}" if driven >= 0.5 else start
            if MAX_CYCLE_HOURS - self.cycle_hours <= TINY:
                self.restart(location)
            elif (
                MAX_DRIVE_IN_WINDOW - self.window_driving <= TINY
                or MAX_DUTY_IN_WINDOW - self.window_duty <= TINY
            ):
                self.rest(location)
            elif (FUEL_STOP_INTERVAL_MILES - self.miles_since_fuel) / SPEED_MPH <= TINY:
                self._stop("fuel", location)
                self.work(FUEL_STOP_DURATION, "Fuel Stop (1,000 mi threshold)", location)
                self.miles_since_fuel = 0.0
            elif MAX_DRIVE_BEFORE_BREAK - self.driving_since_break <= TINY:
                self._stop("break", location)
                self.work(BREAK_DURATION, "30-minute Required Rest Break", location)
            else:
                # Every one of these is more than TINY, so the loop always gets closer
                hours = min(
                    MAX_CYCLE_HOURS - self.cycle_hours,
                    MAX_DRIVE_IN_WINDOW - self.window_driving,
                    MAX_DUTY_IN_WINDOW - self.window_duty,
                    MAX_DRIVE_BEFORE_BREAK - self.driving_since_break,
                    (FUEL_STOP_INTERVAL_MILES - self.miles_since_fuel) / SPEED_MPH,
                    (leg_miles - driven) / SPEED_MPH,
                )
                self.record(DRIVING, hours, label, location)
                self.window_duty += hours
                self.window_driving += hours
                self.driving_since_break += hours
                self.cycle_hours += hours
                miles = hours * SPEED_MPH
                driven += miles
                self.miles += miles
                self.miles_since_fuel += miles


def daily_log(events: list[dict], day: int) -> dict:
    """The part of the events that falls on one day, as a log sheet of 24 hours."""
    segments = []
    for event in events:
        # The ends are rounded, not the durations, so a day always adds up to 24
        start = round(min(max(event["start"] - day * 24.0, 0.0), 24.0), 2)
        end = round(min(max(event["end"] - day * 24.0, 0.0), 24.0), 2)
        if start < end:
            segments.append(
                {
                    "status": event["status"],
                    "start": start,
                    "end": end,
                    "duration": round(end - start, 2),
                    "label": event["label"],
                    "location": event["location"],
                }
            )

    def total(*statuses: str) -> float:
        return round(sum(s["duration"] for s in segments if s["status"] in statuses), 2)

    return {
        "day_index": day,
        "date_label": f"Day {day + 1}",
        "totals": {
            "off_duty": total(OFF_DUTY),
            "sleeper_berth": total(SLEEPER_BERTH),
            "driving": total(DRIVING),
            "on_duty": total(ON_DUTY_NOT_DRIVING),
            "total": total(OFF_DUTY, SLEEPER_BERTH, DRIVING, ON_DUTY_NOT_DRIVING),
        },
        "segments": segments,
    }


def calculate_hos_plan(
    current_cycle_used_hrs: float,
    leg1_miles: float,
    leg2_miles: float,
    current_location: str = "Current Location",
    pickup_location: str = "Pickup Location",
    dropoff_location: str = "Dropoff Location",
) -> dict:
    """Plans the whole trip, which starts at midnight on day 1 with a full tank."""
    driver = Driver(cycle_hours=float(current_cycle_used_hrs))
    driver.stops.append(
        {"type": "current", "location": current_location, "mile_marker": 0.0}
    )
    driver.drive(leg1_miles, "En Route to Pickup", current_location)
    driver.visit("pickup", "Pickup", pickup_location, PICKUP_ON_DUTY_HOURS)
    driver.drive(leg2_miles, "En Route to Dropoff", pickup_location)
    driver.visit("dropoff", "Dropoff", dropoff_location, DROPOFF_ON_DUTY_HOURS)

    trip_hours = driver.clock
    total_days = math.ceil(round(trip_hours / 24.0, 6))
    remaining = total_days * 24.0 - trip_hours
    if remaining > 0:
        driver.record(OFF_DUTY, remaining, "End of Trip / Off Duty", dropoff_location)

    return {
        "trip_duration_hrs": round(trip_hours, 2),
        "total_days": total_days,
        "cycle_hours_at_end": round(driver.cycle_hours, 2),
        "stops": driver.stops,
        "events": driver.events,
        "daily_logs": [daily_log(driver.events, day) for day in range(total_days)],
    }
