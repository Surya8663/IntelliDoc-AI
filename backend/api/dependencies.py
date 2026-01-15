# backend/api/dependencies.py
from models.database import SessionLocal

def get_db():
    """
    Dependency to get a new database session for each request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
