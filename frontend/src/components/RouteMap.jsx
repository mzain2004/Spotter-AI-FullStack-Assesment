import React, { useEffect } from 'react';
import { MapContainer, TileLayer, Polyline, Marker, Popup, useMap } from 'react-leaflet';
import L from 'leaflet';

// Helper component to auto-fit route bounds
function ChangeView({ bounds }) {
  const map = useMap();
  useEffect(() => {
    if (bounds && bounds.length > 0) {
      map.fitBounds(bounds, { padding: [40, 40] });
    }
  }, [bounds, map]);
  return null;
}

// Create custom SVG DivIcons for crisp visual markers
const createCustomIcon = (type) => {
  let color = '#3b82f6'; // blue default
  let label = 'C';
  let iconSvg = '';

  if (type === 'current') {
    color = '#3b82f6'; // Blue
    label = 'START';
    iconSvg = `<circle cx="12" cy="12" r="6" fill="${color}" />`;
  } else if (type === 'pickup') {
    color = '#10b981'; // Emerald Green
    label = 'PICKUP';
    iconSvg = `<path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" stroke="${color}" stroke-width="2" fill="none"/>`;
  } else if (type === 'dropoff') {
    color = '#ef4444'; // Rose Red
    label = 'DROPOFF';
    iconSvg = `<path d="M12 22s-8-4.5-8-11.8A8 8 0 0 1 12 2a8 8 0 0 1 8 8.2c0 7.3-8 11.8-8 11.8z" fill="${color}"/>`;
  } else if (type === 'fuel') {
    color = '#f59e0b'; // Amber
    label = 'FUEL';
    iconSvg = `<path d="M3 22V4a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v18" stroke="${color}" stroke-width="2" fill="none"/>`;
  }

  const html = `
    <div style="
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      transform: translate(-50%, -100%);
    ">
      <div style="
        background: rgba(15, 23, 42, 0.9);
        border: 2px solid ${color};
        color: #f8fafc;
        font-family: 'Inter', sans-serif;
        font-size: 10px;
        font-weight: 700;
        padding: 2px 6px;
        border-radius: 4px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.5);
        white-space: nowrap;
        margin-bottom: 2px;
      ">
        ${label}
      </div>
      <div style="
        width: 24px;
        height: 24px;
        background: ${color}22;
        border: 2px solid ${color};
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 0 12px ${color}88;
      ">
        <div style="width: 10px; height: 10px; background: ${color}; border-radius: 50%;"></div>
      </div>
    </div>
  `;

  return L.divIcon({
    html: html,
    className: 'custom-map-marker',
    iconSize: [0, 0],
    iconAnchor: [0, 0]
  });
};

export default function RouteMap({ route }) {
  if (!route || !route.geometry || route.geometry.length === 0) {
    return (
      <div className="glass-card map-placeholder">
        <p>Submit trip parameters above to render interactive route map.</p>
      </div>
    );
  }

  const geometry = route.geometry; // [[lat, lon], ...]
  const bounds = geometry;

  // Leg geometries if available
  const leg1Geom = route.leg1_geometry && route.leg1_geometry.length > 0 ? route.leg1_geometry : geometry;
  const leg2Geom = route.leg2_geometry && route.leg2_geometry.length > 0 ? route.leg2_geometry : [];

  return (
    <div className="glass-card map-container-card">
      <div className="card-header">
        <h3>Route & Stop Map</h3>
        <div className="map-legend">
          <span className="legend-item"><span className="dot current-dot"></span> Start</span>
          <span className="legend-item"><span className="dot pickup-dot"></span> Pickup</span>
          <span className="legend-item"><span className="dot fuel-dot"></span> Fuel Stop</span>
          <span className="legend-item"><span className="dot dropoff-dot"></span> Dropoff</span>
        </div>
      </div>

      <div className="leaflet-wrapper">
        <MapContainer
          center={geometry[0]}
          zoom={6}
          scrollWheelZoom={true}
          style={{ height: '420px', width: '100%', borderRadius: '12px' }}
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />

          <ChangeView bounds={bounds} />

          {/* Leg 1 Polyline */}
          {leg1Geom.length > 0 && (
            <Polyline
              positions={leg1Geom}
              pathOptions={{ color: '#3b82f6', weight: 5, opacity: 0.85 }}
            />
          )}

          {/* Leg 2 Polyline */}
          {leg2Geom.length > 0 && (
            <Polyline
              positions={leg2Geom}
              pathOptions={{ color: '#10b981', weight: 5, opacity: 0.85, dashArray: '8, 8' }}
            />
          )}

          {/* Stop Markers */}
          {route.stops && route.stops.map((stop, index) => (
            <Marker
              key={index}
              position={[stop.lat, stop.lon]}
              icon={createCustomIcon(stop.type)}
            >
              <Popup className="custom-popup">
                <div className="popup-card">
                  <span className={`popup-badge ${stop.type}`}>
                    {stop.type.toUpperCase()}
                  </span>
                  <h4>{stop.location}</h4>
                  <p className="popup-mileage">
                    Mile Marker: <strong>{stop.mile_marker} mi</strong>
                  </p>
                  <p className="popup-coords">
                    {stop.lat.toFixed(4)}, {stop.lon.toFixed(4)}
                  </p>
                </div>
              </Popup>
            </Marker>
          ))}
        </MapContainer>
      </div>
    </div>
  );
}
