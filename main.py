"""
FAQ Chatbot Application
Main entry point
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
def check_dependencies():
    """Check if all required packages are installed."""
    required = {
        'customtkinter': 'customtkinter',
        'sklearn': 'scikit-learn',
        'nltk': 'nltk',
        'numpy': 'numpy',
        'pandas': 'pandas'
    }
    
    
    missing = []
    for module, package in required.items():
        try:
            __import__(module)
        except ImportError:
            missing.append(package)
    
    if missing:
        print("❌ Missing packages detected!")
        print("Please install them with:")
        print(f"  pip install {' '.join(missing)}")
        sys.exit(1)
    
    print("✓ All dependencies satisfied")


def check_data_file():
    """Check if FAQ data file exists."""
    data_path = "data/faqs.json"
    if not os.path.exists(data_path):
        print(f"❌ FAQ data file not found: {data_path}")
        print("Please create the data/faqs.json file.")
        sys.exit(1)
    print(f"✓ FAQ data file found: {data_path}")


if __name__ == "__main__":
    print("=" * 50)
    print("   FAQ CHATBOT APPLICATION")
    print("   Starting up...")
    print("=" * 50)
    
    # Pre-flight checks
    check_dependencies()
    check_data_file()
    
    print("\n🚀 Launching GUI...\n")
    
    # Launch app
    from gui.app import run_app
    run_app()
