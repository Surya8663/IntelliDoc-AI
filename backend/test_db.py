# backend/test_db.py
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.database import engine, Base, SessionLocal, User

print("Testing database connection...")

# Create tables
Base.metadata.create_all(bind=engine)
print(" Tables created")

# Test connection
db = SessionLocal()
try:
    result = db.execute("SELECT 1")
    print(" Database connection successful")
    
    # Try to create a test user
    test_user = User(
        email="test@example.com",
        hashed_password="test",
        full_name="Test User"
    )
    db.add(test_user)
    db.commit()
    print(" User creation test passed")
    
    # Clean up
    db.query(User).filter(User.email == "test@example.com").delete()
    db.commit()
    print(" Cleanup successful")
    
except Exception as e:
    print(f" Error: {e}")
finally:
    db.close()

print("Database test complete!")