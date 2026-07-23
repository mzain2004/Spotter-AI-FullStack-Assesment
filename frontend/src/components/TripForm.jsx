import React, { useState } from 'react';
import { MapPin, Navigation, Clock, ShieldAlert, Sparkles, Truck, Play } from 'lucide-react';

export default function TripForm({ onSubmit, isLoading, error }) {
  const [currentLocation, setCurrentLocation] = useState('Chicago, IL');
  const [pickupLocation, setPickupLocation] = useState('Indianapolis, IN');
  const [dropoffLocation, setDropoffLocation] = useState('Columbus, OH');
  const [currentCycleUsedHrs, setCurrentCycleUsedHrs] = useState(12.5);

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit({
      current_location: currentLocation,
      pickup_location: pickupLocation,
      dropoff_location: dropoffLocation,
      current_cycle_used_hrs: parseFloat(currentCycleUsedHrs) || 0.0,
    });
  };

  const setPreset = (curr, pick, drop, cycle) => {
    setCurrentLocation(curr);
    setPickupLocation(pick);
    setDropoffLocation(drop);
    setCurrentCycleUsedHrs(cycle);
  };

  return (
    <div className="glass-card form-container">
      <div className="card-header">
        <div className="header-title">
          <Truck className="header-icon" />
          <h2>Trip Parameters</h2>
        </div>
        <span className="badge-70hr">70hr / 8-Day FMCSA Rule</span>
      </div>

      {error && (
        <div className="error-banner">
          <ShieldAlert className="error-icon" />
          <div className="error-content">
            <strong>Calculation Error</strong>
            <p>{error}</p>
          </div>
        </div>
      )}

      <form onSubmit={handleSubmit} className="trip-form">
        <div className="form-grid">
          {/* Current Location */}
          <div className="input-group">
            <label htmlFor="current_location">
              <MapPin className="input-icon current-icon" />
              Current Location
            </label>
            <input
              id="current_location"
              type="text"
              required
              placeholder="e.g. Chicago, IL"
              value={currentLocation}
              onChange={(e) => setCurrentLocation(e.target.value)}
              disabled={isLoading}
            />
          </div>

          {/* Pickup Location */}
          <div className="input-group">
            <label htmlFor="pickup_location">
              <Navigation className="input-icon pickup-icon" />
              Pickup Location (1 hr On-Duty)
            </label>
            <input
              id="pickup_location"
              type="text"
              required
              placeholder="e.g. Indianapolis, IN"
              value={pickupLocation}
              onChange={(e) => setPickupLocation(e.target.value)}
              disabled={isLoading}
            />
          </div>

          {/* Dropoff Location */}
          <div className="input-group">
            <label htmlFor="dropoff_location">
              <MapPin className="input-icon dropoff-icon" />
              Dropoff Location (1 hr On-Duty)
            </label>
            <input
              id="dropoff_location"
              type="text"
              required
              placeholder="e.g. Columbus, OH"
              value={dropoffLocation}
              onChange={(e) => setDropoffLocation(e.target.value)}
              disabled={isLoading}
            />
          </div>

          {/* Current Cycle Used (Hrs) */}
          <div className="input-group">
            <label htmlFor="current_cycle_used_hrs">
              <Clock className="input-icon clock-icon" />
              Current Cycle Used (Hrs)
            </label>
            <input
              id="current_cycle_used_hrs"
              type="number"
              step="0.5"
              min="0"
              max="70"
              required
              value={currentCycleUsedHrs}
              onChange={(e) => setCurrentCycleUsedHrs(e.target.value)}
              disabled={isLoading}
            />
            <span className="input-hint">Accumulated in 70hr/8-day window</span>
          </div>
        </div>

        {/* Preset quick buttons */}
        <div className="presets-section">
          <span className="presets-label">
            <Sparkles className="sparkles-icon" /> Quick Demo Scenarios:
          </span>
          <div className="presets-buttons">
            <button
              type="button"
              className="preset-btn"
              onClick={() => setPreset('Chicago, IL', 'Indianapolis, IN', 'Columbus, OH', 12.5)}
              disabled={isLoading}
            >
              Short Multi-State (350 mi)
            </button>
            <button
              type="button"
              className="preset-btn"
              onClick={() => setPreset('Dallas, TX', 'Houston, TX', 'New Orleans, LA', 62.0)}
              disabled={isLoading}
            >
              High Cycle (Triggers 34hr Restart)
            </button>
            <button
              type="button"
              className="preset-btn"
              onClick={() => setPreset('Miami, FL', 'Richmond, VA', 'Washington, DC', 5.0)}
              disabled={isLoading}
            >
              Cross Country (&gt;1,000 mi Fuel Stop)
            </button>
          </div>
        </div>

        <button type="submit" className="submit-btn" disabled={isLoading}>
          {isLoading ? (
            <>
              <span className="spinner"></span>
              Geocoding & Calculating FMCSA Route...
            </>
          ) : (
            <>
              <Play className="play-icon" />
              Generate Route & Daily ELD Logs
            </>
          )}
        </button>
      </form>
    </div>
  );
}
