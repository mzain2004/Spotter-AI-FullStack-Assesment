import React from 'react';
import { Route, Clock, ShieldCheck, Fuel, Calendar, Gauge } from 'lucide-react';

export default function SummaryCards({ route, summary, dailyLogs }) {
  if (!route || !summary) return null;

  // Calculate driving and on-duty totals across all days
  let totalDrivingHrs = 0;
  let totalOnDutyHrs = 0;
  if (dailyLogs) {
    dailyLogs.forEach((log) => {
      totalDrivingHrs += log.totals.driving || 0;
      totalOnDutyHrs += log.totals.on_duty || 0;
    });
  }

  const fuelStopsCount = route.stops ? route.stops.filter((s) => s.type === 'fuel').length : 0;
  const cycleUsedStart = summary.current_cycle_used_hrs || 0;
  const cycleAdded = totalDrivingHrs + totalOnDutyHrs;
  const cycleTotalEnd = cycleUsedStart + cycleAdded;
  const cycleRemaining = Math.max(0, 70.0 - cycleTotalEnd);

  return (
    <div className="summary-cards-grid">
      {/* Total Distance Card */}
      <div className="glass-card stat-card">
        <div className="stat-icon-bg blue-bg">
          <Route className="stat-icon blue-icon" />
        </div>
        <div className="stat-content">
          <span className="stat-label">Total Trip Distance</span>
          <h3 className="stat-value">{route.total_miles} <span className="stat-unit">mi</span></h3>
          <span className="stat-subtext">Leg 1: {route.leg1_miles} mi | Leg 2: {route.leg2_miles} mi</span>
        </div>
      </div>

      {/* Total Duration Card */}
      <div className="glass-card stat-card">
        <div className="stat-icon-bg purple-bg">
          <Clock className="stat-icon purple-icon" />
        </div>
        <div className="stat-content">
          <span className="stat-label">Total Elapsed Trip Time</span>
          <h3 className="stat-value">{summary.trip_duration_hrs} <span className="stat-unit">hrs</span></h3>
          <span className="stat-subtext">Spans {summary.total_days} FMCSA Calendar Day(s)</span>
        </div>
      </div>

      {/* Driving vs On-Duty Card */}
      <div className="glass-card stat-card">
        <div className="stat-icon-bg green-bg">
          <Gauge className="stat-icon green-icon" />
        </div>
        <div className="stat-content">
          <span className="stat-label">Total Driving Hours</span>
          <h3 className="stat-value">{totalDrivingHrs.toFixed(1)} <span className="stat-unit">hrs</span></h3>
          <span className="stat-subtext">On-Duty Not Driving: {totalOnDutyHrs.toFixed(1)} hrs</span>
        </div>
      </div>

      {/* Cycle Remaining Card */}
      <div className="glass-card stat-card">
        <div className="stat-icon-bg amber-bg">
          <ShieldCheck className="stat-icon amber-icon" />
        </div>
        <div className="stat-content">
          <span className="stat-label">70hr/8-Day Cycle Status</span>
          <h3 className="stat-value">{cycleRemaining.toFixed(1)} <span className="stat-unit">hrs left</span></h3>
          <span className="stat-subtext">Fuel Stops Required: {fuelStopsCount}</span>
        </div>
      </div>
    </div>
  );
}
