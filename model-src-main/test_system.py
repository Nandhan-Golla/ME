#!/usr/bin/env python3
"""
Quick system test for Q-VEDHA platform
"""

import requests
import time
import json

def test_backend_health():
    """Test if backend is running"""
    try:
        response = requests.get('http://localhost:3001/api/health', timeout=5)
        if response.status_code == 200:
            data = response.json()
            print("✅ Backend is healthy")
            print(f"   Services: {data.get('services', {})}")
            return True
        else:
            print(f"❌ Backend health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Backend not accessible: {e}")
        return False

def test_frontend():
    """Test if frontend is running"""
    try:
        response = requests.get('http://localhost:3000', timeout=5)
        if response.status_code == 200:
            print("✅ Frontend is accessible")
            return True
        else:
            print(f"❌ Frontend check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Frontend not accessible: {e}")
        return False

def main():
    print("🧪 Q-VEDHA System Test")
    print("=" * 40)
    
    # Test backend
    backend_ok = test_backend_health()
    
    # Test frontend
    frontend_ok = test_frontend()
    
    print("=" * 40)
    
    if backend_ok and frontend_ok:
        print("🎉 All systems operational!")
        print("\n📍 Access Points:")
        print("   Frontend: http://localhost:3000")
        print("   Backend:  http://localhost:3001")
        print("   Health:   http://localhost:3001/api/health")
        print("\n⚠️  Research Use Only - Not for clinical diagnosis")
        return 0
    else:
        print("⚠️  Some services are not running")
        print("\n🔧 To start services:")
        print("   ./start.sh (Linux/Mac)")
        print("   start.bat (Windows)")
        return 1

if __name__ == "__main__":
    exit(main())