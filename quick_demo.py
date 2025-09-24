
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
    print("\n📊 Collecting sample data...")
    start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
    end_date = datetime.now().strftime('%Y-%m-%d')

    carbon_data = collector.get_carbon_price_data(start_date, end_date)
    compliance_data = collector.get_eu_ets_compliance_data()
    vcm_data = collector.get_voluntary_carbon_market_data()

    print(f"✅ Carbon data: {carbon_data.shape[0]} records")
    print(f"✅ Compliance data: {compliance_data.shape[0]} records")  
    print(f"✅ VCM data: {vcm_data.shape[0]} records")

    # Perform analysis
    print("\n⚠️ Risk Analysis:")
    if not carbon_data.empty and 'eu_carbon_price' in carbon_data.columns:
        carbon_prices = carbon_data['eu_carbon_price'].dropna()
        returns = carbon_prices.pct_change().dropna()

        var_results = analyzer.calculate_var(returns, confidence_level=0.95)

        print(f"   Daily VaR (95%): €{var_results['var_daily']:.2f}")
        print(f"   Annual Volatility: {var_results['volatility_annual']*100:.1f}%")
        print(f"   Expected Shortfall: €{var_results['expected_shortfall_daily']:.2f}")

    # Compliance analysis
    print("\n📋 Compliance Analysis:")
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
    print("\n🌍 VCM Market Analysis:")
    if not vcm_data.empty:
        vcm_trends = vcm_analyzer.analyze_vcm_trends(vcm_data)
        print(f"   Average Price: ${vcm_trends.get('average_price', 0):.2f}/tCO₂")
        print(f"   Total Volume: {vcm_trends.get('total_volume', 0):,.0f} tCO₂")
        print(f"   Quality-Price Correlation: {vcm_trends.get('quality_price_correlation', 0):.2f}")

    # Price forecasting
    print("\n🔮 Price Forecasting:")
    if not carbon_data.empty and 'eu_carbon_price' in carbon_data.columns:
        carbon_prices = carbon_data['eu_carbon_price'].dropna()
        forecasts = analyzer.forecast_carbon_prices(carbon_prices, forecast_days=30)

        for model_name, forecast_data in forecasts.items():
            if isinstance(forecast_data, dict) and 'forecast' in forecast_data:
                avg_forecast = np.mean(forecast_data['forecast'])
                print(f"   {model_name}: €{avg_forecast:.2f}/tCO₂")

    # Save sample data
    print("\n💾 Saving sample data...")
    if not carbon_data.empty:
        collector.save_data(carbon_data, 'demo_carbon_prices')
    if not compliance_data.empty:
        collector.save_data(compliance_data, 'demo_compliance_data')
    if not vcm_data.empty:
        collector.save_data(vcm_data, 'demo_vcm_data')

    print("\n🎯 Demo Summary:")
    print("   ✅ Data collection from multiple sources")
    print("   ✅ Risk management analytics (VaR, volatility)")
    print("   ✅ ETS compliance monitoring")
    print("   ✅ VCM market analysis")
    print("   ✅ Multi-model price forecasting")
    print("   ✅ Data persistence and management")

    print("\n🚀 To explore further:")
    print("   • Run: streamlit run main_dashboard.py")
    print("   • Open: notebooks/comprehensive_demo.ipynb")
    print("   • Check: outputs/ folder for saved data and charts")

    print("\n🌱 CFP Energy Dashboard Demo Complete!")

if __name__ == "__main__":
    main()
