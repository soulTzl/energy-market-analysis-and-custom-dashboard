
"""
Visualization Module for CFP Energy Dashboard
Advanced charts and plots for carbon trading and risk management
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class CarbonTradingVisualizer:
    """
    Comprehensive visualization tools for carbon trading analysis
    """

    def __init__(self, style='plotly_white'):
        self.style = style
        plt.style.use('seaborn-v0_8' if 'seaborn' in plt.style.available else 'default')

    def plot_carbon_price_evolution(self, price_data: pd.DataFrame, 
                                  title: str = "Carbon Price Evolution") -> go.Figure:
        """
        Create interactive carbon price evolution chart
        """
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Price Evolution', 'Volume'),
            vertical_spacing=0.1,
            row_heights=[0.7, 0.3]
        )

        # Price chart
        for col in price_data.columns:
            if 'price' in col.lower() and price_data[col].notna().sum() > 0:
                fig.add_trace(
                    go.Scatter(
                        x=price_data.index,
                        y=price_data[col],
                        mode='lines',
                        name=col.replace('_', ' ').title(),
                        line=dict(width=2)
                    ),
                    row=1, col=1
                )

        # Volume chart
        for col in price_data.columns:
            if 'volume' in col.lower() and price_data[col].notna().sum() > 0:
                fig.add_trace(
                    go.Bar(
                        x=price_data.index,
                        y=price_data[col],
                        name=col.replace('_', ' ').title(),
                        showlegend=False,
                        opacity=0.7
                    ),
                    row=2, col=1
                )

        fig.update_layout(
            title=title,
            template=self.style,
            height=600,
            showlegend=True
        )

        fig.update_xaxes(title_text="Date", row=2, col=1)
        fig.update_yaxes(title_text="Price (EUR/tCO2)", row=1, col=1)
        fig.update_yaxes(title_text="Volume", row=2, col=1)

        return fig

    def plot_correlation_heatmap(self, correlation_matrix: pd.DataFrame) -> go.Figure:
        """
        Create correlation heatmap for market data
        """
        fig = go.Figure(data=go.Heatmap(
            z=correlation_matrix.values,
            x=correlation_matrix.columns,
            y=correlation_matrix.columns,
            colorscale='RdBu',
            zmid=0,
            text=np.round(correlation_matrix.values, 2),
            texttemplate="%{text}",
            textfont={"size": 10},
            hovertemplate='<b>%{y} vs %{x}</b><br>Correlation: %{z}<extra></extra>'
        ))

        fig.update_layout(
            title='Market Correlation Matrix',
            template=self.style,
            height=500,
            width=600
        )

        return fig

    def plot_forecast_comparison(self, historical_data: pd.Series, 
                               forecasts: dict, title: str = "Carbon Price Forecasts") -> go.Figure:
        """
        Plot historical data with multiple forecast models
        """
        fig = go.Figure()

        # Historical data
        fig.add_trace(go.Scatter(
            x=historical_data.index,
            y=historical_data.values,
            mode='lines',
            name='Historical Price',
            line=dict(color='black', width=2)
        ))

        # Color palette for forecasts
        colors = ['blue', 'red', 'green', 'orange', 'purple']

        for i, (model_name, forecast_data) in enumerate(forecasts.items()):
            if isinstance(forecast_data, dict) and 'forecast' in forecast_data:
                color = colors[i % len(colors)]

                # Forecast line
                fig.add_trace(go.Scatter(
                    x=forecast_data['dates'],
                    y=forecast_data['forecast'],
                    mode='lines',
                    name=f'{model_name} Forecast',
                    line=dict(color=color, width=2, dash='dot')
                ))

                # Confidence intervals
                if 'confidence_upper' in forecast_data and 'confidence_lower' in forecast_data:
                    fig.add_trace(go.Scatter(
                        x=forecast_data['dates'],
                        y=forecast_data['confidence_upper'],
                        mode='lines',
                        line=dict(color=color, width=0),
                        showlegend=False,
                        hoverinfo='skip'
                    ))

                    fig.add_trace(go.Scatter(
                        x=forecast_data['dates'],
                        y=forecast_data['confidence_lower'],
                        mode='lines',
                        line=dict(color=color, width=0),
                        fill='tonexty',
                        fillcolor=f'rgba{tuple(list(px.colors.hex_to_rgb(color)) + [0.2])}',
                        name=f'{model_name} Confidence',
                        showlegend=False,
                        hoverinfo='skip'
                    ))

        fig.update_layout(
            title=title,
            xaxis_title='Date',
            yaxis_title='Price (EUR/tCO2)',
            template=self.style,
            height=500,
            hovermode='x unified'
        )

        return fig

    def plot_risk_dashboard(self, var_results: dict) -> go.Figure:
        """
        Create risk metrics dashboard
        """
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Value at Risk', 'Expected Shortfall', 
                          'Risk Metrics', 'Volatility Analysis'),
            specs=[[{"type": "bar"}, {"type": "bar"}],
                   [{"type": "indicator"}, {"type": "scatter"}]]
        )

        # VaR Chart
        var_data = {
            'Daily VaR': var_results.get('var_daily', 0),
            'Horizon VaR': var_results.get('var_horizon', 0)
        }

        fig.add_trace(go.Bar(
            x=list(var_data.keys()),
            y=list(var_data.values()),
            name='VaR',
            marker_color='red'
        ), row=1, col=1)

        # Expected Shortfall
        es_data = {
            'Daily ES': var_results.get('expected_shortfall_daily', 0),
            'Horizon ES': var_results.get('expected_shortfall_horizon', 0)
        }

        fig.add_trace(go.Bar(
            x=list(es_data.keys()),
            y=list(es_data.values()),
            name='Expected Shortfall',
            marker_color='darkred'
        ), row=1, col=2)

        # Risk Gauge
        fig.add_trace(go.Indicator(
            mode="gauge+number",
            value=abs(var_results.get('volatility_annual', 0.25)) * 100,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Annual Volatility (%)"},
            gauge={'axis': {'range': [None, 50]},
                   'bar': {'color': "darkblue"},
                   'steps': [
                       {'range': [0, 20], 'color': "lightgreen"},
                       {'range': [20, 35], 'color': "yellow"},
                       {'range': [35, 50], 'color': "red"}],
                   'threshold': {'line': {'color': "red", 'width': 4},
                               'thickness': 0.75, 'value': 30}}
        ), row=2, col=1)

        # Volatility time series (if available)
        fig.add_trace(go.Scatter(
            x=[1, 2, 3, 4, 5],
            y=[20, 25, 22, 28, 26],  # Placeholder data
            mode='lines+markers',
            name='Rolling Volatility',
            line=dict(color='blue')
        ), row=2, col=2)

        fig.update_layout(
            title='Risk Management Dashboard',
            template=self.style,
            height=700,
            showlegend=False
        )

        return fig

    def plot_ets_compliance_analysis(self, compliance_risk: dict) -> go.Figure:
        """
        Create ETS compliance analysis dashboard
        """
        if not compliance_risk or 'sector_risk' not in compliance_risk:
            # Return empty figure if no data
            fig = go.Figure()
            fig.add_annotation(
                text="No compliance data available",
                xref="paper", yref="paper",
                x=0.5, y=0.5, xanchor='center', yanchor='middle',
                font=dict(size=20)
            )
            return fig

        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Sector Risk Analysis', 'Country Net Position', 
                          'Yearly Trends', 'Risk Distribution'),
            specs=[[{"type": "bar"}, {"type": "bar"}],
                   [{"type": "scatter"}, {"type": "pie"}]]
        )

        # Sector risk
        sector_data = compliance_risk['sector_risk']
        fig.add_trace(go.Bar(
            x=sector_data['Sector'],
            y=sector_data['Coverage_Ratio'],
            name='Coverage Ratio',
            marker_color='lightblue'
        ), row=1, col=1)

        # Country net position
        country_data = compliance_risk['country_risk']
        fig.add_trace(go.Bar(
            x=country_data['Country'],
            y=country_data['Net_Position'],
            name='Net Position (tCO2)',
            marker=dict(color=country_data['Net_Position'],
                       colorscale='RdYlGn',
                       showscale=True)
        ), row=1, col=2)

        # Yearly trends
        yearly_data = compliance_risk['yearly_trends']
        fig.add_trace(go.Scatter(
            x=yearly_data['Year'],
            y=yearly_data['Deficit_Surplus'],
            mode='lines+markers',
            name='Deficit/Surplus Trend',
            line=dict(color='green', width=3)
        ), row=2, col=1)

        # Risk distribution pie chart
        risk_counts = sector_data['Risk_Level'].value_counts()
        fig.add_trace(go.Pie(
            labels=risk_counts.index,
            values=risk_counts.values,
            name="Risk Distribution"
        ), row=2, col=2)

        fig.update_layout(
            title='ETS Compliance Risk Analysis',
            template=self.style,
            height=800,
            showlegend=False
        )

        return fig

    def plot_vcm_market_analysis(self, vcm_trends: dict) -> go.Figure:
        """
        Create VCM market analysis dashboard
        """
        if not vcm_trends:
            fig = go.Figure()
            fig.add_annotation(
                text="No VCM data available",
                xref="paper", yref="paper",
                x=0.5, y=0.5, xanchor='center', yanchor='middle',
                font=dict(size=20)
            )
            return fig

        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Price by Project Type', 'Volume by Standard', 
                          'Regional Analysis', 'Quality vs Price'),
            specs=[[{"type": "bar"}, {"type": "pie"}],
                   [{"type": "bar"}, {"type": "scatter"}]]
        )

        # Price by project type
        if 'price_by_type' in vcm_trends:
            price_type_data = vcm_trends['price_by_type']['Price_USD_per_tCO2']['mean']
            fig.add_trace(go.Bar(
                x=price_type_data.index,
                y=price_type_data.values,
                name='Avg Price',
                marker_color='lightcoral'
            ), row=1, col=1)

        # Volume by standard
        if 'price_by_standard' in vcm_trends:
            volume_standard = vcm_trends['price_by_standard']['Annual_Volume_tCO2']['sum']
            fig.add_trace(go.Pie(
                labels=volume_standard.index,
                values=volume_standard.values,
                name="Volume by Standard"
            ), row=1, col=2)

        # Regional analysis
        if 'regional_analysis' in vcm_trends:
            regional_data = vcm_trends['regional_analysis']
            fig.add_trace(go.Bar(
                x=regional_data.index,
                y=regional_data['Price_USD_per_tCO2'],
                name='Regional Prices',
                marker_color='lightgreen'
            ), row=2, col=1)

        # Quality vs Price scatter (placeholder)
        fig.add_trace(go.Scatter(
            x=[6, 7, 8, 9, 10],  # Quality scores
            y=[10, 15, 20, 25, 30],  # Prices
            mode='markers',
            name='Quality vs Price',
            marker=dict(size=10, color='blue', opacity=0.7)
        ), row=2, col=2)

        fig.update_layout(
            title='Voluntary Carbon Market Analysis',
            template=self.style,
            height=800,
            showlegend=False
        )

        return fig

    def save_chart(self, fig: go.Figure, filename: str, path: str = "outputs/charts/"):
        """
        Save chart as HTML and PNG
        """
        import os
        os.makedirs(path, exist_ok=True)

        # Save as HTML (interactive)
        html_path = os.path.join(path, f"{filename}.html")
        fig.write_html(html_path)

        # Save as PNG (static)
        try:
            png_path = os.path.join(path, f"{filename}.png")
            fig.write_image(png_path)
        except Exception as e:
            print(f"Could not save PNG (requires kaleido): {e}")

        print(f"✅ Chart saved: {html_path}")
        return html_path
