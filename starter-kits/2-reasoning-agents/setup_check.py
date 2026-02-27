"""
Quick setup script to verify environment and create necessary directories
"""
import os
import sys
from pathlib import Path


def check_python_version():
    """Check if Python version is 3.10+"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print(f"❌ Python 3.10+ required. You have {version.major}.{version.minor}")
        return False
    print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
    return True


def create_directories():
    """Create necessary directories"""
    dirs = ['data', 'logs']
    for dir_name in dirs:
        path = Path(dir_name)
        if not path.exists():
            path.mkdir(parents=True)
            print(f"✓ Created {dir_name}/ directory")
        else:
            print(f"✓ {dir_name}/ directory exists")


def check_env_file():
    """Check if .env file exists"""
    env_path = Path('.env')
    env_example_path = Path('.env.example')
    
    if not env_path.exists():
        if env_example_path.exists():
            print("⚠ .env file not found")
            print(f"  → Copy {env_example_path} to .env and add your credentials")
            return False
        else:
            print("❌ No .env.example file found")
            return False
    print("✓ .env file exists")
    return True


def check_dependencies():
    """Check if dependencies can be imported"""
    required_packages = [
        'azure.ai.projects',
        'azure.identity',
        'pydantic',
        'loguru',
        'rich',
        'dotenv'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package.replace('.', '_') if '.' in package else package)
            print(f"✓ {package}")
        except ImportError:
            missing.append(package)
            print(f"❌ {package} not installed")
    
    if missing:
        print("\n⚠ Missing packages. Install with:")
        print("  pip install -r requirements.txt")
        return False
    
    return True


def main():
    """Run setup checks"""
    print("="*60)
    print("Microsoft Certification Prep - Environment Setup Check")
    print("="*60)
    
    print("\n1. Checking Python version...")
    python_ok = check_python_version()
    
    print("\n2. Creating required directories...")
    create_directories()
    
    print("\n3. Checking environment file...")
    env_ok = check_env_file()
    
    print("\n4. Checking dependencies...")
    deps_ok = check_dependencies()
    
    print("\n" + "="*60)
    if python_ok and env_ok and deps_ok:
        print("✅ Setup complete! You're ready to run the application.")
        print("\nNext steps:")
        print("  1. Configure your .env file with Azure credentials")
        print("  2. Run: python main.py")
    else:
        print("⚠ Setup incomplete. Please address the issues above.")
        if not env_ok:
            print("\n  → Create .env file from .env.example")
        if not deps_ok:
            print("  → Run: pip install -r requirements.txt")
    print("="*60)


if __name__ == "__main__":
    main()
