# backend/test_imports.py
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing imports...")

try:
    from sqlalchemy import create_engine
    print(" SQLAlchemy imported")
    
    from sqlalchemy.ext.declarative import declarative_base
    Base = declarative_base()
    print(" Declarative base created")
    
    from sqlalchemy import Column, Integer, String, JSON, DateTime
    from datetime import datetime
    
    # Test creating a simple model
    class TestModel(Base):
        __tablename__ = "test"
        id = Column(Integer, primary_key=True)
        name = Column(String)
        # Test using 'metadata' as column name
        test_metadata = Column(JSON)  # Changed from 'metadata'
        created_at = Column(DateTime, default=datetime.utcnow)
    
    print(" Test model created without 'metadata' column")
    
    # Create engine and tables
    engine = create_engine("sqlite:///./test2.db")
    Base.metadata.create_all(bind=engine)
    print(" Tables created successfully")
    
except Exception as e:
    print(f" Error: {e}")
    import traceback
    traceback.print_exc()