#!/usr/bin/env python3
"""Setup script for AI Meeting Assistant"""
import os
import sys
import subprocess
from pathlib import Path


def print_header(text):
    """Print section header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def check_python_version():
    """Check if Python version is compatible"""
    print_header("Checking Python Version")
    
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 11):
        print(f"❌ Python 3.11+ required (you have {version.major}.{version.minor})")
        sys.exit(1)
    
    print(f"✓ Python {version.major}.{version.minor}.{version.micro}")


def create_venv():
    """Create virtual environment"""
    print_header("Creating Virtual Environment")
    
    venv_path = Path("venv")
    if venv_path.exists():
        print("✓ Virtual environment already exists")
        return
    
    try:
        subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
        print("✓ Virtual environment created")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error creating virtual environment: {e}")
        sys.exit(1)


def install_dependencies():
    """Install required packages"""
    print_header("Installing Dependencies")
    
    # Get pip path based on OS
    pip_cmd = "venv\\Scripts\\pip" if sys.platform == "win32" else "venv/bin/pip"
    
    try:
        subprocess.run([pip_cmd, "install", "--upgrade", "pip"], check=True)
        print("✓ pip upgraded")
        
        subprocess.run([pip_cmd, "install", "-r", "requirements.txt"], check=True)
        print("✓ Dependencies installed")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        sys.exit(1)


def setup_env_file():
    """Setup .env file"""
    print_header("Setting Up Environment Variables")
    
    env_path = Path(".env")
    example_path = Path(".env.example")
    
    if env_path.exists():
        print("✓ .env file already exists")
        return
    
    if not example_path.exists():
        print("❌ .env.example not found")
        return
    
    try:
        example_path.rename(env_path)
        print("✓ .env file created from .env.example")
    except Exception as e:
        print(f"❌ Error creating .env file: {e}")
        return
    
    print("\n📝 Edit .env file with your configuration:")
    print("   - GEMINI_API_KEY or OPENAI_API_KEY")
    print("   - HF_TOKEN (for Pyannote)")
    print("   - DATABASE_URL (if not using local PostgreSQL)")
    print("   - WHISPER_DEVICE (cuda or cpu)")


def create_directories():
    """Create necessary directories"""
    print_header("Creating Directories")
    
    directories = [
        "uploads",
        "logs",
        "data",
        "credentials"
    ]
    
    for dir_name in directories:
        dir_path = Path(dir_name)
        dir_path.mkdir(exist_ok=True)
        print(f"✓ {dir_name}/")


def setup_database():
    """Setup database"""
    print_header("Setting Up Database")
    
    python_cmd = "venv\\Scripts\\python" if sys.platform == "win32" else "venv/bin/python"
    
    print("Make sure PostgreSQL is running!")
    print("Update DATABASE_URL in .env if using non-default settings")
    
    try:
        # Initialize database tables
        subprocess.run(
            [python_cmd, "-c", 
             "from models import init_db; init_db()"],
            check=True
        )
        print("✓ Database tables created")
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Could not initialize database: {e}")
        print("   You can run this manually later")


def print_next_steps():
    """Print next steps"""
    print_header("Setup Complete! 🎉")
    
    if sys.platform == "win32":
        activate_cmd = ".\\venv\\Scripts\\activate"
        backend_cmd = "cd backend && python -m uvicorn main:app --reload"
        frontend_cmd = "cd frontend && streamlit run app.py"
    else:
        activate_cmd = "source venv/bin/activate"
        backend_cmd = "cd backend && python -m uvicorn main:app --reload"
        frontend_cmd = "cd frontend && streamlit run app.py"
    
    print("\nNext steps:")
    print(f"\n1. Activate virtual environment:")
    print(f"   {activate_cmd}")
    
    print(f"\n2. Edit .env with your API keys:")
    print(f"   - GEMINI_API_KEY or OPENAI_API_KEY")
    print(f"   - HF_TOKEN")
    
    print(f"\n3. Start PostgreSQL (if not running)")
    
    print(f"\n4. Terminal 1 - Start FastAPI backend:")
    print(f"   {backend_cmd}")
    
    print(f"\n5. Terminal 2 - Start Streamlit frontend:")
    print(f"   {frontend_cmd}")
    
    print(f"\n6. Open your browser:")
    print(f"   Frontend: http://localhost:8501")
    print(f"   API Docs: http://localhost:8000/docs")
    
    print(f"\n📚 Documentation:")
    print(f"   - See README.md for detailed setup")
    print(f"   - API docs available at http://localhost:8000/docs")
    print(f"   - Configuration guide in config/settings.py")


def main():
    """Run setup process"""
    print("\n" + "=" * 60)
    print("  🎙️  AI Meeting Assistant - Setup")
    print("=" * 60)
    
    try:
        check_python_version()
        create_venv()
        install_dependencies()
        create_directories()
        setup_env_file()
        setup_database()
        print_next_steps()
    except KeyboardInterrupt:
        print("\n\n❌ Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
