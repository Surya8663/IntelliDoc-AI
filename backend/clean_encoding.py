#!/usr/bin/env python3
import os
import re

def clean_file(filepath):
    """Remove non-ASCII characters from a file"""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        # Remove any non-ASCII characters
        cleaned = re.sub(r'[^\x00-\x7F]+', '', content)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(cleaned)
        
        print(f"Cleaned: {filepath}")
        return True
    except Exception as e:
        print(f"Error cleaning {filepath}: {e}")
        return False

# Clean all Python files
for root, dirs, files in os.walk('.'):
    for file in files:
        if file.endswith('.py'):
            filepath = os.path.join(root, file)
            clean_file(filepath)

print("All files cleaned!")
