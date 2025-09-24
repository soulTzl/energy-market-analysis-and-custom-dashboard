** PLEASE USE PYTHON 3.8 OTHER VERSIONS MAY NOT HAVE THE NECESSARY FUNCTIONS OR FEATURES CRUCIAL PARTS OF THIS CODE. PYTHON 3.12.0 OF THIS PROJECT IS IN WORKS. THIS PROJECT ALSO USES JUPYTER NOTEBOOKS TO EXPLORE ANALYSES. ** 

A comprehensive Python-based dashboard for carbon trading, risk management, and compliance analysis in the energy sector. Built specifically to showcase advanced analytics capabilities for business operations.

Project Overview

This project demonstrates expertise in:
- **Carbon Market Analysis**: EU ETS, UK ETS, and Voluntary Carbon Markets
- **Risk Management**: VaR calculations, correlation analysis, portfolio optimization
- **Compliance Monitoring**: ETS compliance tracking and gap analysis
- **Price Forecasting**: Multi-model approach using ARIMA, ML, and statistical models
- **Data Visualization**: Interactive dashboards and advanced charting
- **Financial Modeling**: Quantitative analysis for energy and carbon markets

Business Alignment 

This dashboard directly addresses CFP Energy's core business areas:

**Carbon Trading & ETS Compliance**
- Real-time carbon price monitoring and analysis
- EU ETS and UK ETS compliance risk assessment
- Sector-wise allocation and shortfall analysis
- Cross-market correlation studies

**Risk Management**
- Value at Risk (VaR) calculations for carbon positions
- Portfolio risk metrics and volatility analysis
- Market correlation analysis across energy commodities
- Stress testing and scenario analysis

**Voluntary Carbon Market (VCM)**
- VCM project analysis and pricing models
- Quality scoring and standard comparison
- Regional market analysis and trends
- Portfolio valuation tools

**Energy Transition Analytics**
- Energy commodity price correlations
- Renewable energy market analysis
- Carbon intensity modeling
- Transition pathway analysis

Key Features

**Data Collection & Management**
- Multi-source data integration (Yahoo Finance, EU Registry, Market APIs)
- Real-time and historical data processing
- Automated data validation and cleaning
- Robust error handling and fallback mechanisms

**Advanced Analytics**
- **Price Forecasting**: ARIMA, Random Forest, and Linear Regression models
- **Risk Metrics**: VaR, Expected Shortfall, volatility modeling
- **Correlation Analysis**: Cross-market relationship analysis
- **Compliance Analytics**: ETS gap analysis and sector risk assessment

**Interactive Visualizations**
- Real-time carbon price evolution charts
- Risk management dashboards
- Compliance heat maps and sector analysis
- VCM market trend analysis
- Correlation matrices and scatter plots

**Performance & Scalability**
- Optimized data processing with pandas/numpy
- Caching mechanisms for improved performance
- Modular architecture for easy extension
- Professional code structure and documentation

Technical Stack

### **Core Technologies**
- **Python 3.8+**: Primary programming language
- **Pandas/NumPy**: Data manipulation and analysis
- **Scikit-learn**: Machine learning models
- **Statsmodels**: Time series analysis and econometrics

### **Visualization & UI**
- **Plotly**: Interactive charts and dashboards
- **Streamlit**: Web-based dashboard interface
- **Matplotlib/Seaborn**: Static visualizations
- **Jupyter Notebooks**: Analysis and prototyping

### **Data Sources**
- **Yahoo Finance API**: Carbon credits and energy commodities
- **EU ETS Registry**: Compliance and allocation data
- **Trading Economics**: Carbon price indices
- **Custom synthetic data**: Realistic market scenarios

### **Financial Libraries**
- **QuantLib**: Quantitative finance calculations
- **yfinance**: Market data retrieval
- **TA-Lib**: Technical analysis indicators

Project Structure

```
cfp_energy_dashboard/
├── src/
│   ├── data_collection/
│   │   └── data_collector.py       # Multi-source data collection
│   ├── analysis/
│   │   └── carbon_analyzer.py      # Risk and forecasting analytics
│   └── visualization/
│       └── chart_generator.py      # Interactive chart generation
├── config/
│   └── config.py                   # Configuration settings
├── data/
│   ├── raw/                        # Raw data files
│   ├── processed/                  # Cleaned data
│   └── historical/                 # Historical datasets
├── notebooks/
│   └── comprehensive_demo.ipynb    # Full feature demonstration
├── outputs/
│   ├── reports/                    # Generated reports
│   └── charts/                     # Saved visualizations
├── tests/                          # Unit tests
├── main_dashboard.py               # Streamlit web application
├── requirements.txt                # Dependencies
└── README.md                       # This file
```

Quick Start

### 1. **Installation**
```bash
# Clone the repository
git clone [repository-url]
cd cfp_energy_dashboard

# Install dependencies
pip install -r requirements.txt

# For TA-Lib (technical analysis library)
# On Windows: Download from https://www.lfd.uci.edu/~gohlke/pythonlibs/
# On Linux/Mac: 
sudo apt-get install libta-lib-dev  # Ubuntu
brew install ta-lib                 # macOS
```

### 2. **Run the Dashboard**
```bash
# Launch the interactive web dashboard
streamlit run main_dashboard.py

# The dashboard will open in your browser at http://localhost:8501
```

### 3. **Explore the Jupyter Notebook**
```bash
# Open the comprehensive demo notebook
jupyter notebook notebooks/comprehensive_demo.ipynb

# Follow the step-by-step analysis
```

Dashboard Features

### **Market Overview Tab**
- Current carbon prices and market metrics
- Price evolution charts with volume analysis
- Market correlation heatmaps
- Key performance indicators

### **Price Analysis Tab**
- Multi-model price forecasting (ARIMA, RF, Linear Regression)
- Statistical analysis and volatility metrics
- Forecast confidence intervals
- Model performance comparisons

### **Risk Management Tab**
- Value at Risk (VaR) calculations
- Expected Shortfall analysis
- Portfolio risk metrics
- Volatility dashboards
- Risk scenario analysis

### **Compliance Tab**
- ETS sector risk analysis
- Country-wise compliance status
- Allocation vs emissions tracking
- Compliance gap identification
- Regulatory deadline monitoring

### **VCM Analysis Tab**
- Voluntary carbon market trends
- Project type and standard analysis
- Regional price comparisons
- Quality score correlations
- Portfolio valuation tools

Business Impact & Applications

### **For CFP Energy's Trading Desk**
- Real-time market monitoring and price alerts
- Quantitative risk assessment for carbon positions
- Cross-commodity arbitrage opportunities
- Compliance cost optimization

### **For Risk Management**
- Portfolio VaR and stress testing
- Correlation-based hedging strategies
- Market volatility forecasting
- Credit risk assessment for counterparties

### **For Client Advisory**
- Market outlook and price forecasting
- Compliance strategy development
- VCM project evaluation and selection
- Carbon accounting and reporting

### **For Strategic Planning**
- Market trend identification
- Regulatory impact assessment
- Investment opportunity analysis
- Business development insights

Advanced Features

### **Forecasting Models**
```python
# Multi-model ensemble forecasting
forecasts = analyzer.forecast_carbon_prices(
    price_series=carbon_prices,
    forecast_days=30
)

# Models included:
# - ARIMA: Time series analysis
# - Random Forest: Machine learning with engineered features
# - Linear Regression: Trend-based forecasting
# - Ensemble: Combined model predictions
```

### **Risk Analytics**
```python
# Comprehensive risk metrics
var_results = analyzer.calculate_var(
    returns=price_returns,
    confidence_level=0.95,
    time_horizon=10
)

# Metrics calculated:
# - Historical VaR and Expected Shortfall
# - Volatility scaling and annualization
# - Portfolio correlation analysis
# - Maximum drawdown calculation
```

### **Compliance Monitoring**
```python
# ETS compliance risk analysis
compliance_risk = analyzer.analyze_ets_compliance_risk(
    compliance_data=ets_data
)

# Analysis includes:
# - Sector-wise allocation coverage
# - Country-level deficit/surplus
# - Compliance trend analysis
# - Risk level categorization
```

Sample Results

### **Carbon Price Analysis**
- Current EU ETS price: €76.50/tCO₂ (+2.3%)
- Annual volatility: 28.5%
- 30-day VaR (95%): -€4.20/tCO₂
- Forecast range: €72-85/tCO₂ (next 30 days)

### **Market Correlations**
- Carbon vs Natural Gas: 0.65
- Carbon vs Crude Oil: 0.42
- Carbon vs Power ETF: 0.58
- Carbon vs Clean Energy: 0.71

### **VCM Market Insights**
- Average VCM price: $18.50/tCO₂
- Total market volume: 15M tCO₂
- Price range: $8-45/tCO₂
- Quality-price correlation: 0.73

CV Highlights

This project demonstrates:

### **Technical Expertise**
- ✅ Advanced Python programming and financial modeling
- ✅ Machine learning and statistical analysis
- ✅ Data engineering and API integration
- ✅ Interactive dashboard development
- ✅ Professional code architecture and documentation

### **Financial Knowledge**
- ✅ Carbon markets and emissions trading systems
- ✅ Risk management and portfolio theory
- ✅ Derivatives pricing and valuation
- ✅ Regulatory compliance and reporting
- ✅ Energy commodity markets

### **Business Acumen**
- ✅ Understanding of CFP Energy's business model
- ✅ Practical application to real trading challenges
- ✅ Client-focused analytics and reporting
- ✅ Strategic thinking and market analysis
- ✅ Problem-solving and innovation

Customization & Extension

### **Adding New Data Sources**
```python
# Extend the DataCollector class
class CustomDataCollector(DataCollector):
    def get_new_market_data(self):
        # Add your data source
        pass
```

### **Creating Custom Analytics**
```python
# Extend the analyzer classes
class CustomAnalyzer(CarbonTradingAnalyzer):
    def custom_risk_metric(self):
        # Add your analysis
        pass
```

### **Adding New Visualizations**
```python
# Extend the visualizer class
class CustomVisualizer(CarbonTradingVisualizer):
    def create_custom_chart(self):
        # Add your visualization
        pass
```

Testing & Validation

```bash
# Run unit tests
python -m pytest tests/

# Run specific test modules
python -m pytest tests/test_data_collection.py
python -m pytest tests/test_analysis.py
python -m pytest tests/test_visualization.py
```

 Contact & Support

**Project Contact**: Soul Touzel
**Email**: soultouzel@outlook.com
**LinkedIn**: https://www.linkedin.com/in/soul-touzel-ba2837352/

License

This project is created as a portfolio demonstration.
Please contact for commercial usage rights.

---


*Demonstrating expertise in carbon trading analytics, risk management, and financial modeling*
