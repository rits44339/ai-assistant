import subprocess
import sys

def install_dependencies():
    """Install all required packages"""
    print("🚀 Installing dependencies...")
    
    packages = [
        "streamlit==1.32.0",
        "transformers==4.38.2",
        "torch==2.3.0 --index-url https://download.pytorch.org/whl/cpu",
        "pymssql==2.2.7",
        "pandas==2.2.1",
        "openai==1.12.0",
        "python-dotenv==1.0.0",
        "numpy==1.26.4",
        "chromadb==0.4.22",
        "langchain==0.1.16",
        "langchain-community==0.0.27",
        "sentencepiece==0.2.0",
        "protobuf==4.25.3",
        "faiss-cpu==1.7.4"
    ]
    
    for package in packages:
        try:
            print(f"📦 Installing: {package.split('==')[0]}")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ Success: {package.split('==')[0]}")
        except Exception as e:
            print(f"❌ Failed: {package.split('==')[0]} - {e}")
    
    print("\n🎉 All dependencies installed!")
    print("\nTo run the application:")
    print("1. Update your .env file with API keys")
    print("2. Run: streamlit run app.py")

if __name__ == "__main__":
    install_dependencies()