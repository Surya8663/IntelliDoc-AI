import os
import uuid
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
import PyPDF2
import pdfplumber
from loguru import logger

# Import your database models
from models.database import SessionLocal, Document, DocumentChunk

class DocumentProcessor:
    def __init__(self):
        # 1. Initialize Embedding Model (Downloads model on first run)
        self.embedding_model = SentenceTransformer('all-mpnet-base-v2')
        
        # 2. Initialize Qdrant Client (Vector DB)
        # Using a local, on-disk database
        self.qdrant_client = QdrantClient(path="local_qdrant")
        
        # 3. Initialize Text Splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )

    def extract_text_from_pdf(self, file_path: str):
        """Extract text from PDF with page numbers"""
        text = ""
        page_map = {}
        
        try:
            # Try pdfplumber first (better for layout)
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n\n"
                        page_map[page_num] = page_text
        except Exception as e:
            logger.warning(f"pdfplumber failed, falling back to PyPDF2: {e}")
            # Fallback to PyPDF2
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page_num, page in enumerate(pdf_reader.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n\n"
                        page_map[page_num] = page_text
        
        return text, page_map

    def chunk_document(self, text: str, page_map: Dict[int, str]) -> List[Dict[str, Any]]:
        """Split document into chunks with metadata"""
        chunks = []
        raw_chunks = self.text_splitter.split_text(text)
        
        for i, chunk in enumerate(raw_chunks):
            # Find which page this chunk likely belongs to
            page_num = 1
            for page, content in page_map.items():
                if chunk[:50] in content: # Check first 50 chars to guess page
                    page_num = page
                    break
            
            chunk_data = {
                "chunk_index": i,
                "content": chunk,
                "metadata": {
                    "page_number": page_num,
                    "chunk_size": len(chunk)
                }
            }
            chunks.append(chunk_data)
        
        return chunks

    def create_embeddings(self, chunks: List[Dict[str, Any]]) -> List[List[float]]:
        """Create vector embeddings for chunks"""
        texts = [chunk["content"] for chunk in chunks]
        # Generate embeddings (768 dimensions for all-mpnet-base-v2)
        embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
        return embeddings.tolist()

    def store_in_qdrant(self, chunks: List[Dict[str, Any]], embeddings: List[List[float]], document_id: int):
        """Store chunks in Qdrant vector database"""
        points = []
        
        # Ensure collection exists
        collection_name = "documents"
        collections = self.qdrant_client.get_collections()
        existing_collections = [col.name for col in collections.collections]
        
        if collection_name not in existing_collections:
            self.qdrant_client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(size=768, distance=Distance.COSINE)
            )

        # Create Qdrant Points
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            # Generate a unique UUID for the vector point
            vector_id = str(uuid.uuid4())
            
            point = PointStruct(
                id=vector_id, 
                vector=embedding,
                payload={
                    "document_id": document_id,
                    "chunk_index": chunk["chunk_index"],
                    "content": chunk["content"],
                    "page_number": chunk["metadata"]["page_number"],
                    "chunk_size": chunk["metadata"]["chunk_size"]
                }
            )
            points.append(point)
        
        # Batch Upsert (much faster than one by one)
        self.qdrant_client.upsert(
            collection_name=collection_name,
            points=points
        )
        logger.info(f"Stored {len(points)} vectors in Qdrant for document {document_id}")

    def process_document(self, document_id: int, file_path: str):
        """Main processing pipeline called by background task"""
        logger.info(f"--- START PROCESSING: Document {document_id} ---")
        
        db: Session = SessionLocal()
        
        try:
            # 1. Check if document exists
            doc = db.query(Document).filter(Document.id == document_id).first()
            if not doc:
                logger.error(f"Document {document_id} not found in DB")
                return

            # 2. Extract Text
            logger.info("Extracting text...")
            text, page_map = self.extract_text_from_pdf(file_path)
            if not text:
                logger.warning("No text extracted from PDF")
                return

            # 3. Chunk Text
            logger.info("Chunking text...")
            chunks = self.chunk_document(text, page_map)

            # 4. Generate Embeddings
            logger.info("Generating embeddings...")
            embeddings = self.create_embeddings(chunks)

            # 5. Store in Qdrant
            logger.info("Storing in Vector DB...")
            self.store_in_qdrant(chunks, embeddings, document_id)

            # 6. Mark as Processed in SQL DB
            doc.processed = True
            db.commit()
            
            logger.info(f"--- FINISHED PROCESSING: Document {document_id} ---")

        except Exception as e:
            logger.error(f"Error processing document {document_id}: {str(e)}")
            # Optional: You could add a 'status' column to your DB to mark as 'FAILED'
        finally:
            db.close()