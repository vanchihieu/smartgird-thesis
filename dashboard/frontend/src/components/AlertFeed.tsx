import React from 'react';
import type { Alert } from '../types';

const SEVERITY_COLORS: Record<string, string> = {
  CRITICAL: '#ef4444',
  HIGH: '#f97316',
  MEDIUM: '#eab308',
  INFO: '#22c55e',
};

interface Props {
  alerts: Alert[];
  onAcknowledge: (id: number) => void;
}

export function AlertFeed({ alerts, onAcknowledge }: Props) {
  return (
    <div style={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 12 }}>
      <div style={{ padding: '16px 20px', borderBottom: '1px solid #334155', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 style={{ margin: 0, fontSize: 16, fontWeight: 600 }}>Live Alert Feed</h2>
        <span style={{ fontSize: 12, color: '#64748b' }}>{alerts.length} alerts</span>
      </div>
      <div style={{ maxHeight: 420, overflowY: 'auto' }}>
        {alerts.length === 0 && (
          <div style={{ padding: 40, textAlign: 'center', color: '#475569' }}>
            No alerts yet. Waiting for detections...
          </div>
        )}
        {alerts.map(alert => (
          <div
            key={alert.id}
            style={{
              padding: '12px 20px',
              borderBottom: '1px solid #1e293b',
              display: 'flex',
              alignItems: 'center',
              gap: 12,
              opacity: alert.acknowledged ? 0.5 : 1,
              transition: 'opacity 0.2s',
            }}
          >
            {/* Severity dot */}
            <div style={{ width: 10, height: 10, borderRadius: '50%', background: SEVERITY_COLORS[alert.severity] || '#94a3b8', flexShrink: 0 }} />

            {/* Label */}
            <div style={{ flex: 1, minWidth: 0 }}>
              <div style={{ fontWeight: 600, fontSize: 14, color: SEVERITY_COLORS[alert.severity] || '#e2e8f0' }}>
                {alert.label.replace(/_/g, ' ')}
              </div>
              <div style={{ fontSize: 12, color: '#64748b', marginTop: 2 }}>
                {alert.substationId && `Substation: ${alert.substationId} · `}
                {alert.protocol && `Protocol: ${alert.protocol.toUpperCase()} · `}
                Confidence: {alert.confidence ? `${(alert.confidence * 100).toFixed(1)}%` : 'N/A'}
              </div>
            </div>

            {/* Time */}
            <div style={{ fontSize: 11, color: '#475569', flexShrink: 0 }}>
              {new Date(alert.detectedAt).toLocaleTimeString()}
            </div>

            {/* Severity badge */}
            <div style={{
              padding: '2px 8px',
              borderRadius: 9999,
              fontSize: 11,
              fontWeight: 600,
              background: `${SEVERITY_COLORS[alert.severity]}22`,
              color: SEVERITY_COLORS[alert.severity] || '#e2e8f0',
              border: `1px solid ${SEVERITY_COLORS[alert.severity] || '#334155'}55`,
              flexShrink: 0,
            }}>
              {alert.severity}
            </div>

            {/* Acknowledge button */}
            {!alert.acknowledged && (
              <button
                onClick={() => onAcknowledge(alert.id)}
                style={{
                  padding: '4px 10px', borderRadius: 6, border: '1px solid #334155',
                  background: 'transparent', color: '#94a3b8', cursor: 'pointer', fontSize: 11,
                  flexShrink: 0,
                }}
              >
                ACK
              </button>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
