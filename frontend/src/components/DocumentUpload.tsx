import { useState, useRef } from 'react';

interface DocumentUploadProps {
  onUploadComplete: () => void
}

export const DocumentUpload: React.FC<DocumentUploadProps> = ({ onUploadComplete }) => {
  const [isDragging, setIsDragging] = useState(false)
  const [isUploading, setIsUploading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [uploadStatus, setUploadStatus] = useState<string | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(true)
  }

  const handleDragLeave = () => {
    setIsDragging(false)
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(false)
    const files = Array.from(e.dataTransfer.files)
    handleUpload(files)
  }

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files ? Array.from(e.target.files) : []
    handleUpload(files)
  }

  const handleUpload = async (files: File[]) => {
    if (files.length === 0) return

    setIsUploading(true)
    setProgress(0)
    setUploadStatus('Uploading documents...')

    const formData = new FormData()
    files.forEach((file) => {
      formData.append('files', file)
    })

    try {
      // Simulate progress
      const progressInterval = setInterval(() => {
        setProgress((prev) => Math.min(prev + 10, 90))
      }, 200)

      const response = await fetch('http://localhost:8000/documents/upload', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('Upload failed');
      }

      clearInterval(progressInterval)
      setProgress(100)
      setUploadStatus('Documents processed successfully!')

      setTimeout(() => {
        setIsUploading(false)
        setProgress(0)
        setUploadStatus(null)
        onUploadComplete()
      }, 1500)
    } catch (error) {
      setUploadStatus('Error uploading documents. Please try again.')
      setIsUploading(false)
      setProgress(0)
    }
  }

  return (
    <div className="upload-container">
      <div className="card">
        <h2 style={{ marginBottom: '24px' }}>Upload Documents</h2>
        
        <div
          className={`upload-zone ${isDragging ? 'active' : ''}`}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
        >
          <input
            type="file"
            ref={fileInputRef}
            style={{ display: 'none' }}
            multiple
            accept=".pdf,.doc,.docx,.txt,.md"
            onChange={handleFileSelect}
          />
          <div className="upload-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
              <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" />
              <polyline points="17,8 12,3 7,8" />
              <line x1="12" y1="3" x2="12" y2="15" />
            </svg>
          </div>
          <h3>Drop files here or click to upload</h3>
          <p>Supports PDF, DOC, DOCX, TXT, and MD files</p>
          <p style={{ fontSize: '0.875rem', marginTop: '12px', opacity: 0.7 }}>
            Maximum file size: 50MB per file
          </p>
        </div>

        {isUploading && (
          <div style={{ marginTop: '24px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
              <span>{uploadStatus}</span>
              <span>{progress}%</span>
            </div>
            <div className="progress-bar">
              <div className="progress-fill" style={{ width: `${progress}%` }} />
            </div>
          </div>
        )}

        <div style={{ marginTop: '32px' }}>
          <h3 style={{ marginBottom: '16px' }}>Supported Formats</h3>
          <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap' }}>
            {['PDF', 'DOC', 'DOCX', 'TXT', 'Markdown'].map((format) => (
              <span key={format} className="badge badge-success">
                {format}
              </span>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

