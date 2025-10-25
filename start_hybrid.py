"""
Simplified hybrid server startup script
Runs both Django (web interface) and FastAPI (high-performance API) simultaneously
"""

import subprocess
import threading
import time
import os
import sys
from pathlib import Path

def run_django():
    """Run Django development server"""
    print("Starting Django server on http://127.0.0.1:8000")
    os.chdir(Path(__file__).parent)
    subprocess.run([
        sys.executable, "manage.py", "runserver", "127.0.0.1:8000"
    ])

def run_fastapi():
    """Run FastAPI server"""
    print("Starting FastAPI server on http://127.0.0.1:8002")
    os.chdir(Path(__file__).parent / "fastapi_app")
    subprocess.run([
        sys.executable, "-m", "uvicorn", "main:app", 
        "--host", "127.0.0.1", "--port", "8002", "--reload"
    ])

def main():
    """Main function to start both servers"""
    print("=" * 60)
    print("🚀 Starting OoO Store Hybrid Server")
    print("=" * 60)
    print("Django (Web Interface): http://127.0.0.1:8000")
    print("FastAPI (High-Performance API): http://127.0.0.1:8002")
    print("FastAPI Documentation: http://127.0.0.1:8002/docs")
    print("=" * 60)
    
    # Start Django in a separate thread
    django_thread = threading.Thread(target=run_django, daemon=True)
    django_thread.start()
    
    # Give Django a moment to start
    time.sleep(3)
    
    # Start FastAPI in the main thread
    try:
        run_fastapi()
    except KeyboardInterrupt:
        print("\nShutting down servers...")
        sys.exit(0)

if __name__ == "__main__":
    main()
