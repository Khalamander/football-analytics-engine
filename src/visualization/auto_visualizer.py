"""
Automatic Visualization Engine
Converts AI visualization suggestions into actual interactive charts.
"""
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Union
import logging

logger = logging.getLogger(__name__)

class AutoVisualizationEngine:
    """Automatically creates visualizations from AI suggestions."""
    
    def __init__(self):
        """Initialize the auto visualization engine."""
        self.chart_templates = {
            'bar_chart': self._create_bar_chart,
            'scatter_plot': self._create_scatter_plot,
            'line_chart': self._create_line_chart,
            'pie_chart': self._create_pie_chart,
            'heatmap': self._create_heatmap,
            'radar_chart': self._create_radar_chart,
            'histogram': self._create_histogram,
            'box_plot': self._create_box_plot,
            'bubble_chart': self._create_bubble_chart
        }
    
    def create_from_suggestion(self, suggestion: Dict[str, Any], data: List[Dict[str, Any]]) -> Optional[go.Figure]:
        """Create a visualization from AI suggestion and data."""
        try:
            if not suggestion or not data:
                logger.warning("Empty suggestion or data provided")
                return None
            
            chart_type = suggestion.get('type', 'bar_chart')
            parameters = suggestion.get('parameters', {})
            
            if chart_type not in self.chart_templates:
                logger.warning(f"Unknown chart type: {chart_type}, defaulting to bar_chart")
                chart_type = 'bar_chart'
            
            # Create the chart
            fig = self.chart_templates[chart_type](data, parameters)
            
            # Apply common styling
            self._apply_common_styling(fig, parameters)
            
            return fig
            
        except Exception as e:
            logger.error(f"Error creating visualization: {e}")
            return None
    
    def _create_bar_chart(self, data: List[Dict[str, Any]], params: Dict[str, Any]) -> go.Figure:
        """Create a bar chart from data and parameters."""
        df = pd.DataFrame(data)
        
        x_axis = params.get('x_axis', 'player_name')
        y_axis = params.get('y_axis', 'goals')
        title = params.get('title', 'Bar Chart')
        
        # Handle multiple y-axis values
        if isinstance(y_axis, list):
            fig = go.Figure()
            for i, y_col in enumerate(y_axis):
                if y_col in df.columns:
                    fig.add_trace(go.Bar(
                        name=y_col,
                        x=df[x_axis],
                        y=df[y_col],
                        marker_color=px.colors.qualitative.Set1[i % len(px.colors.qualitative.Set1)]
                    ))
            fig.update_layout(barmode='group')
        else:
            if y_axis in df.columns:
                fig = px.bar(df, x=x_axis, y=y_axis, title=title)
            else:
                # Fallback to first numeric column
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                if len(numeric_cols) > 0:
                    fig = px.bar(df, x=x_axis, y=numeric_cols[0], title=title)
                else:
                    fig = go.Figure()
        
        return fig
    
    def _create_scatter_plot(self, data: List[Dict[str, Any]], params: Dict[str, Any]) -> go.Figure:
        """Create a scatter plot from data and parameters."""
        df = pd.DataFrame(data)
        
        x_axis = params.get('x_axis', 'goals')
        y_axis = params.get('y_axis', 'assists')
        title = params.get('title', 'Scatter Plot')
        
        if x_axis in df.columns and y_axis in df.columns:
            fig = px.scatter(df, x=x_axis, y=y_axis, title=title, hover_data=['player_name'])
        else:
            # Fallback to first two numeric columns
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) >= 2:
                fig = px.scatter(df, x=numeric_cols[0], y=numeric_cols[1], title=title)
            else:
                fig = go.Figure()
        
        return fig
    
    def _create_line_chart(self, data: List[Dict[str, Any]], params: Dict[str, Any]) -> go.Figure:
        """Create a line chart from data and parameters."""
        df = pd.DataFrame(data)
        
        x_axis = params.get('x_axis', 'player_name')
        y_axis = params.get('y_axis', 'goals')
        title = params.get('title', 'Line Chart')
        
        if x_axis in df.columns and y_axis in df.columns:
            fig = px.line(df, x=x_axis, y=y_axis, title=title)
        else:
            fig = go.Figure()
        
        return fig
    
    def _create_pie_chart(self, data: List[Dict[str, Any]], params: Dict[str, Any]) -> go.Figure:
        """Create a pie chart from data and parameters."""
        df = pd.DataFrame(data)
        
        labels = params.get('labels', 'player_name')
        values = params.get('values', 'goals')
        title = params.get('title', 'Pie Chart')
        
        if labels in df.columns and values in df.columns:
            fig = px.pie(df, names=labels, values=values, title=title)
        else:
            fig = go.Figure()
        
        return fig
    
    def _create_heatmap(self, data: List[Dict[str, Any]], params: Dict[str, Any]) -> go.Figure:
        """Create a heatmap from data and parameters."""
        df = pd.DataFrame(data)
        
        # Select numeric columns for heatmap
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            # Create correlation matrix or pivot table
            if len(numeric_cols) >= 2:
                corr_matrix = df[numeric_cols].corr()
                fig = px.imshow(corr_matrix, title="Correlation Heatmap")
            else:
                fig = go.Figure()
        else:
            fig = go.Figure()
        
        return fig
    
    def _create_radar_chart(self, data: List[Dict[str, Any]], params: Dict[str, Any]) -> go.Figure:
        """Create a radar chart from data and parameters."""
        df = pd.DataFrame(data)
        
        # Select numeric columns for radar chart
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            # Take first few numeric columns
            radar_cols = numeric_cols[:6]  # Limit to 6 dimensions
            
            fig = go.Figure()
            
            for idx, row in df.iterrows():
                fig.add_trace(go.Scatterpolar(
                    r=[row[col] for col in radar_cols],
                    theta=radar_cols,
                    fill='toself',
                    name=row.get('player_name', f'Player {idx}')
                ))
            
            fig.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, max(df[col].max() for col in radar_cols)]
                    )),
                showlegend=True,
                title="Radar Chart"
            )
        else:
            fig = go.Figure()
        
        return fig
    
    def _create_histogram(self, data: List[Dict[str, Any]], params: Dict[str, Any]) -> go.Figure:
        """Create a histogram from data and parameters."""
        df = pd.DataFrame(data)
        
        column = params.get('column', 'goals')
        title = params.get('title', 'Histogram')
        
        if column in df.columns:
            fig = px.histogram(df, x=column, title=title)
        else:
            # Fallback to first numeric column
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                fig = px.histogram(df, x=numeric_cols[0], title=title)
            else:
                fig = go.Figure()
        
        return fig
    
    def _create_box_plot(self, data: List[Dict[str, Any]], params: Dict[str, Any]) -> go.Figure:
        """Create a box plot from data and parameters."""
        df = pd.DataFrame(data)
        
        y_axis = params.get('y_axis', 'goals')
        title = params.get('title', 'Box Plot')
        
        if y_axis in df.columns:
            fig = px.box(df, y=y_axis, title=title)
        else:
            # Fallback to first numeric column
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                fig = px.box(df, y=numeric_cols[0], title=title)
            else:
                fig = go.Figure()
        
        return fig
    
    def _create_bubble_chart(self, data: List[Dict[str, Any]], params: Dict[str, Any]) -> go.Figure:
        """Create a bubble chart from data and parameters."""
        df = pd.DataFrame(data)
        
        x_axis = params.get('x_axis', 'goals')
        y_axis = params.get('y_axis', 'assists')
        size = params.get('size', 'minutes_played')
        title = params.get('title', 'Bubble Chart')
        
        if all(col in df.columns for col in [x_axis, y_axis, size]):
            fig = px.scatter(df, x=x_axis, y=y_axis, size=size, title=title, hover_data=['player_name'])
        else:
            # Fallback to scatter plot
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) >= 2:
                fig = px.scatter(df, x=numeric_cols[0], y=numeric_cols[1], title=title)
            else:
                fig = go.Figure()
        
        return fig
    
    def _apply_common_styling(self, fig: go.Figure, params: Dict[str, Any]):
        """Apply common styling to the figure."""
        # Update layout
        fig.update_layout(
            font=dict(family="Arial", size=12),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=50, r=50, t=50, b=50)
        )
        
        # Add title if specified
        title = params.get('title')
        if title:
            fig.update_layout(title=dict(text=title, x=0.5, font=dict(size=16)))
        
        # Rotate x-axis labels if needed
        fig.update_xaxes(tickangle=-45)
    
    def create_custom_visualization(self, data: List[Dict[str, Any]], 
                                  chart_type: str, 
                                  custom_params: Dict[str, Any]) -> Optional[go.Figure]:
        """Create a custom visualization with specific parameters."""
        suggestion = {
            'type': chart_type,
            'parameters': custom_params
        }
        return self.create_from_suggestion(suggestion, data)
    
    def get_available_chart_types(self) -> List[str]:
        """Get list of available chart types."""
        return list(self.chart_templates.keys())
    
    def suggest_best_chart_type(self, data: List[Dict[str, Any]], 
                               query_context: str) -> str:
        """Suggest the best chart type based on data and query context."""
        df = pd.DataFrame(data)
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        query_lower = query_context.lower()
        
        # Context-based suggestions
        if 'compare' in query_lower or 'vs' in query_lower:
            if len(numeric_cols) >= 2:
                return 'scatter_plot'
            else:
                return 'bar_chart'
        elif 'distribution' in query_lower or 'frequency' in query_lower:
            return 'histogram'
        elif 'correlation' in query_lower or 'relationship' in query_lower:
            return 'scatter_plot'
        elif 'proportion' in query_lower or 'percentage' in query_lower:
            return 'pie_chart'
        elif 'trend' in query_lower or 'over time' in query_lower:
            return 'line_chart'
        elif 'performance' in query_lower and len(numeric_cols) >= 3:
            return 'radar_chart'
        else:
            # Default based on data characteristics
            if len(numeric_cols) >= 2:
                return 'scatter_plot'
            else:
                return 'bar_chart'

# Global instance
auto_visualizer = AutoVisualizationEngine()
