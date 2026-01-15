import React from 'react'

export const Sidebar: React.FC<{ currentView: string; onNavigate: (view: any) => void }> = ({ currentView, onNavigate }) => {
  const navItems = [
    { id: 'dashboard', label: 'Dashboard', icon: 'home' },
    { id: 'upload', label: 'Upload Documents', icon: 'upload' },
    { id: 'query', label: 'Ask Questions', icon: 'search' },
    { id: 'analytics', label: 'Analytics', icon: 'chart' },
  ]

  const icons: Record<string, React.ReactElement> = {
    home: (
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
        <path d="M3 9l9-7 9 7v11a2 2 0 01-2 2H5a2 2 0 01-2-2z" />
        <polyline points="9,22 9,12 15,12 15,22" />
      </svg>
    ),
    upload: (
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
        <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" />
        <polyline points="17,8 12,3 7,8" />
        <line x1="12" y1="3" x2="12" y2="15" />
      </svg>
    ),
    search: (
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
        <circle cx="11" cy="11" r="8" />
        <path d="M21 21l-4.35-4.35" />
      </svg>
    ),
    chart: (
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
        <line x1="18" y1="20" x2="18" y2="10" />
        <line x1="12" y1="20" x2="12" y2="4" />
        <line x1="6" y1="20" x2="6" y2="14" />
      </svg>
    ),
  }

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <a href="#" className="sidebar-logo">
          <svg viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" />
          </svg>
          <h1>IntelliDoc AI</h1>
        </a>
      </div>
      <nav className="sidebar-nav">
        <div className="nav-section">
          <p className="nav-section-title">Main Menu</p>
          {navItems.map((item) => (
            <div
              key={item.id}
              className={`nav-item ${currentView === item.id ? 'active' : ''}`}
              onClick={() => onNavigate(item.id)}
            >
              {icons[item.icon]}
              <span>{item.label}</span>
            </div>
          ))}
        </div>
      </nav>
    </aside>
  )
}

