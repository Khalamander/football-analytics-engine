"""
Visualization module for the Football Analytics Engine.
Handles all chart creation and visualization logic.
"""
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from typing import List, Optional, Dict, Any
import warnings

class FootballVisualizer:
    """Comprehensive visualization class for football analytics."""
    
    def __init__(self, data: pd.DataFrame):
        self.data = data
        self.colors = px.colors.qualitative.Set2
        self.default_size = (12, 8)
    
    def create_radar_chart(self, players: List[str], metrics: List[str], 
                          title: str = "Player Comparison") -> go.Figure:
        """Create a radar chart comparing multiple players across multiple metrics."""
        if len(players) > 5:
            players = players[:5]  # Limit to 5 players for readability
            warnings.warn("Limited to 5 players for radar chart readability")
        
        fig = go.Figure()
        
        for i, player in enumerate(players):
            player_data = self.data[self.data["player_name"] == player]
            if player_data.empty:
                continue
                
            values = []
            for metric in metrics:
                if metric in player_data.columns:
                    # Normalize values to 0-100 scale
                    col_data = self.data[metric]
                    if col_data.max() > col_data.min():
                        normalized = (player_data[metric].iloc[0] - col_data.min()) / \
                                   (col_data.max() - col_data.min()) * 100
                    else:
                        normalized = 50  # Handle constant columns
                    values.append(normalized)
                else:
                    values.append(0)
            
            fig.add_trace(go.Scatterpolar(
                r=values,
                theta=metrics,
                fill='toself',
                name=player,
                line_color=self.colors[i % len(self.colors)],
                opacity=0.7
            ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100]
                )),
            showlegend=True,
            title=title,
            font_size=12,
            height=500
        )
        
        return fig
    
    def create_bar_chart(self, players: List[str], metric: str, 
                        title: str = None) -> go.Figure:
        """Create a bar chart comparing players on a single metric."""
        player_data = self.data[self.data["player_name"].isin(players)]
        
        if player_data.empty:
            raise ValueError("No players found with the given names")
        
        if title is None:
            title = f"{metric.replace('_', ' ').title()} Comparison"
        
        fig = px.bar(
            player_data,
            x="player_name",
            y=metric,
            title=title,
            color="player_name",
            color_discrete_sequence=self.colors
        )
        
        fig.update_layout(
            xaxis_title="Player",
            yaxis_title=metric.replace('_', ' ').title(),
            showlegend=False,
            height=400
        )
        
        # Rotate x-axis labels for better readability
        fig.update_xaxes(tickangle=45)
        
        return fig
    
    def create_scatter_plot(self, x_metric: str, y_metric: str, size_metric: str = None, 
                           title: str = None, color_by: str = "position") -> go.Figure:
        """Create a scatter plot for Moneyball-style analysis."""
        if title is None:
            title = f"{x_metric.replace('_', ' ').title()} vs {y_metric.replace('_', ' ').title()}"
        
        fig = px.scatter(
            self.data,
            x=x_metric,
            y=y_metric,
            size=size_metric,
            color=color_by,
            hover_data=["player_name", "league_name"],
            title=title,
            color_discrete_sequence=self.colors
        )
        
        fig.update_layout(
            xaxis_title=x_metric.replace('_', ' ').title(),
            yaxis_title=y_metric.replace('_', ' ').title(),
            height=500
        )
        
        return fig
    
    def create_shot_map(self, player_name: str, title: str = None) -> Optional[go.Figure]:
        """Create a shot map for a specific player."""
        player_data = self.data[self.data["player_name"] == player_name]
        
        if player_data.empty:
            return None
        
        if title is None:
            title = f"Shot Map - {player_name}"
        
        # Simulate shot locations (in real implementation, this would come from actual data)
        np.random.seed(hash(player_name) % 2**32)
        shots = np.random.randint(5, 20)
        
        x = np.random.uniform(0, 100, shots)
        y = np.random.uniform(0, 100, shots)
        xG = np.random.uniform(0.1, 0.8, shots)
        goals = np.random.binomial(1, xG)
        
        fig = px.scatter(
            x=x, y=y,
            size=xG * 20,
            color=goals,
            color_continuous_scale=["red", "green"],
            title=title,
            labels={"x": "Distance from Goal (m)", "y": "Width Position (m)"}
        )
        
        # Add goal outline
        fig.add_shape(
            type="rect",
            x0=0, y0=35, x1=5, y1=65,
            line=dict(color="black", width=2)
        )
        
        fig.update_layout(height=500)
        
        return fig
    
    def create_heatmap(self, player_name: str, title: str = None) -> Optional[go.Figure]:
        """Create a heatmap showing player's areas of action."""
        if title is None:
            title = f"Heatmap - {player_name}"
        
        # Simulate heatmap data (in real implementation, this would come from tracking data)
        np.random.seed(hash(player_name) % 2**32)
        heatmap_data = np.random.rand(10, 10)
        
        fig = px.imshow(
            heatmap_data,
            title=title,
            color_continuous_scale="Blues"
        )
        
        fig.update_layout(
            xaxis_title="Width Position",
            yaxis_title="Length Position",
            height=500
        )
        
        return fig
    
    def create_data_table(self, players: List[str], metrics: List[str], 
                         title: str = "Player Statistics") -> go.Figure:
        """Create a sortable data table."""
        player_data = self.data[self.data["player_name"].isin(players)]
        display_data = player_data[["player_name", "position", "league_name"] + metrics]
        
        fig = go.Figure(data=[go.Table(
            header=dict(
                values=list(display_data.columns),
                fill_color='lightblue',
                align='left',
                font=dict(size=12, color='white')
            ),
            cells=dict(
                values=[display_data[col] for col in display_data.columns],
                fill_color='white',
                align='left',
                font=dict(size=11)
            )
        )])
        
        fig.update_layout(title=title, height=400)
        return fig
    
    def create_multi_metric_comparison(self, players: List[str], metrics: List[str], 
                                     title: str = "Multi-Metric Comparison") -> go.Figure:
        """Create a multi-metric comparison chart."""
        player_data = self.data[self.data["player_name"].isin(players)]
        
        if player_data.empty:
            raise ValueError("No players found with the given names")
        
        # Create subplots
        fig = make_subplots(
            rows=1, cols=len(metrics),
            subplot_titles=[metric.replace('_', ' ').title() for metric in metrics],
            specs=[[{"type": "bar"}] * len(metrics)]
        )
        
        for i, metric in enumerate(metrics):
            if metric in player_data.columns:
                fig.add_trace(
                    go.Bar(
                        x=player_data["player_name"],
                        y=player_data[metric],
                        name=metric,
                        showlegend=False,
                        marker_color=self.colors[i % len(self.colors)]
                    ),
                    row=1, col=i+1
                )
        
        fig.update_layout(
            title=title,
            height=400,
            showlegend=False
        )
        
        # Rotate x-axis labels
        for i in range(1, len(metrics) + 1):
            fig.update_xaxes(tickangle=45, row=1, col=i)
        
        return fig
    
    def create_position_analysis(self, metric: str, title: str = None) -> go.Figure:
        """Create a position-based analysis chart."""
        if title is None:
            title = f"{metric.replace('_', ' ').title()} by Position"
        
        position_data = self.data.groupby('position')[metric].mean().sort_values(ascending=False)
        
        fig = px.bar(
            x=position_data.index,
            y=position_data.values,
            title=title,
            color=position_data.values,
            color_continuous_scale="Viridis"
        )
        
        fig.update_layout(
            xaxis_title="Position",
            yaxis_title=metric.replace('_', ' ').title(),
            height=400
        )
        
        return fig
    
    def create_league_comparison(self, metric: str, title: str = None) -> go.Figure:
        """Create a league-based comparison chart."""
        if title is None:
            title = f"{metric.replace('_', ' ').title()} by League"
        
        league_data = self.data.groupby('league')[metric].mean().sort_values(ascending=False)
        
        fig = px.bar(
            x=league_data.index,
            y=league_data.values,
            title=title,
            color=league_data.values,
            color_continuous_scale="Set2"
        )
        
        fig.update_layout(
            xaxis_title="League",
            yaxis_title=metric.replace('_', ' ').title(),
            height=400
        )
        
        # Rotate x-axis labels
        fig.update_xaxes(tickangle=45)
        
        return fig
    
    def create_correlation_heatmap(self, metrics: List[str], 
                                 title: str = "Metric Correlation Heatmap") -> go.Figure:
        """Create a correlation heatmap for selected metrics."""
        # Filter data to only include numeric metrics
        numeric_metrics = [m for m in metrics if m in self.data.columns and 
                          self.data[m].dtype in ['int64', 'float64']]
        
        if len(numeric_metrics) < 2:
            raise ValueError("Need at least 2 numeric metrics for correlation analysis")
        
        correlation_matrix = self.data[numeric_metrics].corr()
        
        fig = px.imshow(
            correlation_matrix,
            title=title,
            color_continuous_scale="RdBu",
            aspect="auto"
        )
        
        fig.update_layout(height=500)
        
        return fig
