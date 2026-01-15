# backend/clean_start.py
import os
import sys

print("=" * 50)
print("IntelliDoc AI - Clean Start")
print("=" * 50)

# Delete old database
db_file = "test.db"
if os.path.exists(db_file):
    os.remove(db_file)
    print(f" Removed old database: {db_file}")
else:
    print(f" No old database found")

# Delete __pycache__ directories
import shutil
for root, dirs, files in os.walk("."):
    for dir_name in dirs:
        if dir_name == "__pycache__":
            dir_path = os.path.join(root, dir_name)
            shutil.rmtree(dir_path, ignore_errors=True)
            print(f" Removed: {dir_path}")

print("\nNow run: uvicorn api.main:app --reload --port 8000")
print("=" * 50)