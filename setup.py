#!/usr/bin/env python3
"""
Setup script for Steganography Suite
This script helps install dependencies and run the project
"""

import os
import sys
import subprocess
import platform

def run_command(command, cwd=None):
    """Run a command and return the result"""
    try:
        result = subprocess.run(command, shell=True, cwd=cwd, capture_output=True, text=True)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ is required")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
    return True

def check_node_version():
    """Check if Node.js is installed"""
    success, stdout, stderr = run_command("node --version")
    if success:
        print(f"✅ Node.js {stdout.strip()} detected")
        return True
    else:
        print("❌ Node.js is not installed. Please install Node.js 18+")
        return False

def install_python_dependencies():
    """Install Python dependencies"""
    print("\n📦 Installing Python dependencies...")
    success, stdout, stderr = run_command("pip install -r requirements.txt")
    if success:
        print("✅ Python dependencies installed successfully")
        return True
    else:
        print(f"❌ Failed to install Python dependencies: {stderr}")
        return False

def install_node_dependencies():
    """Install Node.js dependencies"""
    print("\n📦 Installing Node.js dependencies...")
    frontend_dir = os.path.join(os.getcwd(), "Frontend")
    if not os.path.exists(frontend_dir):
        print("❌ Frontend directory not found")
        return False
    
    success, stdout, stderr = run_command("npm install", cwd=frontend_dir)
    if success:
        print("✅ Node.js dependencies installed successfully")
        return True
    else:
        print(f"❌ Failed to install Node.js dependencies: {stderr}")
        return False

def run_django_migrations():
    """Run Django migrations"""
    print("\n🗄️ Running Django migrations...")
    success, stdout, stderr = run_command("python manage.py migrate")
    if success:
        print("✅ Django migrations completed successfully")
        return True
    else:
        print(f"❌ Failed to run migrations: {stderr}")
        return False

def create_env_file():
    """Create .env.local file for frontend"""
    frontend_dir = os.path.join(os.getcwd(), "Frontend")
    env_file = os.path.join(frontend_dir, ".env.local")
    
    if not os.path.exists(env_file):
        print("\n📝 Creating .env.local file...")
        with open(env_file, 'w') as f:
            f.write("NEXT_PUBLIC_API_URL=http://localhost:8000\n")
        print("✅ .env.local file created")
    else:
        print("✅ .env.local file already exists")

def main():
    """Main setup function"""
    print("🚀 Steganography Suite Setup")
    print("=" * 40)
    
    # Check prerequisites
    if not check_python_version():
        return False
    
    if not check_node_version():
        return False
    
    # Install dependencies
    if not install_python_dependencies():
        return False
    
    if not install_node_dependencies():
        return False
    
    # Setup Django
    if not run_django_migrations():
        return False
    
    # Create environment file
    create_env_file()
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Start Django server: python manage.py runserver")
    print("2. Start Next.js server: cd Frontend && npm run dev")
    print("3. Open http://localhost:3000 in your browser")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
