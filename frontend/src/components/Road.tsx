import type { Stop } from '../api'
import { STOPS } from '../log'

/** The trip as a straight road, with every stop at its mile. */
export function Road({ stops = [], miles = 0 }: { stops?: Stop[]; miles?: number }) {
  return (
    <div className="road">
      <ol className="wrap" aria-label={stops.length ? 'Stops along the road' : undefined}>
        {stops.map((stop, index) => (
          <li key={index} className={stop.type} style={{ left: `${miles ? (stop.mile_marker / miles) * 100 : 0}%` }}>
            <span className="sign" title={`${STOPS[stop.type]}, mile ${Math.round(stop.mile_marker)}`}>
              {STOPS[stop.type]}<span className="hidden">, mile {Math.round(stop.mile_marker)}</span>
            </span>
          </li>
        ))}
      </ol>
    </div>
  )
}
