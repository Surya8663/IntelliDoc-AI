#!/usr/bin/env python3
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print(" Testing IntelliDoc AI API Setup")
print("=" * 60)

# Test 1: Check main.py imports
print("\n1. Testing main.py imports...")
try:
    # Mock FastAPI to test imports
    import fastapi
    print("    FastAPI available")
    
    # Try to import the main module
    import importlib.util
    spec = importlib.util.spec_from_file_location("main", "api/main.py")
    main_module = importlib.util.module_from_spec(spec)
    
    # Execute with mock FastAPI app
    import fastapi
    mock_app = fastapi.FastAPI()
    sys.modules['fastapi'] = fastapi
    sys.modules['api.main'] = main_module
    
    # Try to load the module
    exec(open("api/main.py").read().replace("app = FastAPI", "app = mock_app"), globals())
    print("    main.py can be imported")
    
except Exception as e:
    print(f"    Error: {e}")

# Test 2: Check router files
print("\n2. Testing router files...")
for router_file in ["auth.py", "documents.py", "query.py"]:
    filepath = f"api/{router_file}"
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            content = f.read()
            if "APIRouter" in content:
                print(f"    {router_file}: Has APIRouter")
            else:
                print(f"    {router_file}: Missing APIRouter")
            if "@router" in content:
                num_routes = content.count("@router")
                print(f"     - {num_routes} routes found")
    else:
        print(f"    {router_file}: File missing")

# Test 3: Check database
print("\n3. Testing database...")
try:
    from models.database import SessionLocal, Base, engine
    print("    Database module imports")
    
    # Check if get_db exists
    import inspect
    from models.database import get_db
    if inspect.isgeneratorfunction(get_db):
        print("    get_db() is a generator function")
    else:
        print("    get_db() is not a generator")
        
except ImportError as e:
    print(f"    Database import error: {e}")
except Exception as e:
    print(f"    Database error: {e}")

print("\n" + "=" * 60)
print(" Test Complete!")
print("\nNext steps:")
print("1. Run: uvicorn api.main:app --reload --port 8000")
print("2. Open: http://localhost:8000/docs")
print("3. Test endpoints at: http://localhost:8000/test")
