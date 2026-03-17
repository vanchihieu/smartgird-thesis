import React from 'react';
import type { Stats } from '../types';

const CARD_CONFIGS = [
  { key: 'CRITICAL', label: 'Critical', color: '#ef4444', bg: '#450a0a' },
  { key: 'HIGH', label: 'High', color: '#f97316', bg: '#431407' },
  { key: 'MEDIUM', label: 'Medium', color: '#eab308', bg: '#422006' },
  { key: 'INFO', label: 'Normal', color: '#22c55e', bg: '#052e16' },
];

interface Props { stats: Stats | null; }

export function MetricsCards({ stats }: Props) {
  const total = stats ? Object.values(stats).reduce((a, b) => a + b, 0) : 0;
  const attacks = stats ? (total - (stats.INFO || 0)) : 0;
  const detectionRate = total > 0 ? ((attacks / total) * 100).toFixed(1) : '0.0';

  return (
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: 16 }}>
      {/* Total alerts */}
      <div style={cardStyle('#1e293b', '#3b82f6')}>
        <div style={labelStyle}>Total Alerts</div>
        <div style={valueStyle('#3b82f6')}>{total.toLocaleString()}</div>
        <div style={subStyle}>Last 24h</div>
      </div>
      {/* Attack rate */}
      <div style={cardStyle('#1e293b', '#8b5cf6')}>
        <div style={labelStyle}>Attack Rate</div>
        <div style={valueStyle('#8b5cf6')}>{detectionRate}%</div>
        <div style={subStyle}>{attacks} attacks detected</div>
      </div>
      {/* Per-severity */}
      {CARD_CONFIGS.map(cfg => (
        <div key={cfg.key} style={cardStyle(cfg.bg, cfg.color)}>
          <div style={labelStyle}>{cfg.label}</div>
          <div style={valueStyle(cfg.color)}>{stats?.[cfg.key] ?? 0}</div>
          <div style={subStyle}>{cfg.key} severity</div>
        </div>
      ))}
    </div>
  );
}

const cardStyle = (bg: string, border: string): React.CSSProperties => ({
  background: bg,
  border: `1px solid ${border}33`,
  borderRadius: 12,
  padding: '16px 20px',
});
const labelStyle: React.CSSProperties = { fontSize: 12, color: '#94a3b8', marginBottom: 8 };
const valueStyle = (color: string): React.CSSProperties => ({ fontSize: 28, fontWeight: 700, color, lineHeight: 1 });
const subStyle: React.CSSProperties = { fontSize: 11, color: '#475569', marginTop: 4 };
