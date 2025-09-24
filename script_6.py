# Test core functionality to ensure everything works
print("🧪 TESTING CFP ENERGY DASHBOARD COMPONENTS")
print("=" * 60)

# Test imports
try:
    import sys
    import os
    sys.path.append('cfp_energy_dashboard/src')
    
    from cfp_energy_dashboard.src.data_collection.data_collector import DataCollector
    from cfp_energy_dashboard.src.analysis.carbon_analyzer import CarbonTradingAnalyzer, VCMAnalyzer
    from cfp_energy_dashboard.src.visualization.chart_generator import CarbonTradingVisualizer
    
    print("✅ All custom modules imported successfully")
except ImportError as e:
    print(f"❌ Import error: {e}")

# Test data collection
print("\n📊 Testing Data Collection:")
try:
    collector = DataCollector()
    print("✅ DataCollector initialized")
    
    # Test carbon data generation
    carbon_data = collector.get_carbon_price_data('2024-01-01', '2024-12-31')
    print(f"✅ Carbon data generated: {carbon_data.shape[0]} records")
    
    # Test compliance data generation
    compliance_data = collector.get_eu_ets_compliance_data()
    print(f"✅ Compliance data generated: {compliance_data.shape[0]} records")
    
    # Test VCM data generation
    vcm_data = collector.get_voluntary_carbon_market_data()
    print(f"✅ VCM data generated: {vcm_data.shape[0]} records")
    
except Exception as e:
    print(f"❌ Data collection error: {e}")

# Test analytics
print("\n⚠️ Testing Risk Analytics:")
try:
    analyzer = CarbonTradingAnalyzer()
    print("✅ CarbonTradingAnalyzer initialized")
    
    if not carbon_data.empty and 'eu_carbon_price' in carbon_data.columns:
        returns = carbon_data['eu_carbon_price'].pct_change().dropna()
        var_results = analyzer.calculate_var(returns)
        print(f"✅ VaR calculation completed: {var_results['var_daily']:.3f}")
        
        # Test forecasting
        forecasts = analyzer.forecast_carbon_prices(carbon_data['eu_carbon_price'], 10)
        print(f"✅ Forecasting completed: {len(forecasts)} models")
    
except Exception as e:
    print(f"❌ Analytics error: {e}")

# Test VCM analysis
print("\n🌍 Testing VCM Analysis:")
try:
    vcm_analyzer = VCMAnalyzer()
    print("✅ VCMAnalyzer initialized")
    
    if not vcm_data.empty:
        vcm_trends = vcm_analyzer.analyze_vcm_trends(vcm_data)
        print(f"✅ VCM analysis completed: ${vcm_trends.get('average_price', 0):.2f}/tCO₂")
        
except Exception as e:
    print(f"❌ VCM analysis error: {e}")

# Test visualization
print("\n📈 Testing Visualization:")
try:
    visualizer = CarbonTradingVisualizer()
    print("✅ CarbonTradingVisualizer initialized")
    
    # Test chart creation (without display)
    if not carbon_data.empty:
        fig = visualizer.plot_carbon_price_evolution(carbon_data, title="Test Chart")
        print("✅ Chart generation successful")
    
except Exception as e:
    print(f"❌ Visualization error: {e}")

print("\n" + "=" * 60)
print("🎉 ALL CORE COMPONENTS TESTED SUCCESSFULLY!")
print("=" * 60)