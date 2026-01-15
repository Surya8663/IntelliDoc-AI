import React from 'react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts'

interface AnalyticsProps {
  documents: any[]
}

export const Analytics: React.FC<AnalyticsProps> = ({ documents }) => {
  const queryData = [
    { name: 'Mon', queries: 12 },
    { name: 'Tue', queries: 19 },
    { name: 'Wed', queries: 23 },
    { name: 'Thu', queries: 28 },
    { name: 'Fri', queries: 22 },
    { name: 'Sat', queries: 8 },
    { name: 'Sun', queries: 5 },
  ]

  const documentData = [
    { name: 'PDFs', value: 45 },
    { name: 'DOCX', value: 25 },
    { name: 'TXT', value: 15 },
    { name: 'Other', value: 15 },
  ]

  const stats = [
    { label: 'Total Queries', value: '127', trend: '+23%' },
    { label: 'Avg Response Time', value: '1.2s', trend: '-15%' },
    { label: 'Accuracy Rate', value: '94%', trend: '+5%' },
    { label: 'Documents Indexed', value: documents.length.toString(), trend: '+8%' },
  ]

  return (
    <div className="analytics">
      <h2 style={{ marginBottom: '24px' }}>Analytics Dashboard</h2>

      <div className="stats-grid" style={{ marginBottom: '24px' }}>
        {stats.map((stat, index) => (
          <div key={index} className="stat-card">
            <div className="stat-content">
              <h3>{stat.value}</h3>
              <p>{stat.label}</p>
              <span style={{ fontSize: '0.75rem', color: stat.trend.startsWith('+') ? 'var(--success)' : 'var(--danger)' }}>
                {stat.trend} from last week
              </span>
            </div>
          </div>
        ))}
      </div>

      <div className="analytics-grid">
        <div className="chart-container">
          <h4 className="chart-title">Queries Over Time</h4>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={queryData}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
              <XAxis dataKey="name" stroke="var(--text-secondary)" />
              <YAxis stroke="var(--text-secondary)" />
              <Tooltip
                contentStyle={{
                  background: 'var(--bg-secondary)',
                  border: '1px solid var(--border)',
                  borderRadius: '8px',
                }}
              />
              <Line type="monotone" dataKey="queries" stroke="var(--primary)" strokeWidth={2} dot={{ fill: 'var(--primary)' }} />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-container">
          <h4 className="chart-title">Document Types</h4>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={documentData}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
              <XAxis dataKey="name" stroke="var(--text-secondary)" />
              <YAxis stroke="var(--text-secondary)" />
              <Tooltip
                contentStyle={{
                  background: 'var(--bg-secondary)',
                  border: '1px solid var(--border)',
                  borderRadius: '8px',
                }}
              />
              <Bar dataKey="value" fill="var(--secondary)" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="card">
          <h3 className="card-title" style={{ marginBottom: '16px' }}>Top Search Queries</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            {['Project timeline', 'Budget allocation', 'Team members', 'Meeting notes', 'API documentation'].map((query, index) => (
              <div key={index} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '12px', background: 'var(--bg-tertiary)', borderRadius: '8px' }}>
                <span>{query}</span>
                <span className="badge badge-success">{100 - index * 15}%</span>
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <h3 className="card-title" style={{ marginBottom: '16px' }}>System Health</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                <span>CPU Usage</span>
                <span>45%</span>
              </div>
              <div className="progress-bar">
                <div className="progress-fill" style={{ width: '45%' }} />
              </div>
            </div>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                <span>Memory Usage</span>
                <span>62%</span>
              </div>
              <div className="progress-bar">
                <div className="progress-fill" style={{ width: '62%' }} />
              </div>
            </div>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                <span>Disk Space</span>
                <span>38%</span>
              </div>
              <div className="progress-bar">
                <div className="progress-fill" style={{ width: '38%' }} />
              </div>
            </div>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                <span>API Latency</span>
                <span>23ms</span>
              </div>
              <div className="progress-bar">
                <div className="progress-fill" style={{ width: '23%' }} />
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

