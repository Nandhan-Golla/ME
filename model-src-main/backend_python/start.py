#!/usr/bin/env python3
"""
Q-VEDHA Backend Python Server Startup Script
"""

import os
import sys
import subprocess
import platform

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✓ Python {sys.version.split()[0]} detected")

def install_dependencies():
    """Install required dependencies"""
    print("Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"Error installing dependencies: {e}")
        sys.exit(1)

def check_environment():
    """Check environment variables"""
    env_file = "../.env"
    if os.path.exists(env_file):
        print("✓ Environment file found")
    else:
        print("⚠ Warning: .env file not found. Some features may not work.")
    
    # Check for API keys
    gemini_key = os.getenv("GEM")
    ionq_key = os.getenv("IONQ")
    
    print(f"✓ Gemini API: {'Configured' if gemini_key else 'Not configured'}")
    print(f"✓ IonQ API: {'Configured' if ionq_key else 'Not configured'}")

def create_directories():
    """Create necessary directories"""
    directories = ["./data", "./cache", "./cache/alphafold", "./uploads"]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    print("✓ Directories created")

def start_server():
    """Start the FastAPI server"""
    print("\n" + "="*50)
    print("Starting Q-VEDHA Python Backend Server...")
    print("="*50)
    
    port = os.getenv("PORT", "5000")
    
    try:
        # Start with uvicorn
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "main:app", 
            "--host", "0.0.0.0", 
            "--port", port,
            "--reload"
        ])
    except KeyboardInterrupt:
        print("\n✓ Server stopped by user")
    except Exception as e:
        print(f"Error starting server: {e}")
        sys.exit(1)

def main():
    """Main startup function"""
    print("Q-VEDHA Backend Python Setup")
    print("="*30)
    
    check_python_version()
    
    # Ask user if they want to install dependencies
    install_deps = input("Install/update dependencies? (y/n): ").lower().strip()
    if install_deps in ['y', 'yes', '']:
        install_dependencies()
    
    check_environment()
    create_directories()
    
    print("\n✓ Setup complete!")
    
    # Ask user if they want to start the server
    start_now = input("Start server now? (y/n): ").lower().strip()
    if start_now in ['y', 'yes', '']:
        start_server()
    else:
        print("\nTo start the server later, run:")
        print("python main.py")
        print("or")
        print("uvicorn main:app --host 0.0.0.0 --port 5000 --reload")

if __name__ == "__main__":
    main()