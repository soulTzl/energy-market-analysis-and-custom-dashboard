# Create the main configuration file
config_content = '''
"""
CFP Energy Dashboard Configuration
Configuration settings for data sources, APIs, and dashboard settings
"""

import os
from datetime import datetime, timedelta

# Data Sources Configuration
DATA_SOURCES = {
    "EU_ETS": {
        "name": "EU Emissions Trading System",
        "url": "https://www.eea.europa.eu/data-and-maps/data/european-union-emissions-trading-scheme-17",
        "api_endpoint": None,
        "data_format": "CSV",
        "update_frequency": "daily",
        "historical_start": "2005-01-01"
    },
    "CARBON_PRICES": {
        "name": "Carbon Price Data",
        "providers": {
            "yahoo_finance": "CO21-USD",  # Carbon credits on Yahoo Finance
            "trading_economics": "https://api.tradingeconomics.com/markets/commodities",
            "eex_group": "https://www.eex.com/en/market-data"
        }
    },
    "ENERGY_PRICES": {
        "name": "Energy Market Data",
        "symbols": {
            "natural_gas": "NG=F",
            "crude_oil": "CL=F", 
            "electricity": "Various regional"
        }
    },
    "VCM_DATA": {
        "name": "Voluntary Carbon Market Data",
        "source": "Market indices and reports"
    }
}

# Dashboard Configuration
DASHBOARD_CONFIG = {
    "title": "CFP Energy Trading & Risk Management Dashboard",
    "theme": "plotly_white",
    "update_interval": 300,  # seconds
    "cache_timeout": 3600,   # seconds
    "default_currency": "EUR"
}

# Analysis Parameters
ANALYSIS_CONFIG = {
    "risk_models": {
        "var_confidence": 0.95,
        "var_time_horizon": 10,  # days
        "correlation_window": 252,  # trading days
        "volatility_window": 30
    },
    "forecasting": {
        "forecast_horizon": 90,  # days
        "models": ["ARIMA", "Linear Regression", "Random Forest"],
        "validation_split": 0.2
    },
    "compliance": {
        "ets_phases": {
            "phase_4": {"start": "2021-01-01", "end": "2030-12-31"},
            "phase_5": {"start": "2031-01-01", "end": "2040-12-31"}
        },
        "reporting_deadlines": {
            "annual_emissions": "03-31",
            "allowance_surrender": "04-30"
        }
    }
}

# File Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)

PATHS = {
    "data_raw": os.path.join(PROJECT_ROOT, "data", "raw"),
    "data_processed": os.path.join(PROJECT_ROOT, "data", "processed"),
    "data_historical": os.path.join(PROJECT_ROOT, "data", "historical"),
    "outputs": os.path.join(PROJECT_ROOT, "outputs"),
    "reports": os.path.join(PROJECT_ROOT, "outputs", "reports"),
    "charts": os.path.join(PROJECT_ROOT, "outputs", "charts")
}

# Logging Configuration
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": os.path.join(PROJECT_ROOT, "cfp_energy_dashboard.log")
}
'''

with open("cfp_energy_dashboard/config/config.py", "w") as f:
    f.write(config_content)

print("✅ Configuration file created!")

# Create data collection module for carbon and energy markets
data_collector_content = '''
"""
Data Collection Module for CFP Energy Dashboard
Handles data collection from various carbon and energy market sources
"""

import pandas as pd
import numpy as np
import requests
import yfinance as yf
from datetime import datetime, timedelta
import time
import logging
from typing import Dict, List, Optional, Tuple
import warnings
warnings.filterwarnings('ignore')

class DataCollector:
    """
    Comprehensive data collection class for carbon and energy markets
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'CFP-Energy-Dashboard/1.0'
        })
        
        # EU ETS carbon symbols and related instruments
        self.carbon_symbols = {
            'eu_carbon': 'CO21-USD',  # EU Carbon Credits
            'carbon_futures': 'CO21=F'
        }
        
        # Energy symbols
        self.energy_symbols = {
            'natural_gas': 'NG=F',
            'crude_oil': 'CL=F',
            'heating_oil': 'HO=F',
            'gasoline': 'RB=F'
        }
        
        # Power and electricity ETFs/indices
        self.power_symbols = {
            'renewable_energy_etf': 'ICLN',
            'clean_energy_etf': 'QCLN',
            'utilities_etf': 'XLU'
        }

    def get_carbon_price_data(self, start_date: str = None, end_date: str = None) -> pd.DataFrame:
        """
        Fetch historical carbon price data from multiple sources
        """
        if not start_date:
            start_date = (datetime.now() - timedelta(days=365*2)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
            
        carbon_data = {}
        
        # Fetch carbon credit data
        try:
            for name, symbol in self.carbon_symbols.items():
                try:
                    ticker = yf.Ticker(symbol)
                    data = ticker.history(start=start_date, end=end_date)
                    if not data.empty:
                        carbon_data[f'{name}_price'] = data['Close']
                        carbon_data[f'{name}_volume'] = data['Volume']
                except Exception as e:
                    logging.warning(f"Could not fetch data for {symbol}: {e}")
                    # Generate synthetic data for demonstration
                    dates = pd.date_range(start=start_date, end=end_date, freq='D')
                    synthetic_price = self._generate_synthetic_carbon_prices(len(dates))
                    carbon_data[f'{name}_price'] = pd.Series(synthetic_price, index=dates)
                    
        except Exception as e:
            logging.error(f"Error fetching carbon data: {e}")
            # Generate synthetic data as fallback
            dates = pd.date_range(start=start_date, end=end_date, freq='D')
            synthetic_price = self._generate_synthetic_carbon_prices(len(dates))
            carbon_data['eu_carbon_price'] = pd.Series(synthetic_price, index=dates)
        
        if carbon_data:
            df = pd.DataFrame(carbon_data)
            df.index.name = 'Date'
            return df
        else:
            # Return empty DataFrame with proper structure
            return pd.DataFrame()

    def get_energy_price_data(self, start_date: str = None, end_date: str = None) -> pd.DataFrame:
        """
        Fetch energy commodity prices
        """
        if not start_date:
            start_date = (datetime.now() - timedelta(days=365*2)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
            
        energy_data = {}
        
        for name, symbol in self.energy_symbols.items():
            try:
                ticker = yf.Ticker(symbol)
                data = ticker.history(start=start_date, end=end_date)
                if not data.empty:
                    energy_data[f'{name}_price'] = data['Close']
                    energy_data[f'{name}_volume'] = data['Volume']
            except Exception as e:
                logging.warning(f"Could not fetch {name} data: {e}")
                
        # Add power/electricity related data
        for name, symbol in self.power_symbols.items():
            try:
                ticker = yf.Ticker(symbol)
                data = ticker.history(start=start_date, end=end_date)
                if not data.empty:
                    energy_data[f'{name}_price'] = data['Close']
            except Exception as e:
                logging.warning(f"Could not fetch {name} data: {e}")
        
        if energy_data:
            df = pd.DataFrame(energy_data)
            df.index.name = 'Date'
            return df
        else:
            return pd.DataFrame()

    def get_eu_ets_compliance_data(self) -> pd.DataFrame:
        """
        Generate EU ETS compliance and allocation data
        """
        # Since real EU ETS data requires specific API access, we'll create realistic synthetic data
        # based on actual EU ETS statistics and trends
        
        sectors = [
            'Power Generation', 'Iron & Steel', 'Cement', 'Refining', 
            'Chemicals', 'Aviation', 'Shipping', 'Paper & Pulp'
        ]
        
        countries = [
            'Germany', 'Poland', 'Italy', 'France', 'Spain', 
            'Netherlands', 'Czech Republic', 'Belgium'
        ]
        
        # Generate compliance data for recent years
        years = list(range(2020, 2025))
        data = []
        
        for year in years:
            for country in countries:
                for sector in sectors:
                    # Generate realistic emissions based on sector characteristics
                    base_emissions = self._get_sector_base_emissions(sector)
                    yearly_variation = np.random.normal(0, 0.1)
                    emissions = base_emissions * (1 + yearly_variation) * np.random.uniform(0.8, 1.2)
                    
                    # Calculate free allocations (typically 50-90% of historical emissions)
                    free_allocation = emissions * np.random.uniform(0.5, 0.9)
                    
                    # Calculate shortfall/surplus
                    shortfall = max(0, emissions - free_allocation)
                    surplus = max(0, free_allocation - emissions)
                    
                    data.append({
                        'Year': year,
                        'Country': country,
                        'Sector': sector,
                        'Verified_Emissions_tCO2': round(emissions),
                        'Free_Allocation_tCO2': round(free_allocation),
                        'Shortfall_tCO2': round(shortfall),
                        'Surplus_tCO2': round(surplus),
                        'Compliance_Status': 'Compliant' if shortfall <= free_allocation else 'Deficit'
                    })
        
        return pd.DataFrame(data)

    def get_voluntary_carbon_market_data(self) -> pd.DataFrame:
        """
        Generate voluntary carbon market project data
        """
        project_types = [
            'Forestry and Land Use', 'Renewable Energy', 'Energy Efficiency',
            'Methane Capture', 'Industrial Processes', 'Transportation',
            'Waste Management', 'Agriculture'
        ]
        
        standards = ['VCS', 'Gold Standard', 'CAR', 'ACR', 'Plan Vivo']
        regions = ['Global', 'Asia-Pacific', 'Americas', 'Europe', 'Africa']
        
        # Generate VCM project data
        data = []
        for i in range(500):  # 500 projects
            project_type = np.random.choice(project_types)
            standard = np.random.choice(standards)
            region = np.random.choice(regions)
            
            # Generate realistic pricing based on project type and standard
            base_price = self._get_vcm_base_price(project_type, standard)
            price_variation = np.random.normal(0, 0.2)
            price_per_tco2 = max(1, base_price * (1 + price_variation))
            
            annual_volume = np.random.lognormal(8, 1.5)  # Log-normal distribution for volumes
            
            data.append({
                'Project_ID': f'VCM_{i+1:03d}',
                'Project_Type': project_type,
                'Standard': standard,
                'Region': region,
                'Price_USD_per_tCO2': round(price_per_tco2, 2),
                'Annual_Volume_tCO2': round(annual_volume),
                'Vintage_Year': np.random.randint(2018, 2025),
                'Quality_Score': np.random.uniform(6, 10)
            })
            
        return pd.DataFrame(data)

    def _generate_synthetic_carbon_prices(self, length: int, start_price: float = 75.0) -> List[float]:
        """
        Generate realistic synthetic carbon price data using geometric Brownian motion
        """
        dt = 1/252  # Daily time step
        mu = 0.05   # Drift (5% annual)
        sigma = 0.25  # Volatility (25% annual)
        
        prices = [start_price]
        for i in range(1, length):
            dW = np.random.normal(0, np.sqrt(dt))
            price = prices[-1] * np.exp((mu - 0.5 * sigma**2) * dt + sigma * dW)
            prices.append(price)
            
        return prices

    def _get_sector_base_emissions(self, sector: str) -> float:
        """
        Get base emissions for different sectors (in million tCO2)
        """
        sector_emissions = {
            'Power Generation': 50,
            'Iron & Steel': 30,
            'Cement': 25,
            'Refining': 20,
            'Chemicals': 15,
            'Aviation': 10,
            'Shipping': 8,
            'Paper & Pulp': 5
        }
        return sector_emissions.get(sector, 10)

    def _get_vcm_base_price(self, project_type: str, standard: str) -> float:
        """
        Get base VCM prices based on project type and standard
        """
        project_multipliers = {
            'Forestry and Land Use': 8,
            'Renewable Energy': 12,
            'Energy Efficiency': 10,
            'Methane Capture': 15,
            'Industrial Processes': 18,
            'Transportation': 25,
            'Waste Management': 14,
            'Agriculture': 20
        }
        
        standard_multipliers = {
            'VCS': 1.0,
            'Gold Standard': 1.3,
            'CAR': 1.1,
            'ACR': 1.0,
            'Plan Vivo': 1.4
        }
        
        base = project_multipliers.get(project_type, 10)
        multiplier = standard_multipliers.get(standard, 1.0)
        
        return base * multiplier

    def save_data(self, data: pd.DataFrame, filename: str, path: str = "data/processed/"):
        """
        Save data to CSV and pickle formats
        """
        import os
        os.makedirs(path, exist_ok=True)
        
        # Save as CSV
        csv_path = os.path.join(path, f"{filename}.csv")
        data.to_csv(csv_path)
        
        # Save as pickle for faster loading
        pickle_path = os.path.join(path, f"{filename}.pkl")
        data.to_pickle(pickle_path)
        
        print(f"✅ Data saved: {csv_path}")
        return csv_path
'''

with open("cfp_energy_dashboard/src/data_collection/data_collector.py", "w") as f:
    f.write(data_collector_content)

print("✅ Data collector module created!")