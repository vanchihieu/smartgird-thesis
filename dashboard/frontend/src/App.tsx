import React, { useState, useEffect, useCallback } from 'react';
import { io, Socket } from 'socket.io-client';
import { AlertFeed } from './components/AlertFeed';
import { MetricsCards } from './components/MetricsCards';
import { AttackTimeline } from './components/AttackTimeline';
import { AttackDistribution } from './components/AttackDistribution';
import type { Alert, Stats } from './types';

const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:3001';

export default function App() {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [stats, setStats] = useState<Stats | null>(null);
  const [timeline, setTimeline] = useState<any[]>([]);
  const [connected, setConnected] = useState(false);

  const fetchData = useCallback(async () => {
    try {
      const [alertsRes, statsRes, timelineRes] = await Promise.all([
        fetch(`${API_BASE}/alerts?limit=50`).then(r => r.json()),
        fetch(`${API_BASE}/alerts/stats`).then(r => r.json()),
        fetch(`${API_BASE}/alerts/timeline?hours=24`).then(r => r.json()),
      ]);
      setAlerts(alertsRes);
      setStats(statsRes);
      setTimeline(timelineRes);
    } catch (err) {
      console.error('API error:', err);
    }
  }, []);

  useEffect(() => {
    fetchData();

    const socket: Socket = io(API_BASE);
    socket.on('connect', () => setConnected(true));
    socket.on('disconnect', () => setConnected(false));
    socket.on('new_alert', (alert: Alert) => {
      setAlerts(prev => [alert, ...prev].slice(0, 100));
      fetchData(); // refresh stats too
    });

    return () => { socket.disconnect(); };
  }, [fetchData]);

  const acknowledgeAlert = async (id: number) => {
    await fetch(`${API_BASE}/alerts/${id}/acknowledge`, { method: 'PATCH' });
    setAlerts(prev => prev.map(a => a.id === id ? { ...a, acknowledged: true } : a));
  };

  return (
    <div style={{ minHeight: '100vh', backgroundColor: '#0f172a', color: '#e2e8f0', fontFamily: 'Inter, sans-serif' }}>
      {/* Header */}
      <header style={{ padding: '16px 24px', borderBottom: '1px solid #1e293b', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <div style={{ width: 32, height: 32, background: 'linear-gradient(135deg, #3b82f6, #8b5cf6)', borderRadius: 8, display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 700, fontSize: 14 }}>SG</div>
          <div>
            <h1 style={{ margin: 0, fontSize: 18, fontWeight: 700 }}>Smart Grid IDS</h1>
            <p style={{ margin: 0, fontSize: 12, color: '#64748b' }}>Intrusion Detection Dashboard</p>
          </div>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <div style={{ width: 8, height: 8, borderRadius: '50%', background: connected ? '#22c55e' : '#ef4444' }} />
          <span style={{ fontSize: 12, color: connected ? '#22c55e' : '#ef4444' }}>{connected ? 'Live' : 'Disconnected'}</span>
        </div>
      </header>

      <main style={{ padding: 24 }}>
        {/* Metrics Cards */}
        <MetricsCards stats={stats} />

        {/* Charts */}
        <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 20, marginTop: 20 }}>
          <AttackTimeline data={timeline} />
          <AttackDistribution data={stats} />
        </div>

        {/* Alert Feed */}
        <div style={{ marginTop: 20 }}>
          <AlertFeed alerts={alerts} onAcknowledge={acknowledgeAlert} />
        </div>
      </main>
    </div>
  );
}
