import { useState, useEffect } from 'react';
import type { View } from './types';
import { QueryInterface } from './components/QueryInterface.tsx';
import { DocumentUpload } from './components/DocumentUpload.tsx';
import { Dashboard } from './components/Dashboard.tsx';
import { Analytics } from './components/Analytics.tsx';
import { Sidebar } from './components/Sidebar.tsx';
import { Header } from './components/Header.tsx';
import './App.css'


function App() {
  const [currentView, setCurrentView] = useState<View>('dashboard')
  const [documents, setDocuments] = useState<any[]>([])
  const [isLoading, setIsLoading] = useState(false)

  // Fetch documents on mount
  useEffect(() => {
    fetchDocuments()
  }, [])

  const fetchDocuments = async () => {
    try {
      const response = await fetch('http://localhost:8000/documents')
      if (response.ok) {
        const data = await response.json()
        setDocuments(data.documents || [])
      }
    } catch (error) {
      console.error('Error fetching documents:', error)
    }
  }

  const handleDocumentUploaded = () => {
    fetchDocuments()
    setCurrentView('dashboard')
  }

  const renderView = () => {
    switch (currentView) {
      case 'upload':
        return <DocumentUpload onUploadComplete={handleDocumentUploaded} />
      case 'query':
        return <QueryInterface documents={documents} />
      case 'analytics':
        return <Analytics documents={documents} />
      case 'dashboard':
      default:
        return <Dashboard documents={documents} onNavigate={setCurrentView} />
    }
  }

  return (
    <div className="app-container">
      <Sidebar currentView={currentView} onNavigate={setCurrentView} />
      <div className="main-content">
        <Header />
        <main className="content-area">
          {renderView()}
        </main>
      </div>
    </div>
  )
}

export default App

