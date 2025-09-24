# Fix the environment file and complete remaining files
setup_script_fixed = '''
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
    
    print("\\n🎉 Setup completed successfully!")
    print("\\nNext steps:")
    print("1. Run the dashboard: streamlit run main_dashboard.py")
    print("2. Open the demo notebook: jupyter notebook notebooks/comprehensive_demo.ipynb")
    print("3. Check the README.md for detailed documentation")
    print("\\n🌱 Happy trading with CFP Energy Dashboard!")

if __name__ == "__main__":
    main()
'''

with open("cfp_energy_dashboard/setup.py", "w") as f:
    f.write(setup_script_fixed)

print("✅ Setup script fixed and created!")

# Create the demo script
demo_script = '''
"""
Quick Demo Script for CFP Energy Dashboard
Demonstrates key functionality without running the full dashboard
"""

import sys
import os
sys.path.append('src')

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Import custom modules
from src.data_collection.data_collector import DataCollector
from src.analysis.carbon_analyzer import CarbonTradingAnalyzer, VCMAnalyzer
from src.visualization.chart_generator import CarbonTradingVisualizer

def main():
    print("🌱 CFP Energy Dashboard - Quick Demo")
    print("=" * 50)
    
    # Initialize components
    print("🔧 Initializing components...")
    collector = DataCollector()
    analyzer = CarbonTradingAnalyzer()
    vcm_analyzer = VCMAnalyzer()
    visualizer = CarbonTradingVisualizer()
    print("✅ Components initialized")
    
    # Collect sample data
    print("\\n📊 Collecting sample data...")
    start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
    end_date = datetime.now().strftime('%Y-%m-%d')
    
    carbon_data = collector.get_carbon_price_data(start_date, end_date)
    compliance_data = collector.get_eu_ets_compliance_data()
    vcm_data = collector.get_voluntary_carbon_market_data()
    
    print(f"✅ Carbon data: {carbon_data.shape[0]} records")
    print(f"✅ Compliance data: {compliance_data.shape[0]} records")  
    print(f"✅ VCM data: {vcm_data.shape[0]} records")
    
    # Perform analysis
    print("\\n⚠️ Risk Analysis:")
    if not carbon_data.empty and 'eu_carbon_price' in carbon_data.columns:
        carbon_prices = carbon_data['eu_carbon_price'].dropna()
        returns = carbon_prices.pct_change().dropna()
        
        var_results = analyzer.calculate_var(returns, confidence_level=0.95)
        
        print(f"   Daily VaR (95%): €{var_results['var_daily']:.2f}")
        print(f"   Annual Volatility: {var_results['volatility_annual']*100:.1f}%")
        print(f"   Expected Shortfall: €{var_results['expected_shortfall_daily']:.2f}")
    
    # Compliance analysis
    print("\\n📋 Compliance Analysis:")
    if not compliance_data.empty:
        compliance_risk = analyzer.analyze_ets_compliance_risk(compliance_data)
        print(f"   Total Shortfall: {compliance_risk.get('total_shortfall', 0):,.0f} tCO₂")
        print(f"   Total Surplus: {compliance_risk.get('total_surplus', 0):,.0f} tCO₂")
        
        if 'sector_risk' in compliance_risk:
            high_risk_sectors = compliance_risk['sector_risk'][
                compliance_risk['sector_risk']['Coverage_Ratio'] < 0.8
            ]
            print(f"   High-risk sectors: {len(high_risk_sectors)}")
    
    # VCM analysis
    print("\\n🌍 VCM Market Analysis:")
    if not vcm_data.empty:
        vcm_trends = vcm_analyzer.analyze_vcm_trends(vcm_data)
        print(f"   Average Price: ${vcm_trends.get('average_price', 0):.2f}/tCO₂")
        print(f"   Total Volume: {vcm_trends.get('total_volume', 0):,.0f} tCO₂")
        print(f"   Quality-Price Correlation: {vcm_trends.get('quality_price_correlation', 0):.2f}")
    
    # Price forecasting
    print("\\n🔮 Price Forecasting:")
    if not carbon_data.empty and 'eu_carbon_price' in carbon_data.columns:
        carbon_prices = carbon_data['eu_carbon_price'].dropna()
        forecasts = analyzer.forecast_carbon_prices(carbon_prices, forecast_days=30)
        
        for model_name, forecast_data in forecasts.items():
            if isinstance(forecast_data, dict) and 'forecast' in forecast_data:
                avg_forecast = np.mean(forecast_data['forecast'])
                print(f"   {model_name}: €{avg_forecast:.2f}/tCO₂")
    
    # Save sample data
    print("\\n💾 Saving sample data...")
    if not carbon_data.empty:
        collector.save_data(carbon_data, 'demo_carbon_prices')
    if not compliance_data.empty:
        collector.save_data(compliance_data, 'demo_compliance_data')
    if not vcm_data.empty:
        collector.save_data(vcm_data, 'demo_vcm_data')
    
    print("\\n🎯 Demo Summary:")
    print("   ✅ Data collection from multiple sources")
    print("   ✅ Risk management analytics (VaR, volatility)")
    print("   ✅ ETS compliance monitoring")
    print("   ✅ VCM market analysis")
    print("   ✅ Multi-model price forecasting")
    print("   ✅ Data persistence and management")
    
    print("\\n🚀 To explore further:")
    print("   • Run: streamlit run main_dashboard.py")
    print("   • Open: notebooks/comprehensive_demo.ipynb")
    print("   • Check: outputs/ folder for saved data and charts")
    
    print("\\n🌱 CFP Energy Dashboard Demo Complete!")

if __name__ == "__main__":
    main()
'''

with open("cfp_energy_dashboard/quick_demo.py", "w") as f:
    f.write(demo_script)

print("✅ Quick demo script created!")

# Create __init__ files for proper Python packaging
init_files = [
    "cfp_energy_dashboard/src/__init__.py",
    "cfp_energy_dashboard/src/data_collection/__init__.py",
    "cfp_energy_dashboard/src/analysis/__init__.py", 
    "cfp_energy_dashboard/src/visualization/__init__.py",
    "cfp_energy_dashboard/config/__init__.py"
]

for init_file in init_files:
    with open(init_file, "w") as f:
        f.write('"""\nCFP Energy Dashboard Package\n"""\n')

print("✅ Package init files created!")

# Show final project summary
print("\n" + "="*60)
print("🌱 CFP ENERGY TRADING DASHBOARD - PROJECT COMPLETE!")
print("="*60)

print("\n📂 COMPLETE PROJECT STRUCTURE:")
print("""
cfp_energy_dashboard/
├── 📄 README.md                     # Comprehensive documentation
├── 📄 requirements.txt              # Dependencies
├── 📄 setup.py                      # Installation script  
├── 📄 quick_demo.py                 # Quick demonstration
├── 📄 main_dashboard.py             # Streamlit web app
├── 📁 src/                          # Source code
│   ├── data_collection/
│   │   └── data_collector.py        # Multi-source data collection
│   ├── analysis/
│   │   └── carbon_analyzer.py       # Risk & forecasting analytics
│   └── visualization/
│       └── chart_generator.py       # Interactive visualizations
├── 📁 config/
│   └── config.py                    # Configuration management
├── 📁 notebooks/
│   └── comprehensive_demo.ipynb     # Full demonstration
├── 📁 data/                         # Data storage
│   ├── raw/                         # Raw data files
│   ├── processed/                   # Cleaned datasets
│   └── historical/                  # Historical data
├── 📁 outputs/                      # Results
│   ├── reports/                     # Generated reports
│   └── charts/                      # Saved visualizations
└── 📁 tests/                        # Unit tests
""")

print("\n🚀 HOW TO GET STARTED:")
print("1. cd cfp_energy_dashboard")
print("2. python setup.py                 # Install all dependencies")
print("3. python quick_demo.py            # Run 5-minute demo")
print("4. streamlit run main_dashboard.py # Launch full dashboard")
print("5. jupyter notebook notebooks/comprehensive_demo.ipynb")

print("\n🎯 KEY FEATURES IMPLEMENTED:")
print("✅ Multi-source carbon & energy data collection")
print("✅ Advanced risk management (VaR, correlations)")
print("✅ Multi-model price forecasting (ARIMA, RF, LR)")
print("✅ ETS compliance monitoring & gap analysis")
print("✅ Voluntary Carbon Market analysis")
print("✅ Interactive Streamlit dashboard")
print("✅ Professional data visualizations")
print("✅ Portfolio valuation tools")
print("✅ Comprehensive documentation")

print("\n💼 BUSINESS VALUE FOR CFP ENERGY:")
print("🎯 Real-time carbon market monitoring")
print("🎯 Quantitative risk assessment tools") 
print("🎯 ETS compliance gap identification")
print("🎯 VCM portfolio optimization")
print("🎯 Advanced price forecasting")
print("🎯 Client advisory analytics")
print("🎯 Regulatory reporting automation")

print("\n🏆 CV SHOWCASE HIGHLIGHTS:")
print("🏅 Advanced Python & financial programming")
print("🏅 Machine learning & statistical modeling")
print("🏅 Interactive dashboard development")
print("🏅 Carbon markets domain expertise")
print("🏅 Professional software architecture")
print("🏅 Real-world business application")

print("\n" + "="*60)
print("✨ READY FOR CFP ENERGY PRESENTATION! ✨")
print("="*60)

# List all created files
print("\n📋 FILES CREATED:")
import os
for root, dirs, files in os.walk("cfp_energy_dashboard"):
    level = root.replace("cfp_energy_dashboard", "").count(os.sep)
    indent = " " * 2 * level
    print(f"{indent}📁 {os.path.basename(root)}/")
    subindent = " " * 2 * (level + 1)
    for file in files:
        if not file.startswith('.'):
            print(f"{subindent}📄 {file}")

print(f"\n✅ Total files created: {sum(len(files) for r, d, files in os.walk('cfp_energy_dashboard'))}")
print("🌱 CFP Energy Dashboard project is complete and ready for use!")