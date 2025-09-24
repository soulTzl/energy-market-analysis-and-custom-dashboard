
#!/usr/bin/env python
"""
CFP Energy Dashboard Setup Script
Automated installation and configuration
"""

import os
import subprocess
import sys
from pathlib import Path

def run_command(command):
    """Run shell command and handle errors"""
    try:
        result = subprocess.run(command, shell=True, check=True, 
                              capture_output=True, text=True)
        print(f"✅ {command}")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running: {command}")
        print(f"Error: {e.stderr}")
        return None

def check_python_version():
    """Check Python version compatibility"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ is required")
        sys.exit(1)
    print(f"✅ Python {version.major}.{version.minor} detected")

def install_requirements():
    """Install Python packages"""
    print("📦 Installing Python packages...")
    result = run_command(f"{sys.executable} -m pip install -r requirements.txt")
    if result is None:
        print("❌ Failed to install requirements")
        return False
    print("✅ All packages installed successfully")
    return True

def create_directories():
    """Create necessary directories"""
    directories = [
        "data/raw",
        "data/processed", 
        "data/historical",
        "outputs/reports",
        "outputs/charts",
        "logs"
    ]

    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {directory}")

def setup_environment():
    """Setup environment variables"""
    env_content = """# CFP Energy Dashboard Environment Variables
DASHBOARD_DEBUG=False
DASHBOARD_PORT=8501
LOG_LEVEL=INFO
DATA_CACHE_TIMEOUT=3600

# API Keys (add your keys here)
# YAHOO_FINANCE_API_KEY=your_key_here
# TRADING_ECONOMICS_API_KEY=your_key_here
# ALPHA_VANTAGE_API_KEY=your_key_here
"""

    with open(".env", "w") as f:
        f.write(env_content)
    print("✅ Environment file created (.env)")

def run_initial_tests():
    """Run basic tests to verify installation"""
    print("🧪 Running installation tests...")

    # Test imports
    try:
        import pandas as pd
        import numpy as np
        import streamlit as st
        import plotly.graph_objects as go
        print("✅ Core libraries imported successfully")
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

    # Test custom modules
    try:
        sys.path.append('src')
        from src.data_collection.data_collector import DataCollector
        from src.analysis.carbon_analyzer import CarbonTradingAnalyzer
        from src.visualization.chart_generator import CarbonTradingVisualizer
        print("✅ Custom modules loaded successfully")
    except ImportError as e:
        print(f"❌ Custom module error: {e}")
        return False

    return True

def main():
    """Main setup function"""
    print("🌱 CFP Energy Dashboard Setup")
    print("=" * 40)

    # Check Python version
    check_python_version()

    # Create directories
    create_directories()

    # Install requirements
    if not install_requirements():
        sys.exit(1)

    # Setup environment
    setup_environment()

    # Run tests
    if not run_initial_tests():
        print("❌ Installation tests failed")
        sys.exit(1)

    print("\n🎉 Setup completed successfully!")
    print("\nNext steps:")
    print("1. Run the dashboard: streamlit run main_dashboard.py")
    print("2. Open the demo notebook: jupyter notebook notebooks/comprehensive_demo.ipynb")
    print("3. Check the README.md for detailed documentation")
    print("\n🌱 Happy trading with CFP Energy Dashboard!")

if __name__ == "__main__":
    main()
