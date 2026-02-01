#!/usr/bin/env python3
"""
Single command to start the entire Rural AI Symptom Checker project
This script starts both backend (FastAPI) and frontend (HTTP server)
"""

import subprocess
import time
import sys
import os
import signal
import threading
from pathlib import Path

def start_backend():
    """Start the FastAPI backend server"""
    print("🚀 Starting Backend Server (FastAPI)...")
    backend_dir = Path(__file__).parent / "backend"
    
    try:
        backend_process = subprocess.Popen(
            [sys.executable, "main.py"],
            cwd=backend_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True
        )
        
        # Wait a bit to check if backend starts successfully
        time.sleep(3)
        if backend_process.poll() is None:
            print("✅ Backend server started successfully!")
            print("📍 Backend URL: http://localhost:8000")
            print("📍 API Docs: http://localhost:8000/docs")
            return backend_process
        else:
            print("❌ Backend server failed to start")
            return None
            
    except Exception as e:
        print(f"❌ Error starting backend: {e}")
        return None

def start_frontend():
    """Start the frontend HTTP server"""
    print("🚀 Starting Frontend Server (HTTP)...")
    frontend_dir = Path(__file__).parent / "frontend"
    
    try:
        frontend_process = subprocess.Popen(
            [sys.executable, "-m", "http.server", "8080"],
            cwd=frontend_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True
        )
        
        # Wait a bit to check if frontend starts successfully
        time.sleep(2)
        if frontend_process.poll() is None:
            print("✅ Frontend server started successfully!")
            print("📍 Frontend URL: http://localhost:8080/login.html")
            return frontend_process
        else:
            print("❌ Frontend server failed to start")
            return None
            
    except Exception as e:
        print(f"❌ Error starting frontend: {e}")
        return None

def monitor_process(process, name):
    """Monitor a process and print its output"""
    try:
        for line in iter(process.stdout.readline, ''):
            if line.strip():
                print(f"[{name}] {line.strip()}")
    except Exception:
        pass

def main():
    """Main function to start both servers"""
    print("🏥 Rural AI Symptom Checker - Project Startup")
    print("=" * 50)
    
    # Check if servers are already running
    try:
        import requests
        backend_check = requests.get("http://localhost:8000/", timeout=2)
        if backend_check.status_code == 200:
            print("⚠️  Backend server appears to be already running!")
            backend_running = True
        else:
            backend_running = False
    except:
        backend_running = False
    
    try:
        frontend_check = requests.get("http://localhost:8080/", timeout=2)
        if frontend_check.status_code == 200:
            print("⚠️  Frontend server appears to be already running!")
            frontend_running = True
        else:
            frontend_running = False
    except:
        frontend_running = False
    
    if backend_running and frontend_running:
        print("✅ Both servers are already running!")
        print("📍 Access your app at: http://localhost:8080/login.html")
        return
    
    # Start backend first
    if not backend_running:
        backend_process = start_backend()
        if not backend_process:
            print("❌ Failed to start backend server. Exiting.")
            return
    else:
        backend_process = None
    
    # Start frontend
    if not frontend_running:
        frontend_process = start_frontend()
        if not frontend_process:
            print("❌ Failed to start frontend server. Stopping backend.")
            if backend_process:
                backend_process.terminate()
            return
    else:
        frontend_process = None
    
    print("\n" + "=" * 50)
    print("🎉 Project started successfully!")
    print("📍 Access your app at: http://localhost:8080/login.html")
    print("📍 API Documentation: http://localhost:8000/docs")
    
    # Open browser automatically
    try:
        import webbrowser
        webbrowser.open("http://localhost:8080/login.html")
        print("🌐 Browser opened automatically!")
    except Exception as e:
        print(f"⚠️  Could not open browser automatically: {e}")
        print("   Please manually visit: http://localhost:8080/login.html")
    
    print("\n🔧 Features available:")
    print("   • Patient/Doctor Login & Registration")
    print("   • AI-powered Symptom Checker")
    print("   • Doctor Availability")
    print("   • Session Management")
    print("   • Real LLM Integration (not predefined answers)")
    print("\n⚠️  Press Ctrl+C to stop both servers")
    
    # Monitor processes
    try:
        if backend_process:
            backend_thread = threading.Thread(target=monitor_process, args=(backend_process, "Backend"))
            backend_thread.daemon = True
            backend_thread.start()
        
        if frontend_process:
            frontend_thread = threading.Thread(target=monitor_process, args=(frontend_process, "Frontend"))
            frontend_thread.daemon = True
            frontend_thread.start()
        
        # Keep main thread alive
        while True:
            time.sleep(1)
            
            # Check if processes are still running
            if backend_process and backend_process.poll() is not None:
                print("❌ Backend server stopped unexpectedly")
                break
            if frontend_process and frontend_process.poll() is not None:
                print("❌ Frontend server stopped unexpectedly")
                break
                
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down servers...")
        if backend_process:
            backend_process.terminate()
            backend_process.wait(timeout=5)
        if frontend_process:
            frontend_process.terminate()
            frontend_process.wait(timeout=5)
        print("✅ Servers stopped successfully!")

if __name__ == "__main__":
    main()