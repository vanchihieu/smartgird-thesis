import React from 'react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

interface Props { data: any[]; }

const LABEL_COLORS: Record<string, string> = {
  FDI_ATTACK: '#ef4444',
  DOS_ATTACK: '#f97316',
  REPLAY_ATTACK: '#eab308',
  MITM_ATTACK: '#a855f7',
  COVERT_CHANNEL: '#06b6d4',
  NORMAL: '#22c55e',
};

export function AttackTimeline({ data }: Props) {
  // Pivot: group by hour, with each label as a key
  const pivot: Record<string, Record<string, number>> = {};
  const labels = new Set<string>();

  data.forEach(row => {
    const hour = new Date(row.hour).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    if (!pivot[hour]) pivot[hour] = { hour };
    pivot[hour][row.label] = parseInt(row.count);
    labels.add(row.label);
  });

  const chartData = Object.values(pivot);

  return (
    <div style={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 12, padding: 20 }}>
      <h3 style={{ margin: '0 0 16px', fontSize: 15, fontWeight: 600 }}>Attack Timeline (24h)</h3>
      {chartData.length === 0 ? (
        <div style={{ height: 220, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#475569' }}>
          No data available
        </div>
      ) : (
        <ResponsiveContainer width="100%" height={220}>
          <AreaChart data={chartData} margin={{ top: 5, right: 10, left: -20, bottom: 0 }}>
            <defs>
              {Array.from(labels).map(label => (
                <linearGradient key={label} id={`grad-${label}`} x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={LABEL_COLORS[label] || '#64748b'} stopOpacity={0.3} />
                  <stop offset="95%" stopColor={LABEL_COLORS[label] || '#64748b'} stopOpacity={0} />
                </linearGradient>
              ))}
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
            <XAxis dataKey="hour" tick={{ fontSize: 11, fill: '#64748b' }} />
            <YAxis tick={{ fontSize: 11, fill: '#64748b' }} />
            <Tooltip contentStyle={{ background: '#0f172a', border: '1px solid #334155', borderRadius: 8 }} />
            <Legend iconSize={10} wrapperStyle={{ fontSize: 11 }} />
            {Array.from(labels).filter(l => l !== 'NORMAL').map(label => (
              <Area
                key={label}
                type="monotone"
                dataKey={label}
                stroke={LABEL_COLORS[label] || '#64748b'}
                fill={`url(#grad-${label})`}
                strokeWidth={2}
                name={label.replace(/_/g, ' ')}
              />
            ))}
          </AreaChart>
        </ResponsiveContainer>
      )}
    </div>
  );
}
