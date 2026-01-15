from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from typing import List
import os
import shutil
from sqlalchemy.orm import Session
from loguru import logger

# Project-specific imports
from models.database import SessionLocal, Document
from core.doc_processor.processor import DocumentProcessor

router = APIRouter()

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Directory to store uploaded files temporarily
UPLOADS_DIR = "uploads"
os.makedirs(UPLOADS_DIR, exist_ok=True)

@router.post("/upload")
async def upload_files(files: List[UploadFile] = File(...), db: Session = Depends(get_db)):
    """
    Handles uploading, saving, and processing multiple files.
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files were provided.")

    processed_files = []
    processor = DocumentProcessor()

    for file in files:
        file_location = os.path.join(UPLOADS_DIR, file.filename)
        
        # Save the file to disk
        try:
            with open(file_location, "wb+") as file_object:
                shutil.copyfileobj(file.file, file_object)
        except Exception as e:
            logger.error(f"Failed to save file {file.filename}. Error: {e}")
            # We could continue to the next file or fail the whole batch
            continue 

        # Create a record in the database
        db_document = Document(
            filename=file.filename,
            file_path=file_location,
            file_size=os.path.getsize(file_location),
            file_type=file.content_type,
            processed=False 
        )
        db.add(db_document)
        db.commit()
        db.refresh(db_document)
        
        logger.info(f"Document '{file.filename}' saved with ID: {db_document.id}")

        # --- Trigger Processing ---
        # In a production system, this would be a background task (e.g., Celery)
        # For simplicity, we run it synchronously here.
        try:
            processor.process_document(document_id=db_document.id, file_path=file_location)
            processed_files.append(file.filename)
            logger.info(f"Synchronous processing finished for document ID: {db_document.id}")
        except Exception as e:
            logger.error(f"Failed to process document ID {db_document.id}. Error: {e}")
            # Mark as failed in DB?
            db_document.processed = False # Or a new 'failed' status
            db.commit()

    return {
        "message": f"Successfully uploaded and initiated processing for {len(processed_files)} files.",
        "processed_files": processed_files
    }

@router.get("/")
def list_docs(db: Session = Depends(get_db)):
    """
    Returns a list of all documents from the database.
    """
    documents = db.query(Document).order_by(Document.created_at.desc()).all()
    # Convert SQLAlchemy objects to dictionaries for JSON serialization
    return {"documents": [
        {
            "id": doc.id,
            "name": doc.filename,
            "size": doc.file_size,
            "processed": doc.processed,
            "uploaded_at": doc.created_at.isoformat()
        } for doc in documents
    ]}

@router.get("/{doc_id}")
def get_doc(doc_id: int, db: Session = Depends(get_db)):
    """
    Retrieves a single document by its ID.
    """
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return {
        "id": doc.id,
        "name": doc.filename,
        "size": doc.file_size,
        "processed": doc.processed,
        "uploaded_at": doc.created_at.isoformat()
    }

@router.delete("/{doc_id}")
def delete_doc(doc_id: int, db: Session = Depends(get_db)):
    """
    Deletes a document by its ID from the DB.
    (Note: This doesn't yet remove it from the vector store)
    """
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Also delete the file from disk
    if os.path.exists(doc.file_path):
        os.remove(doc.file_path)

    db.delete(doc)
    db.commit()
    
    return {"message": f"Document with id {doc_id} has been deleted."}
