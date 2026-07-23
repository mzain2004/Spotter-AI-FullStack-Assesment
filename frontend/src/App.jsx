import React, { useState } from 'react';
import { planTrip } from './api';
import TripForm from './components/TripForm';
import RouteMap from './components/RouteMap';
import DailyLogSheet from './components/DailyLogSheet';
import SummaryCards from './components/SummaryCards';
import { Truck, FileCheck2, Map, ShieldCheck } from 'lucide-react';
import './App.css';

export default function App() {
  const [tripData, setTripData] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleFormSubmit = async (formData) => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await planTrip(formData);
      setTripData(data);
    } catch (err) {
      setError(err.message || 'Failed to process trip route.');
      setTripData(null);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="app-container">
      {/* App Header */}
      <header className="app-header">
        <div className="header-inner">
          <div className="brand-logo">
            <div className="logo-icon-wrap">
              <Truck className="logo-icon" />
            </div>
            <div>
              <h1 className="brand-title">Spotter <span className="highlight-text">ELD</span></h1>
              <p className="brand-subtitle">FMCSA Daily Log & HOS Route Planner</p>
            </div>
          </div>
          <div className="compliance-tag">
            <ShieldCheck className="shield-icon" />
            <span>49 CFR § 395.3 Compliant</span>
          </div>
        </div>
      </header>

      {/* Main App Content */}
      <main className="main-content">
        <TripForm onSubmit={handleFormSubmit} isLoading={isLoading} error={error} />

        {tripData && (
          <div className="results-container">
            {/* Summary Metrics */}
            <SummaryCards
              route={tripData.route}
              summary={tripData.summary}
              dailyLogs={tripData.daily_logs}
            />

            {/* Interactive Map */}
            <RouteMap route={tripData.route} />

            {/* FMCSA Daily Log Sheets Section */}
            <section className="log-sheets-section">
              <div className="section-title">
                <FileCheck2 className="section-icon" />
                <h2>FMCSA Daily Log Sheets ({tripData.daily_logs.length} Day{tripData.daily_logs.length > 1 ? 's' : ''})</h2>
              </div>
              
              <div className="log-sheets-list">
                {tripData.daily_logs.map((log, index) => (
                  <DailyLogSheet
                    key={log.day_index}
                    log={log}
                    dayIndex={index}
                    totalDays={tripData.daily_logs.length}
                  />
                ))}
              </div>
            </section>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="app-footer">
        <p>Spotter AI Full Stack Technical Assessment &copy; 2026. Built with Django, DRF, React, Vite & Leaflet.</p>
      </footer>
    </div>
  );
}
