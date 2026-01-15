# IntelliDoc AI

A production-grade, multi-modal RAG system that goes beyond basic document Q&A to provide intelligent document understanding, collaborative knowledge management, and actionable insights.

## 🚀 Features

### Core RAG Features
- **Multi-Document Support**: Query across multiple documents simultaneously
- **Hybrid Search**: Combines vector similarity (dense) with keyword matching (sparse)
- **Smart Citations**: Every answer includes exact page numbers and source references
- **Real-time Processing**: Background document processing with progress tracking

### Advanced Features
- **Knowledge Graph Visualization**: See how concepts connect across your documents
- **Temporal Intelligence**: Understand time-based queries and document evolution
- **Multi-Modal Support**: Extract and query tables, charts, and images from PDFs
- **Analytics Dashboard**: Insights into your documents and query patterns

### Production Features
- **User Authentication**: Secure login and document access control
- **Rate Limiting**: Protect against abuse
- **Monitoring**: Prometheus metrics and structured logging
- **Docker Support**: Easy deployment with Docker Compose

## 🏗️ Architecture
Frontend (React) → FastAPI Backend → Vector DB (Qdrant) + PostgreSQL + Redis
↓
LLM (Groq/Ollama)
↓
Embeddings (Sentence Transformers)


## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **PostgreSQL** - Primary database
- **Redis** - Caching and job queue
- **Qdrant** - Vector database for embeddings
- **Celery** - Background task processing

### AI/ML
- **Groq API** - Primary LLM (Llama 3.1)
- **Ollama** - Local LLM fallback
- **Sentence Transformers** - Embedding generation
- **spaCy** - Named Entity Recognition
- **NetworkX** - Knowledge graph construction

### Frontend
- **React + TypeScript** - Modern frontend framework
- **TailwindCSS** - Utility-first CSS
- **shadcn/ui** - UI component library
- **Recharts** - Data visualization
- **PDF.js** - PDF rendering

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- Groq API key (free tier available)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/intellidoc-ai.git
   cd intellidoc-ai

   
