#!/usr/bin/env python3
"""
Setup script for IT Connect API
"""

import os
import subprocess
import sys

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"Running: {description}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return False

def main():
    print("🚀 Setting up IT Connect API...")
    
    # Check if virtual environment exists
    if not os.path.exists("venv"):
        print("Creating virtual environment...")
        if not run_command("python -m venv venv", "Virtual environment creation"):
            sys.exit(1)
    
    # Activate virtual environment and install dependencies
    if os.name == 'nt':  # Windows
        activate_cmd = "venv\\Scripts\\activate"
        pip_cmd = "venv\\Scripts\\pip"
    else:  # Unix/Linux/macOS
        activate_cmd = "source venv/bin/activate"
        pip_cmd = "venv/bin/pip"
    
    # Install requirements
    if not run_command(f"{pip_cmd} install -r requirements.txt", "Installing dependencies"):
        sys.exit(1)
    
    # Set Flask app environment variable
    os.environ['FLASK_APP'] = 'app.py'
    
    # Initialize database migrations
    if not run_command(f"{activate_cmd} && flask db init", "Initializing database migrations"):
        print("⚠️  Database migrations may already be initialized")
    
    # Create initial migration
    if not run_command(f"{activate_cmd} && flask db migrate -m 'Initial migration'", "Creating initial migration"):
        print("⚠️  Migration may already exist")
    
    print("\n🎉 Setup completed!")
    print("\nNext steps:")
    print("1. Set up your PostgreSQL database")
    print("2. Update DATABASE_URL in your environment or .env file")
    print("3. Run: flask db upgrade")
    print("4. Run: python app.py")

if __name__ == "__main__":
    main()
