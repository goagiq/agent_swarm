#!/usr/bin/env python3
"""
Setup script for OCR Receipt Processing Agent Swarm
"""

import os
import sys
import subprocess
import platform
import shutil
from pathlib import Path


def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    
    print(f"✅ Python version: {sys.version}")
    return True


def install_dependencies():
    """Install Python dependencies."""
    print("\n📦 Installing Python dependencies...")
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Python dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install Python dependencies: {e}")
        return False


def install_tesseract():
    """Install Tesseract OCR based on the operating system."""
    print("\n🔍 Installing Tesseract OCR...")
    
    system = platform.system().lower()
    
    if system == "windows":
        return install_tesseract_windows()
    elif system == "linux":
        return install_tesseract_linux()
    elif system == "darwin":  # macOS
        return install_tesseract_macos()
    else:
        print(f"❌ Unsupported operating system: {system}")
        return False


def install_tesseract_windows():
    """Install Tesseract on Windows."""
    print("📋 Windows detected - Manual installation required")
    print("\nPlease follow these steps:")
    print("1. Download Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki")
    print("2. Install to default location: C:\\Program Files\\Tesseract-OCR\\")
    print("3. Add to PATH environment variable")
    print("4. Restart your terminal/command prompt")
    
    # Check if already installed
    tesseract_path = shutil.which("tesseract")
    if tesseract_path:
        print(f"✅ Tesseract found at: {tesseract_path}")
        return True
    
    print("❌ Tesseract not found in PATH")
    return False


def install_tesseract_linux():
    """Install Tesseract on Linux."""
    try:
        # Try different package managers
        package_managers = [
            ["apt-get", "update", "-y"],
            ["apt-get", "install", "-y", "tesseract-ocr"],
            ["apt-get", "install", "-y", "tesseract-ocr-eng"]
        ]
        
        for cmd in package_managers:
            subprocess.check_call(cmd)
        
        print("✅ Tesseract installed successfully on Linux")
        return True
        
    except subprocess.CalledProcessError:
        print("❌ Failed to install Tesseract via apt-get")
        print("Try: sudo apt-get install tesseract-ocr tesseract-ocr-eng")
        return False


def install_tesseract_macos():
    """Install Tesseract on macOS."""
    try:
        # Check if Homebrew is installed
        if not shutil.which("brew"):
            print("❌ Homebrew not found")
            print("Install Homebrew first: https://brew.sh/")
            return False
        
        subprocess.check_call(["brew", "install", "tesseract"])
        print("✅ Tesseract installed successfully on macOS")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install Tesseract: {e}")
        return False


def create_directories():
    """Create necessary directories."""
    print("\n📁 Creating directories...")
    
    directories = [
        "uploads",
        "reports",
        "logs",
        "temp"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")


def setup_database():
    """Initialize the database."""
    print("\n🗄️ Setting up database...")
    
    try:
        # Import and run database initialization
        from main import init_database
        init_database()
        print("✅ Database initialized successfully")
        return True
    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        return False


def test_installation():
    """Test the installation."""
    print("\n🧪 Testing installation...")
    
    try:
        # Test imports
        import pytesseract
        import pdf2image
        import cv2
        import pandas
        import plotly
        import fastapi
        import uvicorn
        
        print("✅ All Python packages imported successfully")
        
        # Test Tesseract
        try:
            version = pytesseract.get_tesseract_version()
            print(f"✅ Tesseract version: {version}")
        except Exception as e:
            print(f"❌ Tesseract test failed: {e}")
            return False
        
        return True
        
    except ImportError as e:
        print(f"❌ Import test failed: {e}")
        return False


def create_sample_data():
    """Create sample data for testing."""
    print("\n📄 Creating sample data...")
    
    try:
        # Create a sample receipt text file
        sample_receipt = """
        WALMART STORE #1234
        Receipt #12345
        Date: 12/15/2024
        
        MILK 2% GAL          $4.99
        BREAD WHOLE WHEAT    $3.49
        EGGS DOZEN           $2.99
        BANANAS 2LB          $1.99
        
        SUBTOTAL            $13.46
        TAX                 $1.08
        TOTAL               $14.54
        
        Thank you for shopping!
        """
        
        with open("sample_receipt.txt", "w") as f:
            f.write(sample_receipt)
        
        print("✅ Sample receipt data created")
        return True
        
    except Exception as e:
        print(f"❌ Failed to create sample data: {e}")
        return False


def print_next_steps():
    """Print next steps for the user."""
    print("\n" + "=" * 60)
    print("🎉 Setup completed successfully!")
    print("=" * 60)
    
    print("\n📋 Next steps:")
    print("1. Test the system:")
    print("   python test_system.py")
    
    print("\n2. Start the web interface:")
    print("   python main.py")
    
    print("\n3. Open your browser and visit:")
    print("   http://localhost:8000")
    
    print("\n4. Upload PDF receipts to test the system")
    
    print("\n📚 Documentation:")
    print("- README.md: Basic usage instructions")
    print("- config.py: Configuration options")
    print("- API documentation: http://localhost:8000/docs")
    
    print("\n🔧 Configuration:")
    print("- Edit config.py to customize settings")
    print("- Set environment variables for production deployment")
    
    print("\n🐛 Troubleshooting:")
    print("- Check logs in the logs/ directory")
    print("- Run test_system.py to diagnose issues")
    print("- Ensure Tesseract is properly installed")


def main():
    """Main setup function."""
    print("🚀 OCR Receipt Processing Agent Swarm Setup")
    print("=" * 60)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install Python dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Install Tesseract
    if not install_tesseract():
        print("⚠️ Tesseract installation failed. Please install manually.")
        print("Continuing with setup...")
    
    # Create directories
    create_directories()
    
    # Setup database
    if not setup_database():
        sys.exit(1)
    
    # Create sample data
    create_sample_data()
    
    # Test installation
    if not test_installation():
        print("⚠️ Installation test failed. Some features may not work.")
    
    # Print next steps
    print_next_steps()


if __name__ == "__main__":
    main() 