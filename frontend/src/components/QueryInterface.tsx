import React, { useState } from 'react'

interface QueryInterfaceProps {
  documents: any[]
}

export const QueryInterface: React.FC<QueryInterfaceProps> = ({ documents }) => {
  const [query, setQuery] = useState('')
  const [results, setResults] = useState<any[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [hasSearched, setHasSearched] = useState(false)

  const handleSearch = async () => {
    if (!query.trim()) return

    setIsLoading(true)
    setHasSearched(true)

    try {
      const response = await fetch('http://localhost:8000/query', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ question: query }),
      })

      if (response.ok) {
        const data = await response.json()
        setResults(data.answers || [])
      } else {
        console.error("Query API call failed:", response.statusText);
        setResults([]);
      }
    } catch (error) {
      console.error("Error during query:", error);
      setResults([]);
    }

    setIsLoading(false)
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && e.ctrlKey) {
      handleSearch()
    }
  }

  return (
    <div className="query-container">
      <div className="card" style={{ marginBottom: '24px' }}>
        <h2 style={{ marginBottom: '16px' }}>Ask Questions About Your Documents</h2>
        <div className="query-input-wrapper">
          <textarea
            className="query-input"
            placeholder="Ask a question about your documents... (Ctrl+Enter to submit)"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={handleKeyPress}
            style={{ minHeight: '120px', fontSize: '1rem' }}
          />
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '12px' }}>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
              Press Ctrl+Enter to submit your question
            </p>
            <button
              className="btn btn-primary"
              onClick={handleSearch}
              disabled={isLoading || !query.trim()}
            >
              {isLoading ? (
                <>
                  <span className="spinner" style={{ width: '16px', height: '16px' }} />
                  Searching...
                </>
              ) : (
                <>
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <circle cx="11" cy="11" r="8" />
                    <path d="M21 21l-4.35-4.35" />
                  </svg>
                  Search
                </>
              )}
            </button>
          </div>
        </div>
      </div>

      {isLoading && (
        <div className="loading-spinner">
          <span className="spinner" />
          <span>Searching through documents...</span>
        </div>
      )}

      {!isLoading && hasSearched && results.length === 0 && (
        <div className="empty-state">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1">
            <circle cx="11" cy="11" r="8" />
            <path d="M21 21l-4.35-4.35" />
          </svg>
          <h3>No results found</h3>
          <p>Try rephrasing your question or uploading more documents</p>
        </div>
      )}

      {!isLoading && results.length > 0 && (
        <div className="query-results">
          <h3 style={{ marginBottom: '16px' }}>Search Results</h3>
          {results.map((result, index) => (
            <div key={index} className="result-card">
              <div className="result-header">
                <span className="result-source">{result.source}</span>
                <span className="result-score">{(result.score * 100).toFixed(0)}% match</span>
                <span className="badge badge-success">Page {result.page}</span>
              </div>
              <div className="result-content">
                <p>{result.content}</p>
              </div>
            </div>
          ))}
        </div>
      )}

      {!hasSearched && documents.length === 0 && (
        <div className="empty-state">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1">
            <circle cx="11" cy="11" r="8" />
            <path d="M21 21l-4.35-4.35" />
          </svg>
          <h3>No documents to search</h3>
          <p>Upload some documents first to start asking questions</p>
        </div>
      )}
    </div>
  )
}

