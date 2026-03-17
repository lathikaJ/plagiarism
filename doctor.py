import sys
import os

def check_env():
    print("--- Antigravity Environment Doctor ---")
    print(f"Python Version: {sys.version}")
    print(f"Active Path: {sys.executable}")
    
    dependencies = [
        "fastapi", "pydantic", "uvicorn", "ml_engine", 
        "nltk", "numpy", "sentence_transformers", "sklearn", "streamlit",
        "PyPDF2", "docx", "bs4"
    ]
    
    missing = []
    print("\nChecking Dependencies...")
    for dep in dependencies:
        try:
            __import__(dep)
            print(f"[OK] {dep}")
        except ImportError:
            print(f"[MISSING] {dep}")
            missing.append(dep)
            
    if not missing:
        print("\nEnvironment is HEALTHY! Your code will run perfectly.")
        print("Note: If you still see red lines in your IDE, please select the correct Python interpreter.")
    else:
        print(f"\nEnvironment has {len(missing)} missing packages.")
        print("Run: pip install -r requirements.txt")

if __name__ == "__main__":
    check_env()
