#!/usr/bin/env python3
import subprocess
import sys
import os

# Initialize Python environment with uv
print("Initializing Python environment...")
subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], check=False)

# Install required packages
packages = ["fastapi", "uvicorn", "sqlalchemy", "pydantic"]
print(f"Installing packages: {', '.join(packages)}")
subprocess.run([sys.executable, "-m", "pip", "install"] + packages, check=False)

# Run the FastAPI server
print("\nStarting URL Shortener backend...")
print("API will be available at http://localhost:8000")
print("Interactive docs at http://localhost:8000/docs")

os.chdir("/vercel/share/v0-project")
subprocess.run([sys.executable, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"])
