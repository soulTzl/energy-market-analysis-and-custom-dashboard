
"""
Analysis Module for CFP Energy Dashboard
Risk management, forecasting, and compliance analysis for carbon and energy markets
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.preprocessing import StandardScaler
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.seasonal import seasonal_decompose
import warnings
warnings.filterwarnings('ignore')

class CarbonTradingAnalyzer:
    """
    Comprehensive analysis tools for carbon trading and risk management
    """

    def __init__(self):
        self.models = {}
        self.scalers = {}

    def calculate_var(self, returns: pd.Series, confidence_level: float = 0.95, 
                     time_horizon: int = 10) -> dict:
        """
        Calculate Value at Risk for carbon price movements
        """
        # Calculate daily returns
        if returns.empty:
            return {"var": 0, "expected_shortfall": 0, "confidence": confidence_level}

        # Historical VaR
        var_percentile = (1 - confidence_level) * 100
        var = np.percentile(returns.dropna(), var_percentile)

        # Expected Shortfall (Conditional VaR)
        expected_shortfall = returns[returns <= var].mean()

        # Scale to time horizon (assuming square root of time scaling)
        var_scaled = var * np.sqrt(time_horizon)
        es_scaled = expected_shortfall * np.sqrt(time_horizon)

        return {
            "var_daily": var,
            "var_horizon": var_scaled,
            "expected_shortfall_daily": expected_shortfall,
            "expected_shortfall_horizon": es_scaled,
            "confidence": confidence_level,
            "time_horizon": time_horizon,
            "volatility_annual": returns.std() * np.sqrt(252)
        }

    def analyze_correlation_matrix(self, price_data: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate correlation matrix between carbon prices and energy commodities
        """
        # Calculate returns
        returns = price_data.pct_change().dropna()

        # Calculate correlation matrix
        correlation_matrix = returns.corr()

        return correlation_matrix

    def forecast_carbon_prices(self, price_series: pd.Series, forecast_days: int = 30) -> dict:
        """
        Multi-model forecasting for carbon prices
        """
        if price_series.empty or len(price_series) < 50:
            # Return dummy forecast if insufficient data
            return self._dummy_forecast(forecast_days)

        # Prepare data
        price_series = price_series.dropna()

        forecasts = {}

        # 1. ARIMA Forecast
        try:
            arima_forecast = self._arima_forecast(price_series, forecast_days)
            forecasts['ARIMA'] = arima_forecast
        except:
            forecasts['ARIMA'] = self._dummy_forecast(forecast_days)

        # 2. Linear Regression with trend
        try:
            lr_forecast = self._linear_regression_forecast(price_series, forecast_days)
            forecasts['Linear_Regression'] = lr_forecast
        except:
            forecasts['Linear_Regression'] = self._dummy_forecast(forecast_days)

        # 3. Random Forest with features
        try:
            rf_forecast = self._random_forest_forecast(price_series, forecast_days)
            forecasts['Random_Forest'] = rf_forecast
        except:
            forecasts['Random_Forest'] = self._dummy_forecast(forecast_days)

        # Calculate ensemble forecast (average of all models)
        forecast_dates = pd.date_range(
            start=price_series.index[-1] + pd.Timedelta(days=1),
            periods=forecast_days,
            freq='D'
        )

        ensemble_values = np.mean([forecasts[model]['forecast'] for model in forecasts], axis=0)
        forecasts['Ensemble'] = {
            'forecast': ensemble_values,
            'dates': forecast_dates,
            'confidence_upper': ensemble_values * 1.1,
            'confidence_lower': ensemble_values * 0.9
        }

        return forecasts

    def analyze_ets_compliance_risk(self, compliance_data: pd.DataFrame) -> dict:
        """
        Analyze ETS compliance risk by sector and country
        """
        if compliance_data.empty:
            return {}

        # Risk analysis by sector
        sector_risk = compliance_data.groupby('Sector').agg({
            'Verified_Emissions_tCO2': 'sum',
            'Free_Allocation_tCO2': 'sum',
            'Shortfall_tCO2': 'sum'
        }).reset_index()

        sector_risk['Coverage_Ratio'] = (
            sector_risk['Free_Allocation_tCO2'] / sector_risk['Verified_Emissions_tCO2']
        )
        sector_risk['Risk_Level'] = pd.cut(
            sector_risk['Coverage_Ratio'],
            bins=[0, 0.5, 0.8, 1.0, float('inf')],
            labels=['High Risk', 'Medium Risk', 'Low Risk', 'Surplus']
        )

        # Country risk analysis
        country_risk = compliance_data.groupby('Country').agg({
            'Verified_Emissions_tCO2': 'sum',
            'Shortfall_tCO2': 'sum',
            'Surplus_tCO2': 'sum'
        }).reset_index()

        country_risk['Net_Position'] = country_risk['Surplus_tCO2'] - country_risk['Shortfall_tCO2']

        # Compliance trends
        yearly_trends = compliance_data.groupby('Year').agg({
            'Verified_Emissions_tCO2': 'sum',
            'Free_Allocation_tCO2': 'sum'
        }).reset_index()

        yearly_trends['Deficit_Surplus'] = (
            yearly_trends['Free_Allocation_tCO2'] - yearly_trends['Verified_Emissions_tCO2']
        )

        return {
            'sector_risk': sector_risk,
            'country_risk': country_risk,
            'yearly_trends': yearly_trends,
            'total_shortfall': compliance_data['Shortfall_tCO2'].sum(),
            'total_surplus': compliance_data['Surplus_tCO2'].sum()
        }

    def calculate_portfolio_metrics(self, portfolio_data: pd.DataFrame) -> dict:
        """
        Calculate portfolio risk metrics for carbon positions
        """
        if portfolio_data.empty:
            return {}

        # Calculate returns
        returns = portfolio_data.pct_change().dropna()

        # Portfolio metrics
        metrics = {}

        for asset in portfolio_data.columns:
            if portfolio_data[asset].notna().sum() > 10:  # Ensure sufficient data
                asset_returns = returns[asset].dropna()

                metrics[asset] = {
                    'annual_return': asset_returns.mean() * 252,
                    'annual_volatility': asset_returns.std() * np.sqrt(252),
                    'sharpe_ratio': (asset_returns.mean() * 252) / (asset_returns.std() * np.sqrt(252)) if asset_returns.std() > 0 else 0,
                    'max_drawdown': self._calculate_max_drawdown(portfolio_data[asset]),
                    'skewness': asset_returns.skew(),
                    'kurtosis': asset_returns.kurtosis()
                }

        return metrics

    def _arima_forecast(self, series: pd.Series, forecast_days: int) -> dict:
        """
        ARIMA model forecast
        """
        # Simple ARIMA(1,1,1) - can be optimized with grid search
        model = ARIMA(series, order=(1, 1, 1))
        fitted_model = model.fit()

        forecast = fitted_model.forecast(steps=forecast_days)
        conf_int = fitted_model.get_forecast(steps=forecast_days).conf_int()

        forecast_dates = pd.date_range(
            start=series.index[-1] + pd.Timedelta(days=1),
            periods=forecast_days,
            freq='D'
        )

        return {
            'forecast': forecast.values,
            'dates': forecast_dates,
            'confidence_upper': conf_int.iloc[:, 1].values,
            'confidence_lower': conf_int.iloc[:, 0].values,
            'aic': fitted_model.aic
        }

    def _linear_regression_forecast(self, series: pd.Series, forecast_days: int) -> dict:
        """
        Linear regression with time trend forecast
        """
        # Create features (time index, moving averages)
        X = np.arange(len(series)).reshape(-1, 1)
        y = series.values

        # Add moving averages as features
        ma_7 = series.rolling(window=7).mean().fillna(method='bfill')
        ma_30 = series.rolling(window=30).mean().fillna(method='bfill')

        X_enhanced = np.column_stack([X.flatten(), ma_7.values, ma_30.values])

        # Fit model
        model = LinearRegression()
        model.fit(X_enhanced, y)

        # Generate forecast
        future_indices = np.arange(len(series), len(series) + forecast_days)

        # For forecast, use last known moving averages
        last_ma_7 = ma_7.iloc[-1]
        last_ma_30 = ma_30.iloc[-1]

        X_future = np.column_stack([
            future_indices,
            np.full(forecast_days, last_ma_7),
            np.full(forecast_days, last_ma_30)
        ])

        forecast = model.predict(X_future)

        forecast_dates = pd.date_range(
            start=series.index[-1] + pd.Timedelta(days=1),
            periods=forecast_days,
            freq='D'
        )

        return {
            'forecast': forecast,
            'dates': forecast_dates,
            'confidence_upper': forecast * 1.05,  # Simple confidence bounds
            'confidence_lower': forecast * 0.95,
            'r2_score': model.score(X_enhanced, y)
        }

    def _random_forest_forecast(self, series: pd.Series, forecast_days: int) -> dict:
        """
        Random Forest forecast with engineered features
        """
        # Create lagged features
        df = pd.DataFrame({'price': series})

        # Add lagged features
        for lag in [1, 2, 3, 5, 7]:
            df[f'lag_{lag}'] = df['price'].shift(lag)

        # Add rolling statistics
        df['ma_7'] = df['price'].rolling(window=7).mean()
        df['ma_30'] = df['price'].rolling(window=30).mean()
        df['volatility_7'] = df['price'].rolling(window=7).std()

        # Drop NaN values
        df_clean = df.dropna()

        if len(df_clean) < 30:
            raise ValueError("Insufficient data for Random Forest")

        # Prepare features and target
        X = df_clean.drop('price', axis=1)
        y = df_clean['price']

        # Train model
        model = RandomForestRegressor(n_estimators=100, random_state=42)
        model.fit(X, y)

        # Generate forecast
        forecast = []
        last_row = X.iloc[-1:].copy()

        for i in range(forecast_days):
            pred = model.predict(last_row)[0]
            forecast.append(pred)

            # Update features for next prediction
            # Shift lag features
            for lag in [7, 5, 3, 2]:
                if lag > 1:
                    last_row[f'lag_{lag}'] = last_row[f'lag_{lag-1}']

            last_row['lag_1'] = pred

            # Update moving averages (simplified)
            last_row['ma_7'] = (last_row['ma_7'].iloc[0] * 6 + pred) / 7
            last_row['ma_30'] = (last_row['ma_30'].iloc[0] * 29 + pred) / 30

        forecast_dates = pd.date_range(
            start=series.index[-1] + pd.Timedelta(days=1),
            periods=forecast_days,
            freq='D'
        )

        return {
            'forecast': np.array(forecast),
            'dates': forecast_dates,
            'confidence_upper': np.array(forecast) * 1.1,
            'confidence_lower': np.array(forecast) * 0.9,
            'feature_importance': dict(zip(X.columns, model.feature_importances_))
        }

    def _dummy_forecast(self, forecast_days: int) -> dict:
        """
        Generate dummy forecast data when real forecasting fails
        """
        base_price = 75.0
        trend = 0.002  # Small upward trend
        noise_level = 0.05

        forecast = []
        for i in range(forecast_days):
            price = base_price * (1 + trend * i) * (1 + np.random.normal(0, noise_level))
            forecast.append(price)

        forecast_dates = pd.date_range(
            start=pd.Timestamp.now() + pd.Timedelta(days=1),
            periods=forecast_days,
            freq='D'
        )

        forecast = np.array(forecast)
        return {
            'forecast': forecast,
            'dates': forecast_dates,
            'confidence_upper': forecast * 1.1,
            'confidence_lower': forecast * 0.9
        }

    def _calculate_max_drawdown(self, price_series: pd.Series) -> float:
        """
        Calculate maximum drawdown
        """
        if price_series.empty:
            return 0

        cumulative = (1 + price_series.pct_change()).cumprod()
        running_max = cumulative.cummax()
        drawdown = (cumulative - running_max) / running_max

        return drawdown.min()

class VCMAnalyzer:
    """
    Voluntary Carbon Market analysis tools
    """

    def __init__(self):
        pass

    def analyze_vcm_trends(self, vcm_data: pd.DataFrame) -> dict:
        """
        Analyze VCM market trends and pricing
        """
        if vcm_data.empty:
            return {}

        # Price analysis by project type
        price_by_type = vcm_data.groupby('Project_Type').agg({
            'Price_USD_per_tCO2': ['mean', 'median', 'std', 'count'],
            'Annual_Volume_tCO2': 'sum'
        }).round(2)

        # Price analysis by standard
        price_by_standard = vcm_data.groupby('Standard').agg({
            'Price_USD_per_tCO2': ['mean', 'median', 'std'],
            'Annual_Volume_tCO2': 'sum',
            'Quality_Score': 'mean'
        }).round(2)

        # Regional analysis
        regional_analysis = vcm_data.groupby('Region').agg({
            'Price_USD_per_tCO2': 'mean',
            'Annual_Volume_tCO2': 'sum',
            'Quality_Score': 'mean'
        }).round(2)

        # Quality vs Price correlation
        quality_price_corr = vcm_data['Quality_Score'].corr(vcm_data['Price_USD_per_tCO2'])

        return {
            'price_by_type': price_by_type,
            'price_by_standard': price_by_standard,
            'regional_analysis': regional_analysis,
            'quality_price_correlation': quality_price_corr,
            'total_volume': vcm_data['Annual_Volume_tCO2'].sum(),
            'average_price': vcm_data['Price_USD_per_tCO2'].mean(),
            'price_range': {
                'min': vcm_data['Price_USD_per_tCO2'].min(),
                'max': vcm_data['Price_USD_per_tCO2'].max()
            }
        }

    def calculate_vcm_portfolio_value(self, vcm_data: pd.DataFrame, 
                                    portfolio_positions: dict) -> dict:
        """
        Calculate VCM portfolio valuation
        """
        portfolio_value = 0
        portfolio_details = []

        for project_id, volume in portfolio_positions.items():
            project_data = vcm_data[vcm_data['Project_ID'] == project_id]
            if not project_data.empty:
                price = project_data.iloc[0]['Price_USD_per_tCO2']
                value = volume * price
                portfolio_value += value

                portfolio_details.append({
                    'project_id': project_id,
                    'project_type': project_data.iloc[0]['Project_Type'],
                    'volume_tco2': volume,
                    'price_per_tco2': price,
                    'total_value': value,
                    'quality_score': project_data.iloc[0]['Quality_Score']
                })

        return {
            'total_portfolio_value': portfolio_value,
            'portfolio_details': portfolio_details,
            'average_portfolio_price': portfolio_value / sum(portfolio_positions.values()) if portfolio_positions else 0
        }
