import React from 'react';
import { Calendar, Clock, FileText, CheckCircle2 } from 'lucide-react';

const STATUS_ROWS = [
  { key: 'OFF_DUTY', label: '1. OFF DUTY', y: 45, color: '#38bdf8' },
  { key: 'SLEEPER_BERTH', label: '2. SLEEPER BERTH', y: 85, color: '#818cf8' },
  { key: 'DRIVING', label: '3. DRIVING', y: 125, color: '#34d399' },
  { key: 'ON_DUTY_NOT_DRIVING', label: '4. ON DUTY (NOT DRIVING)', y: 165, color: '#fbbf24' },
];

function formatHour(val) {
  const hrs = Math.floor(val);
  const mins = Math.round((val - hrs) * 60);
  const padH = String(hrs).padStart(2, '0');
  const padM = String(mins).padStart(2, '0');
  return `${padH}:${padM}`;
}

export default function DailyLogSheet({ log, dayIndex, totalDays }) {
  if (!log) return null;

  const { date_label, totals, segments } = log;

  // Grid SVG Dimensions
  const marginX = 160;
  const gridWidth = 720; // 30px per hour
  const svgWidth = marginX + gridWidth + 90; // Totals column on right
  const svgHeight = 220;

  const getY = (status) => {
    const row = STATUS_ROWS.find((r) => r.key === status);
    return row ? row.y : 45;
  };

  // Generate status line paths and vertical connectors
  const lineElements = [];
  let prevY = null;

  segments.forEach((seg, idx) => {
    const xStart = marginX + seg.start * 30;
    const xEnd = marginX + seg.end * 30;
    const currentY = getY(seg.status);
    const rowObj = STATUS_ROWS.find((r) => r.key === seg.status);
    const color = rowObj ? rowObj.color : '#3b82f6';

    // Vertical connector line from previous segment position to current segment position
    if (prevY !== null && prevY !== currentY) {
      lineElements.push(
        <line
          key={`v-${idx}`}
          x1={xStart}
          y1={prevY}
          x2={xStart}
          y2={currentY}
          stroke="#e2e8f0"
          strokeWidth="3.5"
          strokeLinecap="round"
        />
      );
    }

    // Horizontal duty status segment line
    lineElements.push(
      <line
        key={`h-${idx}`}
        x1={xStart}
        y1={currentY}
        x2={xEnd}
        y2={currentY}
        stroke={color}
        strokeWidth="4.5"
        strokeLinecap="round"
      />
    );

    prevY = currentY;
  });

  return (
    <div className="glass-card log-sheet-card">
      <div className="log-sheet-header">
        <div className="log-title">
          <Calendar className="log-icon" />
          <h3>FMCSA Driver's Daily Log — {date_label}</h3>
          <span className="log-page-indicator">Day {dayIndex + 1} of {totalDays}</span>
        </div>
        <div className="log-compliance-badge">
          <CheckCircle2 className="check-icon" /> 24.0 Hours Accounted
        </div>
      </div>

      {/* SVG Paper ELD Grid */}
      <div className="svg-grid-wrapper">
        <svg viewBox={`0 0 ${svgWidth} ${svgHeight}`} className="fmcsa-svg-grid">
          {/* Header Hour Numbers (0 to 24) */}
          <g className="grid-header-hours">
            {Array.from({ length: 25 }).map((_, h) => {
              const x = marginX + h * 30;
              return (
                <g key={`h-num-${h}`}>
                  <text
                    x={x}
                    y={22}
                    textAnchor="middle"
                    fill="#94a3b8"
                    fontSize="11"
                    fontWeight="600"
                    fontFamily="Inter, sans-serif"
                  >
                    {h === 0 ? 'M' : h === 12 ? 'N' : h === 24 ? 'M' : h > 12 ? h - 12 : h}
                  </text>
                  {/* Vertical gridline */}
                  <line
                    x1={x}
                    y1={30}
                    x2={x}
                    y2={180}
                    stroke="#334155"
                    strokeWidth={h % 6 === 0 ? '1.5' : '0.75'}
                    strokeDasharray={h % 6 === 0 ? '' : '2, 2'}
                  />
                  {/* 15-minute minor ticks */}
                  {h < 24 && (
                    <>
                      <line x1={x + 7.5} y1={30} x2={x + 7.5} y2={36} stroke="#475569" strokeWidth="0.5" />
                      <line x1={x + 15} y1={30} x2={x + 15} y2={40} stroke="#64748b" strokeWidth="0.8" />
                      <line x1={x + 22.5} y1={30} x2={x + 22.5} y2={36} stroke="#475569" strokeWidth="0.5" />
                    </>
                  )}
                </g>
              );
            })}
          </g>

          {/* Row Labels & Background Grid Lines */}
          {STATUS_ROWS.map((row) => (
            <g key={`row-${row.key}`}>
              {/* Row Title */}
              <text
                x={12}
                y={row.y + 4}
                fill={row.color}
                fontSize="11"
                fontWeight="700"
                fontFamily="Outfit, sans-serif"
              >
                {row.label}
              </text>
              {/* Horizontal Row Guideline */}
              <line
                x1={marginX}
                y1={row.y}
                x2={marginX + gridWidth}
                y2={row.y}
                stroke="#1e293b"
                strokeWidth="1"
              />
            </g>
          ))}

          {/* Render Drawn Duty Lines */}
          {lineElements}

          {/* Totals Box on Right */}
          <g className="totals-column">
            <text x={marginX + gridWidth + 45} y={22} textAnchor="middle" fill="#94a3b8" fontSize="11" fontWeight="700">
              HOURS
            </text>
            <rect x={marginX + gridWidth + 15} y={30} width={60} height={150} fill="#0f172a" rx="6" stroke="#334155" />
            <text x={marginX + gridWidth + 45} y={49} textAnchor="middle" fill="#38bdf8" fontSize="12" fontWeight="700">
              {totals.off_duty}
            </text>
            <text x={marginX + gridWidth + 45} y={89} textAnchor="middle" fill="#818cf8" fontSize="12" fontWeight="700">
              {totals.sleeper_berth}
            </text>
            <text x={marginX + gridWidth + 45} y={129} textAnchor="middle" fill="#34d399" fontSize="12" fontWeight="700">
              {totals.driving}
            </text>
            <text x={marginX + gridWidth + 45} y={169} textAnchor="middle" fill="#fbbf24" fontSize="12" fontWeight="700">
              {totals.on_duty}
            </text>
            {/* Total 24 hr indicator */}
            <rect x={marginX + gridWidth + 15} y={185} width={60} height={24} fill="#1e293b" rx="4" />
            <text x={marginX + gridWidth + 45} y={201} textAnchor="middle" fill="#f8fafc" fontSize="11" fontWeight="800">
              24.0
            </text>
          </g>
        </svg>
      </div>

      {/* Remarks Strip below grid */}
      <div className="remarks-section">
        <div className="remarks-header">
          <FileText className="remarks-icon" />
          <span>REMARKS & DUTY STATUS CHANGES</span>
        </div>
        <div className="remarks-timeline">
          {segments.map((seg, idx) => (
            <div key={idx} className="remark-item">
              <div className="remark-time">
                <Clock className="mini-clock" />
                {formatHour(seg.start)} - {formatHour(seg.end)} ({seg.duration} hrs)
              </div>
              <div className={`remark-status-badge ${seg.status}`}>
                {seg.status.replace(/_/g, ' ')}
              </div>
              <div className="remark-label">
                {seg.label} {seg.location && <span className="remark-loc">@ {seg.location}</span>}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
