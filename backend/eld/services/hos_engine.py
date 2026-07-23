import math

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


def calculate_hos_plan(
    current_cycle_used_hrs: float,
    leg1_miles: float,
    leg2_miles: float,
    current_location: str = "Current Location",
    pickup_location: str = "Pickup Location",
    dropoff_location: str = "Dropoff Location"
) -> dict:
    """
    Simulates a complete commercial truck driver trip according to FMCSA HOS regulations.
    Returns calculated events, stops metadata, and daily log sheets (24hr FMCSA grid compatible).
    """
    clock = 0.0
    cycle_hours_used = float(current_cycle_used_hrs)
    drive_hours_since_break = 0.0
    duty_hours_in_window = 0.0
    drive_hours_in_window = 0.0
    miles_since_fuel = 0.0

    raw_events = []
    stops = [
        {"type": "current", "location": current_location, "mile_marker": 0.0}
    ]

    def add_event(status: str, duration: float, label: str, loc: str = ""):
        nonlocal clock
        if duration <= 0.0:
            return
        raw_events.append({
            "status": status,
            "start": clock,
            "end": clock + duration,
            "duration": duration,
            "label": label,
            "location": loc
        })
        clock += duration

    # 1. Drive Leg 1 (Current -> Pickup)
    remaining_leg1 = float(leg1_miles)
    leg1_completed_miles = 0.0

    while remaining_leg1 > 0.001:
        # Check 70-hr cycle restart
        if cycle_hours_used >= MAX_CYCLE_HOURS:
            add_event(OFF_DUTY, RESTART_DURATION, "34-hour Cycle Restart", current_location)
            cycle_hours_used = 0.0
            duty_hours_in_window = 0.0
            drive_hours_in_window = 0.0
            drive_hours_since_break = 0.0
            continue

        # Check 11-hr drive or 14-hr duty limit -> 10-hr reset
        if drive_hours_in_window >= MAX_DRIVE_IN_WINDOW or duty_hours_in_window >= MAX_DUTY_IN_WINDOW:
            add_event(OFF_DUTY, OFF_DUTY_RESET_DURATION, "10-hour Mandatory Rest Reset", current_location)
            duty_hours_in_window = 0.0
            drive_hours_in_window = 0.0
            drive_hours_since_break = 0.0
            continue

        # Check 8-hr driving limit -> 30-min break
        if drive_hours_since_break >= MAX_DRIVE_BEFORE_BREAK:
            add_event(ON_DUTY_NOT_DRIVING, BREAK_DURATION, "30-minute Required Rest Break", current_location)
            duty_hours_in_window += BREAK_DURATION
            cycle_hours_used += BREAK_DURATION
            drive_hours_since_break = 0.0
            continue

        # Check 1,000-mile fuel stop limit
        if miles_since_fuel >= FUEL_STOP_INTERVAL_MILES:
            add_event(ON_DUTY_NOT_DRIVING, FUEL_STOP_DURATION, "Fuel Stop (1,000 mi threshold)", current_location)
            duty_hours_in_window += FUEL_STOP_DURATION
            cycle_hours_used += FUEL_STOP_DURATION
            miles_since_fuel = 0.0
            stops.append({
                "type": "fuel",
                "location": "Fuel Stop",
                "mile_marker": leg1_completed_miles
            })
            continue

        # Calculate max drive chunk before any constraint is reached
        avail_drive = MAX_DRIVE_IN_WINDOW - drive_hours_in_window
        avail_duty = MAX_DUTY_IN_WINDOW - duty_hours_in_window
        avail_break = MAX_DRIVE_BEFORE_BREAK - drive_hours_since_break
        avail_cycle = MAX_CYCLE_HOURS - cycle_hours_used
        avail_fuel = (FUEL_STOP_INTERVAL_MILES - miles_since_fuel) / SPEED_MPH
        needed_leg = remaining_leg1 / SPEED_MPH

        drive_hrs = min(avail_drive, avail_duty, avail_break, avail_cycle, avail_fuel, needed_leg)

        if drive_hrs < 0.0001:
            # Force small progression or break cycle if stuck on micro floating point
            if avail_drive <= 0 or avail_duty <= 0:
                add_event(OFF_DUTY, OFF_DUTY_RESET_DURATION, "10-hour Mandatory Rest Reset", current_location)
                duty_hours_in_window = 0.0
                drive_hours_in_window = 0.0
                drive_hours_since_break = 0.0
            elif avail_break <= 0:
                add_event(ON_DUTY_NOT_DRIVING, BREAK_DURATION, "30-minute Required Rest Break", current_location)
                duty_hours_in_window += BREAK_DURATION
                cycle_hours_used += BREAK_DURATION
                drive_hours_since_break = 0.0
            elif avail_cycle <= 0:
                add_event(OFF_DUTY, RESTART_DURATION, "34-hour Cycle Restart", current_location)
                cycle_hours_used = 0.0
                duty_hours_in_window = 0.0
                drive_hours_in_window = 0.0
                drive_hours_since_break = 0.0
            continue

        miles_driven = drive_hrs * SPEED_MPH
        add_event(DRIVING, drive_hrs, "En Route to Pickup", current_location)
        duty_hours_in_window += drive_hrs
        drive_hours_in_window += drive_hrs
        drive_hours_since_break += drive_hrs
        cycle_hours_used += drive_hrs
        miles_since_fuel += miles_driven
        leg1_completed_miles += miles_driven
        remaining_leg1 -= miles_driven

    # 2. Arrive at Pickup (1 hr On-Duty Not Driving)
    if cycle_hours_used + PICKUP_ON_DUTY_HOURS > MAX_CYCLE_HOURS:
        add_event(OFF_DUTY, RESTART_DURATION, "34-hour Cycle Restart", pickup_location)
        cycle_hours_used = 0.0
        duty_hours_in_window = 0.0
        drive_hours_in_window = 0.0
        drive_hours_since_break = 0.0
    elif duty_hours_in_window + PICKUP_ON_DUTY_HOURS > MAX_DUTY_IN_WINDOW:
        add_event(OFF_DUTY, OFF_DUTY_RESET_DURATION, "10-hour Mandatory Rest Reset", pickup_location)
        duty_hours_in_window = 0.0
        drive_hours_in_window = 0.0
        drive_hours_since_break = 0.0

    add_event(ON_DUTY_NOT_DRIVING, PICKUP_ON_DUTY_HOURS, f"Pickup ({pickup_location})", pickup_location)
    duty_hours_in_window += PICKUP_ON_DUTY_HOURS
    cycle_hours_used += PICKUP_ON_DUTY_HOURS
    drive_hours_since_break = 0.0  # 1 hour on-duty break fulfills 30-min break
    stops.append({
        "type": "pickup",
        "location": pickup_location,
        "mile_marker": float(leg1_miles)
    })

    # 3. Drive Leg 2 (Pickup -> Dropoff)
    remaining_leg2 = float(leg2_miles)
    leg2_completed_miles = 0.0

    while remaining_leg2 > 0.001:
        if cycle_hours_used >= MAX_CYCLE_HOURS:
            add_event(OFF_DUTY, RESTART_DURATION, "34-hour Cycle Restart", pickup_location)
            cycle_hours_used = 0.0
            duty_hours_in_window = 0.0
            drive_hours_in_window = 0.0
            drive_hours_since_break = 0.0
            continue

        if drive_hours_in_window >= MAX_DRIVE_IN_WINDOW or duty_hours_in_window >= MAX_DUTY_IN_WINDOW:
            add_event(OFF_DUTY, OFF_DUTY_RESET_DURATION, "10-hour Mandatory Rest Reset", pickup_location)
            duty_hours_in_window = 0.0
            drive_hours_in_window = 0.0
            drive_hours_since_break = 0.0
            continue

        if drive_hours_since_break >= MAX_DRIVE_BEFORE_BREAK:
            add_event(ON_DUTY_NOT_DRIVING, BREAK_DURATION, "30-minute Required Rest Break", pickup_location)
            duty_hours_in_window += BREAK_DURATION
            cycle_hours_used += BREAK_DURATION
            drive_hours_since_break = 0.0
            continue

        if miles_since_fuel >= FUEL_STOP_INTERVAL_MILES:
            add_event(ON_DUTY_NOT_DRIVING, FUEL_STOP_DURATION, "Fuel Stop (1,000 mi threshold)", pickup_location)
            duty_hours_in_window += FUEL_STOP_DURATION
            cycle_hours_used += FUEL_STOP_DURATION
            miles_since_fuel = 0.0
            stops.append({
                "type": "fuel",
                "location": "Fuel Stop",
                "mile_marker": float(leg1_miles) + leg2_completed_miles
            })
            continue

        avail_drive = MAX_DRIVE_IN_WINDOW - drive_hours_in_window
        avail_duty = MAX_DUTY_IN_WINDOW - duty_hours_in_window
        avail_break = MAX_DRIVE_BEFORE_BREAK - drive_hours_since_break
        avail_cycle = MAX_CYCLE_HOURS - cycle_hours_used
        avail_fuel = (FUEL_STOP_INTERVAL_MILES - miles_since_fuel) / SPEED_MPH
        needed_leg = remaining_leg2 / SPEED_MPH

        drive_hrs = min(avail_drive, avail_duty, avail_break, avail_cycle, avail_fuel, needed_leg)

        if drive_hrs < 0.0001:
            if avail_drive <= 0 or avail_duty <= 0:
                add_event(OFF_DUTY, OFF_DUTY_RESET_DURATION, "10-hour Mandatory Rest Reset", pickup_location)
                duty_hours_in_window = 0.0
                drive_hours_in_window = 0.0
                drive_hours_since_break = 0.0
            elif avail_break <= 0:
                add_event(ON_DUTY_NOT_DRIVING, BREAK_DURATION, "30-minute Required Rest Break", pickup_location)
                duty_hours_in_window += BREAK_DURATION
                cycle_hours_used += BREAK_DURATION
                drive_hours_since_break = 0.0
            elif avail_cycle <= 0:
                add_event(OFF_DUTY, RESTART_DURATION, "34-hour Cycle Restart", pickup_location)
                cycle_hours_used = 0.0
                duty_hours_in_window = 0.0
                drive_hours_in_window = 0.0
                drive_hours_since_break = 0.0
            continue

        miles_driven = drive_hrs * SPEED_MPH
        add_event(DRIVING, drive_hrs, "En Route to Dropoff", dropoff_location)
        duty_hours_in_window += drive_hrs
        drive_hours_in_window += drive_hrs
        drive_hours_since_break += drive_hrs
        cycle_hours_used += drive_hrs
        miles_since_fuel += miles_driven
        leg2_completed_miles += miles_driven
        remaining_leg2 -= miles_driven

    # 4. Arrive at Dropoff (1 hr On-Duty Not Driving)
    if cycle_hours_used + DROPOFF_ON_DUTY_HOURS > MAX_CYCLE_HOURS:
        add_event(OFF_DUTY, RESTART_DURATION, "34-hour Cycle Restart", dropoff_location)
        cycle_hours_used = 0.0
        duty_hours_in_window = 0.0
        drive_hours_in_window = 0.0
        drive_hours_since_break = 0.0
    elif duty_hours_in_window + DROPOFF_ON_DUTY_HOURS > MAX_DUTY_IN_WINDOW:
        add_event(OFF_DUTY, OFF_DUTY_RESET_DURATION, "10-hour Mandatory Rest Reset", dropoff_location)
        duty_hours_in_window = 0.0
        drive_hours_in_window = 0.0
        drive_hours_since_break = 0.0

    add_event(ON_DUTY_NOT_DRIVING, DROPOFF_ON_DUTY_HOURS, f"Dropoff ({dropoff_location})", dropoff_location)
    duty_hours_in_window += DROPOFF_ON_DUTY_HOURS
    cycle_hours_used += DROPOFF_ON_DUTY_HOURS
    drive_hours_since_break = 0.0
    stops.append({
        "type": "dropoff",
        "location": dropoff_location,
        "mile_marker": float(leg1_miles + leg2_miles)
    })

    # 5. Fill remaining time of final day with OFF_DUTY
    trip_end_clock = clock
    total_days = math.ceil(trip_end_clock / 24.0)
    if total_days == 0:
        total_days = 1
    final_day_end_clock = float(total_days * 24.0)

    if trip_end_clock < final_day_end_clock:
        add_event(OFF_DUTY, final_day_end_clock - trip_end_clock, "End of Trip / Off Duty", dropoff_location)

    # 6. Merge adjacent events with exact same status & label to optimize output
    merged_events = []
    for ev in raw_events:
        if merged_events and merged_events[-1]["status"] == ev["status"] and merged_events[-1]["label"] == ev["label"]:
            merged_events[-1]["end"] = ev["end"]
            merged_events[-1]["duration"] += ev["duration"]
        else:
            merged_events.append(dict(ev))

    # 7. Split events into daily log sheets (24hr grids)
    daily_logs = []
    for d in range(total_days):
        day_start = float(d * 24.0)
        day_end = float((d + 1) * 24.0)
        segments = []

        for ev in merged_events:
            ov_start = max(ev["start"], day_start)
            ov_end = min(ev["end"], day_end)

            if ov_start < ov_end:
                seg_start = ov_start - day_start
                seg_end = ov_end - day_start
                dur = seg_end - seg_start
                segments.append({
                    "status": ev["status"],
                    "start": round(seg_start, 2),
                    "end": round(seg_end, 2),
                    "duration": round(dur, 2),
                    "label": ev["label"],
                    "location": ev.get("location", "")
                })

        # Calculate status totals for this day
        off_duty_tot = sum(s["duration"] for s in segments if s["status"] == OFF_DUTY)
        sleeper_tot = sum(s["duration"] for s in segments if s["status"] == SLEEPER_BERTH)
        driving_tot = sum(s["duration"] for s in segments if s["status"] == DRIVING)
        on_duty_tot = sum(s["duration"] for s in segments if s["status"] == ON_DUTY_NOT_DRIVING)

        daily_logs.append({
            "day_index": d,
            "date_label": f"Day {d + 1}",
            "totals": {
                "off_duty": round(off_duty_tot, 2),
                "sleeper_berth": round(sleeper_tot, 2),
                "driving": round(driving_tot, 2),
                "on_duty": round(on_duty_tot, 2),
                "total": round(off_duty_tot + sleeper_tot + driving_tot + on_duty_tot, 2)
            },
            "segments": segments
        })

    return {
        "trip_duration_hrs": round(trip_end_clock, 2),
        "total_days": total_days,
        "stops": stops,
        "events": merged_events,
        "daily_logs": daily_logs
    }
