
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
