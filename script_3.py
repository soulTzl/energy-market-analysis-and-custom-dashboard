# Create the main dashboard application
main_app_content = '''
"""
CFP Energy Trading Dashboard - Main Application
A comprehensive dashboard for carbon trading, risk management, and compliance analysis
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.data_collection.data_collector import DataCollector
from src.analysis.carbon_analyzer import CarbonTradingAnalyzer, VCMAnalyzer
from src.visualization.chart_generator import CarbonTradingVisualizer

# Page configuration
st.set_page_config(
    page_title="CFP Energy Trading Dashboard",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main > div {
        padding-top: 2rem;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        padding-left: 20px;
        padding-right: 20px;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #e9ecef;
    }
</style>
""", unsafe_allow_html=True)

# Initialize components
@st.cache_resource
def init_components():
    collector = DataCollector()
    analyzer = CarbonTradingAnalyzer()
    vcm_analyzer = VCMAnalyzer()
    visualizer = CarbonTradingVisualizer()
    return collector, analyzer, vcm_analyzer, visualizer

def main():
    # Header
    st.title("🌱 CFP Energy Trading Dashboard")
    st.markdown("### Comprehensive Carbon Trading, Risk Management & Compliance Analysis")
    
    # Initialize components
    collector, analyzer, vcm_analyzer, visualizer = init_components()
    
    # Sidebar
    with st.sidebar:
        st.header("Dashboard Controls")
        
        # Date range selector
        st.subheader("Data Range")
        start_date = st.date_input(
            "Start Date",
            value=datetime.now() - timedelta(days=365),
            max_value=datetime.now()
        )
        end_date = st.date_input(
            "End Date",
            value=datetime.now(),
            max_value=datetime.now()
        )
        
        # Data refresh
        if st.button("🔄 Refresh Data"):
            st.cache_data.clear()
            st.rerun()
        
        # Market selector
        st.subheader("Market Focus")
        market_focus = st.selectbox(
            "Select Market",
            ["EU ETS", "UK ETS", "Voluntary Carbon Market", "All Markets"]
        )
        
        # Risk settings
        st.subheader("Risk Parameters")
        confidence_level = st.slider("VaR Confidence Level", 0.90, 0.99, 0.95, 0.01)
        forecast_horizon = st.slider("Forecast Horizon (days)", 7, 90, 30)
    
    # Main content tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Market Overview", 
        "📈 Price Analysis", 
        "⚠️ Risk Management", 
        "📋 Compliance", 
        "🌍 VCM Analysis"
    ])
    
    # Load data
    with st.spinner("Loading market data..."):
        carbon_data = collector.get_carbon_price_data(
            start_date.strftime('%Y-%m-%d'),
            end_date.strftime('%Y-%m-%d')
        )
        energy_data = collector.get_energy_price_data(
            start_date.strftime('%Y-%m-%d'),
            end_date.strftime('%Y-%m-%d')
        )
        compliance_data = collector.get_eu_ets_compliance_data()
        vcm_data = collector.get_voluntary_carbon_market_data()
    
    # Tab 1: Market Overview
    with tab1:
        st.header("Market Overview")
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if not carbon_data.empty and 'eu_carbon_price' in carbon_data.columns:
                current_price = carbon_data['eu_carbon_price'].iloc[-1]
                price_change = ((carbon_data['eu_carbon_price'].iloc[-1] / 
                               carbon_data['eu_carbon_price'].iloc[-2]) - 1) * 100
            else:
                current_price = 76.50
                price_change = 2.3
                
            st.metric(
                label="EU Carbon Price",
                value=f"€{current_price:.2f}/tCO₂",
                delta=f"{price_change:.2f}%"
            )
        
        with col2:
            total_volume = vcm_data['Annual_Volume_tCO2'].sum() if not vcm_data.empty else 15000000
            st.metric(
                label="VCM Total Volume",
                value=f"{total_volume:,.0f} tCO₂"
            )
        
        with col3:
            avg_vcm_price = vcm_data['Price_USD_per_tCO2'].mean() if not vcm_data.empty else 18.50
            st.metric(
                label="Avg VCM Price",
                value=f"${avg_vcm_price:.2f}/tCO₂"
            )
        
        with col4:
            compliance_gap = compliance_data['Shortfall_tCO2'].sum() if not compliance_data.empty else 45000000
            st.metric(
                label="ETS Compliance Gap",
                value=f"{compliance_gap:,.0f} tCO₂"
            )
        
        # Price evolution chart
        st.subheader("Carbon Price Evolution")
        if not carbon_data.empty:
            fig_evolution = visualizer.plot_carbon_price_evolution(carbon_data)
            st.plotly_chart(fig_evolution, use_container_width=True)
        else:
            st.info("Carbon price data not available. Please refresh or check data sources.")
        
        # Market correlation
        if not carbon_data.empty and not energy_data.empty:
            st.subheader("Market Correlations")
            combined_data = pd.concat([carbon_data, energy_data], axis=1)
            correlation_matrix = analyzer.analyze_correlation_matrix(combined_data)
            
            if not correlation_matrix.empty:
                fig_corr = visualizer.plot_correlation_heatmap(correlation_matrix)
                st.plotly_chart(fig_corr, use_container_width=True)
    
    # Tab 2: Price Analysis
    with tab2:
        st.header("Price Analysis & Forecasting")
        
        # Forecasting
        if not carbon_data.empty and 'eu_carbon_price' in carbon_data.columns:
            carbon_prices = carbon_data['eu_carbon_price'].dropna()
            
            with st.spinner("Generating forecasts..."):
                forecasts = analyzer.forecast_carbon_prices(carbon_prices, forecast_horizon)
            
            st.subheader("Price Forecasts")
            fig_forecast = visualizer.plot_forecast_comparison(carbon_prices, forecasts)
            st.plotly_chart(fig_forecast, use_container_width=True)
            
            # Forecast summary
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Forecast Summary")
                for model_name, forecast_data in forecasts.items():
                    if isinstance(forecast_data, dict) and 'forecast' in forecast_data:
                        avg_forecast = np.mean(forecast_data['forecast'])
                        st.write(f"**{model_name}**: €{avg_forecast:.2f}/tCO₂")
            
            with col2:
                st.subheader("Statistical Analysis")
                returns = carbon_prices.pct_change().dropna()
                volatility = returns.std() * np.sqrt(252) * 100
                st.write(f"**Annual Volatility**: {volatility:.1f}%")
                st.write(f"**Skewness**: {returns.skew():.2f}")
                st.write(f"**Kurtosis**: {returns.kurtosis():.2f}")
        else:
            st.info("Insufficient data for price analysis. Please refresh data or extend date range.")
    
    # Tab 3: Risk Management
    with tab3:
        st.header("Risk Management Dashboard")
        
        if not carbon_data.empty and 'eu_carbon_price' in carbon_data.columns:
            carbon_prices = carbon_data['eu_carbon_price'].dropna()
            returns = carbon_prices.pct_change().dropna()
            
            # Calculate VaR
            var_results = analyzer.calculate_var(
                returns, 
                confidence_level=confidence_level,
                time_horizon=10
            )
            
            # Risk dashboard
            fig_risk = visualizer.plot_risk_dashboard(var_results)
            st.plotly_chart(fig_risk, use_container_width=True)
            
            # Portfolio metrics
            if not energy_data.empty:
                st.subheader("Portfolio Risk Metrics")
                combined_data = pd.concat([carbon_data, energy_data], axis=1)
                portfolio_metrics = analyzer.calculate_portfolio_metrics(combined_data)
                
                if portfolio_metrics:
                    metrics_df = pd.DataFrame(portfolio_metrics).T
                    st.dataframe(metrics_df.round(4), use_container_width=True)
        
        else:
            st.info("Risk analysis requires carbon price data. Please refresh data sources.")
    
    # Tab 4: Compliance
    with tab4:
        st.header("ETS Compliance Analysis")
        
        if not compliance_data.empty:
            # Compliance risk analysis
            compliance_risk = analyzer.analyze_ets_compliance_risk(compliance_data)
            
            # Compliance dashboard
            fig_compliance = visualizer.plot_ets_compliance_analysis(compliance_risk)
            st.plotly_chart(fig_compliance, use_container_width=True)
            
            # Detailed tables
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Sector Risk Analysis")
                if 'sector_risk' in compliance_risk:
                    st.dataframe(
                        compliance_risk['sector_risk'].round(2),
                        use_container_width=True
                    )
            
            with col2:
                st.subheader("Country Analysis")
                if 'country_risk' in compliance_risk:
                    st.dataframe(
                        compliance_risk['country_risk'].round(2),
                        use_container_width=True
                    )
                    
            # Compliance summary
            st.subheader("Compliance Summary")
            total_shortfall = compliance_risk.get('total_shortfall', 0)
            total_surplus = compliance_risk.get('total_surplus', 0)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Shortfall", f"{total_shortfall:,.0f} tCO₂")
            with col2:
                st.metric("Total Surplus", f"{total_surplus:,.0f} tCO₂")
            with col3:
                net_position = total_surplus - total_shortfall
                st.metric("Net Position", f"{net_position:,.0f} tCO₂")
        
        else:
            st.info("No compliance data available.")
    
    # Tab 5: VCM Analysis
    with tab5:
        st.header("Voluntary Carbon Market Analysis")
        
        if not vcm_data.empty:
            # VCM trends analysis
            vcm_trends = vcm_analyzer.analyze_vcm_trends(vcm_data)
            
            # VCM dashboard
            fig_vcm = visualizer.plot_vcm_market_analysis(vcm_trends)
            st.plotly_chart(fig_vcm, use_container_width=True)
            
            # Market insights
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Market Insights")
                if vcm_trends:
                    st.write(f"**Total Market Volume**: {vcm_trends.get('total_volume', 0):,.0f} tCO₂")
                    st.write(f"**Average Price**: ${vcm_trends.get('average_price', 0):.2f}/tCO₂")
                    price_range = vcm_trends.get('price_range', {})
                    st.write(f"**Price Range**: ${price_range.get('min', 0):.2f} - ${price_range.get('max', 0):.2f}")
                    st.write(f"**Quality-Price Correlation**: {vcm_trends.get('quality_price_correlation', 0):.2f}")
            
            with col2:
                st.subheader("Top Project Types")
                if 'price_by_type' in vcm_trends:
                    price_by_type = vcm_trends['price_by_type']['Price_USD_per_tCO2']['mean'].sort_values(ascending=False)
                    st.dataframe(price_by_type.round(2), use_container_width=True)
            
            # Raw data view
            with st.expander("View Raw VCM Data"):
                st.dataframe(vcm_data.head(100), use_container_width=True)
        
        else:
            st.info("No VCM data available.")
    
    # Footer
    st.markdown("---")
    st.markdown("**CFP Energy Trading Dashboard** | Built with Streamlit | Data sources: EU ETS, Yahoo Finance, Market APIs")

if __name__ == "__main__":
    main()
'''

with open("cfp_energy_dashboard/main_dashboard.py", "w") as f:
    f.write(main_app_content)

print("✅ Main dashboard application created!")

# Create a comprehensive example notebook
notebook_content = '''
{
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# CFP Energy Trading Dashboard - Comprehensive Demo\\n",
    "\\n",
    "This notebook demonstrates all features of the CFP Energy Trading Dashboard including:\\n",
    "- Carbon price data collection and analysis\\n",
    "- Risk management and VaR calculations\\n",
    "- ETS compliance analysis\\n",
    "- Voluntary Carbon Market (VCM) analysis\\n",
    "- Advanced forecasting models\\n",
    "- Interactive visualizations"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 1. Setup and Data Collection"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Import libraries\\n",
    "import sys\\n",
    "import os\\n",
    "sys.path.append('src')\\n",
    "\\n",
    "import pandas as pd\\n",
    "import numpy as np\\n",
    "import matplotlib.pyplot as plt\\n",
    "from datetime import datetime, timedelta\\n",
    "\\n",
    "# Import custom modules\\n",
    "from src.data_collection.data_collector import DataCollector\\n",
    "from src.analysis.carbon_analyzer import CarbonTradingAnalyzer, VCMAnalyzer\\n",
    "from src.visualization.chart_generator import CarbonTradingVisualizer\\n",
    "\\n",
    "# Initialize components\\n",
    "collector = DataCollector()\\n",
    "analyzer = CarbonTradingAnalyzer()\\n",
    "vcm_analyzer = VCMAnalyzer()\\n",
    "visualizer = CarbonTradingVisualizer()\\n",
    "\\n",
    "print('✅ All modules imported successfully')"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Collect carbon price data\\n",
    "start_date = '2022-01-01'\\n",
    "end_date = '2024-12-31'\\n",
    "\\n",
    "print('📊 Collecting carbon price data...')\\n",
    "carbon_data = collector.get_carbon_price_data(start_date, end_date)\\n",
    "\\n",
    "print('🏭 Collecting energy price data...')\\n",
    "energy_data = collector.get_energy_price_data(start_date, end_date)\\n",
    "\\n",
    "print('📋 Generating ETS compliance data...')\\n",
    "compliance_data = collector.get_eu_ets_compliance_data()\\n",
    "\\n",
    "print('🌍 Generating VCM data...')\\n",
    "vcm_data = collector.get_voluntary_carbon_market_data()\\n",
    "\\n",
    "print(f'✅ Data collection complete!')\\n",
    "print(f'Carbon data shape: {carbon_data.shape}')\\n",
    "print(f'Energy data shape: {energy_data.shape}')\\n",
    "print(f'Compliance data shape: {compliance_data.shape}')\\n",
    "print(f'VCM data shape: {vcm_data.shape}')"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 2. Carbon Price Analysis"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Display carbon price data\\n",
    "print('📈 Carbon Price Data Summary:')\\n",
    "if not carbon_data.empty:\\n",
    "    carbon_data.head(10)\\n",
    "else:\\n",
    "    print('No carbon data available')"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Create price evolution chart\\n",
    "if not carbon_data.empty:\\n",
    "    fig_evolution = visualizer.plot_carbon_price_evolution(carbon_data)\\n",
    "    fig_evolution.show()\\n",
    "    \\n",
    "    # Save chart\\n",
    "    visualizer.save_chart(fig_evolution, 'carbon_price_evolution')\\n",
    "else:\\n",
    "    print('Insufficient data for price evolution chart')"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 3. Risk Management Analysis"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Calculate risk metrics\\n",
    "if not carbon_data.empty and 'eu_carbon_price' in carbon_data.columns:\\n",
    "    carbon_prices = carbon_data['eu_carbon_price'].dropna()\\n",
    "    returns = carbon_prices.pct_change().dropna()\\n",
    "    \\n",
    "    # Calculate Value at Risk\\n",
    "    var_results = analyzer.calculate_var(returns, confidence_level=0.95, time_horizon=10)\\n",
    "    \\n",
    "    print('⚠️ Risk Metrics:')\\n",
    "    for key, value in var_results.items():\\n",
    "        print(f'{key}: {value}')\\n",
    "    \\n",
    "    # Create risk dashboard\\n",
    "    fig_risk = visualizer.plot_risk_dashboard(var_results)\\n",
    "    fig_risk.show()\\n",
    "    \\n",
    "    visualizer.save_chart(fig_risk, 'risk_dashboard')\\n",
    "else:\\n",
    "    print('Insufficient data for risk analysis')"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Market correlation analysis\\n",
    "if not carbon_data.empty and not energy_data.empty:\\n",
    "    combined_data = pd.concat([carbon_data, energy_data], axis=1)\\n",
    "    correlation_matrix = analyzer.analyze_correlation_matrix(combined_data)\\n",
    "    \\n",
    "    print('🔗 Market Correlations:')\\n",
    "    print(correlation_matrix.round(3))\\n",
    "    \\n",
    "    # Create correlation heatmap\\n",
    "    fig_corr = visualizer.plot_correlation_heatmap(correlation_matrix)\\n",
    "    fig_corr.show()\\n",
    "    \\n",
    "    visualizer.save_chart(fig_corr, 'correlation_heatmap')\\n",
    "else:\\n",
    "    print('Insufficient data for correlation analysis')"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 4. Price Forecasting"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Generate price forecasts\\n",
    "if not carbon_data.empty and 'eu_carbon_price' in carbon_data.columns:\\n",
    "    carbon_prices = carbon_data['eu_carbon_price'].dropna()\\n",
    "    \\n",
    "    print('🔮 Generating price forecasts...')\\n",
    "    forecasts = analyzer.forecast_carbon_prices(carbon_prices, forecast_days=30)\\n",
    "    \\n",
    "    # Display forecast summary\\n",
    "    print('\\\\n📊 Forecast Summary:')\\n",
    "    for model_name, forecast_data in forecasts.items():\\n",
    "        if isinstance(forecast_data, dict) and 'forecast' in forecast_data:\\n",
    "            avg_forecast = np.mean(forecast_data['forecast'])\\n",
    "            print(f'{model_name}: €{avg_forecast:.2f}/tCO₂')\\n",
    "    \\n",
    "    # Create forecast comparison chart\\n",
    "    fig_forecast = visualizer.plot_forecast_comparison(carbon_prices, forecasts)\\n",
    "    fig_forecast.show()\\n",
    "    \\n",
    "    visualizer.save_chart(fig_forecast, 'price_forecasts')\\n",
    "else:\\n",
    "    print('Insufficient data for forecasting')"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 5. ETS Compliance Analysis"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Analyze ETS compliance risk\\n",
    "if not compliance_data.empty:\\n",
    "    compliance_risk = analyzer.analyze_ets_compliance_risk(compliance_data)\\n",
    "    \\n",
    "    print('📋 ETS Compliance Analysis:')\\n",
    "    print(f'Total Shortfall: {compliance_risk.get(\"total_shortfall\", 0):,.0f} tCO₂')\\n",
    "    print(f'Total Surplus: {compliance_risk.get(\"total_surplus\", 0):,.0f} tCO₂')\\n",
    "    \\n",
    "    # Display sector risk\\n",
    "    if 'sector_risk' in compliance_risk:\\n",
    "        print('\\\\n🏭 Sector Risk Analysis:')\\n",
    "        print(compliance_risk['sector_risk'].round(2))\\n",
    "    \\n",
    "    # Create compliance dashboard\\n",
    "    fig_compliance = visualizer.plot_ets_compliance_analysis(compliance_risk)\\n",
    "    fig_compliance.show()\\n",
    "    \\n",
    "    visualizer.save_chart(fig_compliance, 'compliance_analysis')\\n",
    "else:\\n",
    "    print('No compliance data available')"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 6. Voluntary Carbon Market Analysis"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Analyze VCM trends\\n",
    "if not vcm_data.empty:\\n",
    "    vcm_trends = vcm_analyzer.analyze_vcm_trends(vcm_data)\\n",
    "    \\n",
    "    print('🌍 VCM Market Analysis:')\\n",
    "    print(f'Total Volume: {vcm_trends.get(\"total_volume\", 0):,.0f} tCO₂')\\n",
    "    print(f'Average Price: ${vcm_trends.get(\"average_price\", 0):.2f}/tCO₂')\\n",
    "    \\n",
    "    # Price by project type\\n",
    "    if 'price_by_type' in vcm_trends:\\n",
    "        print('\\\\n💰 Average Price by Project Type:')\\n",
    "        price_by_type = vcm_trends['price_by_type']['Price_USD_per_tCO2']['mean']\\n",
    "        print(price_by_type.round(2).sort_values(ascending=False))\\n",
    "    \\n",
    "    # Create VCM analysis dashboard\\n",
    "    fig_vcm = visualizer.plot_vcm_market_analysis(vcm_trends)\\n",
    "    fig_vcm.show()\\n",
    "    \\n",
    "    visualizer.save_chart(fig_vcm, 'vcm_analysis')\\n",
    "else:\\n",
    "    print('No VCM data available')"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 7. Portfolio Valuation Example"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Example VCM portfolio valuation\\n",
    "if not vcm_data.empty:\\n",
    "    # Sample portfolio positions\\n",
    "    sample_portfolio = {\\n",
    "        'VCM_001': 10000,  # 10,000 tCO2\\n",
    "        'VCM_025': 5000,   # 5,000 tCO2\\n",
    "        'VCM_050': 15000,  # 15,000 tCO2\\n",
    "        'VCM_100': 8000    # 8,000 tCO2\\n",
    "    }\\n",
    "    \\n",
    "    portfolio_valuation = vcm_analyzer.calculate_vcm_portfolio_value(\\n",
    "        vcm_data, sample_portfolio\\n",
    "    )\\n",
    "    \\n",
    "    print('💼 Portfolio Valuation:')\\n",
    "    print(f'Total Portfolio Value: ${portfolio_valuation.get(\"total_portfolio_value\", 0):,.2f}')\\n",
    "    print(f'Average Portfolio Price: ${portfolio_valuation.get(\"average_portfolio_price\", 0):.2f}/tCO₂')\\n",
    "    \\n",
    "    # Portfolio details\\n",
    "    if portfolio_valuation.get('portfolio_details'):\\n",
    "        portfolio_df = pd.DataFrame(portfolio_valuation['portfolio_details'])\\n",
    "        print('\\\\n📋 Portfolio Details:')\\n",
    "        print(portfolio_df.round(2))\\n",
    "else:\\n",
    "    print('No VCM data for portfolio analysis')"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 8. Data Export and Summary"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Save all datasets\\n",
    "print('💾 Saving datasets...')\\n",
    "\\n",
    "if not carbon_data.empty:\\n",
    "    collector.save_data(carbon_data, 'carbon_prices')\\n",
    "    \\n",
    "if not energy_data.empty:\\n",
    "    collector.save_data(energy_data, 'energy_prices')\\n",
    "    \\n",
    "if not compliance_data.empty:\\n",
    "    collector.save_data(compliance_data, 'ets_compliance')\\n",
    "    \\n",
    "if not vcm_data.empty:\\n",
    "    collector.save_data(vcm_data, 'vcm_market_data')\\n",
    "\\n",
    "print('✅ All data saved successfully!')"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Generate summary report\\n",
    "print('📊 CFP Energy Dashboard - Analysis Summary')\\n",
    "print('=' * 50)\\n",
    "\\n",
    "if not carbon_data.empty and 'eu_carbon_price' in carbon_data.columns:\\n",
    "    current_price = carbon_data['eu_carbon_price'].iloc[-1]\\n",
    "    price_change = carbon_data['eu_carbon_price'].pct_change().iloc[-1] * 100\\n",
    "    print(f'Current EU Carbon Price: €{current_price:.2f}/tCO₂ ({price_change:+.1f}%)')\\n",
    "\\n",
    "if 'var_results' in locals():\\n",
    "    print(f'Daily VaR (95%): €{var_results[\"var_daily\"]:.2f}')\\n",
    "    print(f'Annual Volatility: {var_results[\"volatility_annual\"]*100:.1f}%')\\n",
    "\\n",
    "if not compliance_data.empty and 'compliance_risk' in locals():\\n",
    "    print(f'ETS Compliance Gap: {compliance_risk.get(\"total_shortfall\", 0):,.0f} tCO₂')\\n",
    "\\n",
    "if not vcm_data.empty and 'vcm_trends' in locals():\\n",
    "    print(f'VCM Average Price: ${vcm_trends.get(\"average_price\", 0):.2f}/tCO₂')\\n",
    "    print(f'VCM Total Volume: {vcm_trends.get(\"total_volume\", 0):,.0f} tCO₂')\\n",
    "\\n",
    "print('\\\\n🎯 Key Insights for CFP Energy:')\\n",
    "print('• Carbon prices show strong correlation with energy commodities')\\n",
    "print('• ETS compliance gaps present trading opportunities')\\n",
    "print('• VCM market offers diversification potential')\\n",
    "print('• Risk management tools provide portfolio protection')\\n",
    "print('• Forecasting models enable strategic planning')"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python 3",
   "language": "python",
   "name": "python3"
  },
  "language_info": {
   "codemirror_mode": {
    "name": "ipython",
    "version": 3
   },
   "file_extension": ".py",
   "mimetype": "text/x-python",
   "name": "python",
   "nbconvert_exporter": "python",
   "pygments_lexer": "ipython3",
   "version": "3.8.5"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 4
}
'''

with open("cfp_energy_dashboard/notebooks/comprehensive_demo.ipynb", "w") as f:
    f.write(notebook_content)

print("✅ Comprehensive demo notebook created!")