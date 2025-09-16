#!/usr/bin/env python3
"""
Run script for IT Connect API
"""

import os
import sys
import subprocess

def main():
    """Main function to run the application"""
    print("🚀 Starting IT Connect API...")
    
    # Change to the application directory
    app_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(app_dir)
    
    # Check if virtual environment exists
    if not os.path.exists("venv"):
        print("❌ Virtual environment not found. Please run setup.py first.")
        sys.exit(1)
    
    # Activate virtual environment and run the app
    if os.name == 'nt':  # Windows
        activate_cmd = "venv\\Scripts\\activate"
        python_cmd = "venv\\Scripts\\python"
    else:  # Unix/Linux/macOS
        activate_cmd = "source venv/bin/activate"
        python_cmd = "venv/bin/python"
    
    print("📦 Activating virtual environment...")
    print("🌐 Starting Flask development server...")
    print("📍 API will be available at: http://127.0.0.1:5000")
    print("📚 Swagger documentation: http://127.0.0.1:5000/apidocs/")
    print("⏹️  Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        subprocess.run(f"{activate_cmd} && {python_cmd} app.py", shell=True)
    except KeyboardInterrupt:
        print("\n👋 Server stopped. Goodbye!")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
