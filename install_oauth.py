"""
Quick setup script for OAuth dependencies
"""
import subprocess
import sys

def install_dependencies():
    """Install OAuth dependencies"""
    packages = [
        'authlib',
        'requests-oauthlib',
        'Flask-WTF',
        'python-dotenv'  # To load .env file
    ]
    
    print("=" * 60)
    print("Installing OAuth dependencies...")
    print("=" * 60)
    
    for package in packages:
        print(f"\n📦 Installing {package}...")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
            print(f"✓ {package} installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"✗ Failed to install {package}: {e}")
            return False
    
    print("\n" + "=" * 60)
    print("✓ All dependencies installed successfully!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Run: python add_oauth_columns.py")
    print("2. Create .env file from .env.example")
    print("3. Configure Google and Facebook OAuth (see OAUTH_SETUP_GUIDE.md)")
    print("4. Run: python app.py")
    return True

if __name__ == '__main__':
    install_dependencies()
