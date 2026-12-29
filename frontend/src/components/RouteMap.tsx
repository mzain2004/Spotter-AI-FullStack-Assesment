import L from 'leaflet'
import { MapContainer, Marker, Polyline, Popup, TileLayer } from 'react-leaflet'
import type { Trip } from '../api'
import { STOPS } from '../log'

// Stops where the driver only waits get a small dot, so they don't hide the towns
const pin = (type: string) => L.divIcon({ className: `pin ${type}`, iconSize: ['current', 'pickup', 'dropoff'].includes(type) ? [22, 22] : [16, 16] })

export function RouteMap({ route }: { route: Trip['route'] }) {
  const points = [...route.leg1_geometry, ...route.leg2_geometry]
  const bounds = L.latLngBounds(points.length ? points : route.stops.map(({ lat, lon }) => [lat, lon]))
  return (
    <section className="map">
      {/* A new trip gets a new map, because the bounds are only read once */}
      <MapContainer key={bounds.toBBoxString()} bounds={bounds} boundsOptions={{ padding: [40, 40] }} scrollWheelZoom={false}>
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        <Polyline positions={route.leg1_geometry} pathOptions={{ color: '#32373b', weight: 5, dashArray: '2 9' }} />
        <Polyline positions={route.leg2_geometry} pathOptions={{ color: '#32373b', weight: 5 }} />
        {route.stops.map((stop, index) => (
          <Marker key={index} position={[stop.lat, stop.lon]} icon={pin(stop.type)} title={STOPS[stop.type]} alt={STOPS[stop.type]}>
            <Popup><strong>{STOPS[stop.type]}</strong><br />{stop.location}, mile {Math.round(stop.mile_marker)}</Popup>
          </Marker>
        ))}
      </MapContainer>
      <ul className="key">
        <li><i className="pin current" /> Start, pickup and dropoff</li>
        <li><i className="pin rest" /> Rest or restart</li>
        <li><i className="pin fuel" /> Fuel or break</li>
        <li>The dotted road leads to the pickup</li>
      </ul>
    </section>
  )
}
