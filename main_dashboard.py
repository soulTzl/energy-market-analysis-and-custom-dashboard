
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
