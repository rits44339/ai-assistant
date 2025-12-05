import subprocess
import sys

def install_dependencies():
    """Install dependencies"""
    packages = [
        "streamlit==1.32.0",
        "openai==0.28.1",
        "python-dotenv==1.0.0",
        "numpy==1.26.4",
        "chromadb==0.4.22",
        "pandas==2.2.1",
        "requests==2.31.0"
    ]
    
    print("Installing dependencies...")
    for package in packages:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✓ {package}")
        except:
            print(f"✗ {package}")
    
    print("\n✅ Installation complete!")
    print("\nTo run: streamlit run app.py")

if __name__ == "__main__":
    install_dependencies()