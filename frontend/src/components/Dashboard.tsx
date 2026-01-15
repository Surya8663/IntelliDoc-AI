import React from 'react'

interface DashboardProps {
  documents: any[]
  onNavigate: (view: string) => void
}

export const Dashboard: React.FC<DashboardProps> = ({ documents, onNavigate }) => {
  const stats = [
    { label: 'Total Documents', value: documents.length, icon: 'blue', trend: '+12%' },
    { label: 'Questions Asked', value: 24, icon: 'green', trend: '+8%' },
    { label: 'Storage Used', value: '2.4 GB', icon: 'yellow', trend: '+5%' },
    { label: 'Active Sessions', value: 3, icon: 'purple', trend: '+2%' },
  ]

  const recentDocuments = documents.slice(0, 5)
  const activities = [
    { icon: 'upload', color: 'blue', text: 'New document uploaded', time: '2 minutes ago' },
    { icon: 'query', color: 'green', text: 'Question answered successfully', time: '5 minutes ago' },
    { icon: 'chart', color: 'purple', text: 'Analytics report generated', time: '1 hour ago' },
  ]

  return (
    <div className="dashboard">
      <div className="stats-grid">
        {stats.map((stat, index) => (
          <div key={index} className="stat-card">
            <div className={`stat-icon ${stat.icon}`}>
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                {stat.icon === 'blue' && (
                  <>
                    <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z" />
                    <polyline points="14,2 14,8 20,8" />
                  </>
                )}
                {stat.icon === 'green' && (
                  <>
                    <circle cx="11" cy="11" r="8" />
                    <path d="M21 21l-4.35-4.35" />
                  </>
                )}
                {stat.icon === 'yellow' && (
                  <>
                    <path d="M22 12h-4l-3 9L9 3l-3 9H2" />
                  </>
                )}
                {stat.icon === 'purple' && (
                  <>
                    <path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2" />
                    <circle cx="9" cy="7" r="4" />
                    <path d="M23 21v-2a4 4 0 00-3-3.87" />
                    <path d="M16 3.13a4 4 0 010 7.75" />
                  </>
                )}
              </svg>
            </div>
            <div className="stat-content">
              <h3>{stat.value}</h3>
              <p>{stat.label}</p>
            </div>
          </div>
        ))}
      </div>

      <div className="dashboard-grid">
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Recent Documents</h3>
            <button className="btn btn-secondary" onClick={() => onNavigate('upload')}>
              Upload New
            </button>
          </div>
          <div className="document-list">
            {recentDocuments.length > 0 ? (
              recentDocuments.map((doc, index) => (
                <div key={index} className="document-item">
                  <div className="document-info">
                    <div className="document-icon">
                      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                        <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z" />
                        <polyline points="14,2 14,8 20,8" />
                      </svg>
                    </div>
                    <div className="document-details">
                      <h4>{doc.title || doc.name || 'Untitled Document'}</h4>
                      <p>{doc.size ? `${(doc.size / 1024).toFixed(1)} KB` : 'Ready to query'}</p>
                    </div>
                  </div>
                  <span className="badge badge-success">Processed</span>
                </div>
              ))
            ) : (
              <div className="empty-state">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1">
                  <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z" />
                  <polyline points="14,2 14,8 20,8" />
                </svg>
                <h3>No documents yet</h3>
                <p>Upload your first document to get started</p>
                <button className="btn btn-primary" onClick={() => onNavigate('upload')}>
                  Upload Document
                </button>
              </div>
            )}
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Quick Actions</h3>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <button className="btn btn-primary" onClick={() => onNavigate('upload')}>
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" />
                <polyline points="17,8 12,3 7,8" />
                <line x1="12" y1="3" x2="12" y2="15" />
              </svg>
              Upload Document
            </button>
            <button className="btn btn-secondary" onClick={() => onNavigate('query')}>
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <circle cx="11" cy="11" r="8" />
                <path d="M21 21l-4.35-4.35" />
              </svg>
              Ask a Question
            </button>
            <button className="btn btn-secondary" onClick={() => onNavigate('analytics')}>
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <line x1="18" y1="20" x2="18" y2="10" />
                <line x1="12" y1="20" x2="12" y2="4" />
                <line x1="6" y1="20" x2="6" y2="14" />
              </svg>
              View Analytics
            </button>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Recent Activity</h3>
          </div>
          <div className="activity-feed">
            {activities.map((activity, index) => (
              <div key={index} className="activity-item">
                <div className={`activity-icon ${activity.color}`}>
                  {activity.icon === 'upload' && (
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" />
                      <polyline points="17,8 12,3 7,8" />
                      <line x1="12" y1="3" x2="12" y2="15" />
                    </svg>
                  )}
                  {activity.icon === 'query' && (
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <circle cx="11" cy="11" r="8" />
                      <path d="M21 21l-4.35-4.35" />
                    </svg>
                  )}
                  {activity.icon === 'chart' && (
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <line x1="18" y1="20" x2="18" y2="10" />
                      <line x1="12" y1="20" x2="12" y2="4" />
                      <line x1="6" y1="20" x2="6" y2="14" />
                    </svg>
                  )}
                </div>
                <div className="activity-content">
                  <p>{activity.text}</p>
                  <time>{activity.time}</time>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

