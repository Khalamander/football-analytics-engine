"""
Advanced Football Visualization Engine
Implements cutting-edge data visualization techniques for football analytics.
"""
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import seaborn as sns
from typing import List, Dict, Any, Optional, Tuple
import logging

# Set up logging
logger = logging.getLogger(__name__)

class AdvancedFootballVisualizer:
    """Advanced visualization engine for football analytics."""
    
    def __init__(self):
        """Initialize the advanced visualizer."""
        self.color_palette = {
            'primary': '#1f77b4',
            'secondary': '#ff7f0e', 
            'success': '#2ca02c',
            'danger': '#d62728',
            'warning': '#ff7f0e',
            'info': '#17a2b8',
            'light': '#f8f9fa',
            'dark': '#343a40'
        }
        
        # Advanced metrics definitions
        self.advanced_metrics = {
            'xG': 'Expected Goals',
            'xA': 'Expected Assists', 
            'xGChain': 'Expected Goals Chain',
            'xGBuildup': 'Expected Goals Buildup',
            'progressive_passes': 'Progressive Passes',
            'key_passes': 'Key Passes',
            'through_balls': 'Through Balls',
            'crosses': 'Crosses',
            'long_balls': 'Long Balls',
            'pressures': 'Pressures',
            'pressure_regains': 'Pressure Regains',
            'touches': 'Touches',
            'carries': 'Carries',
            'progressive_carries': 'Progressive Carries',
            'take_ons': 'Take-ons',
            'take_on_success': 'Take-on Success Rate',
            'aerial_duels': 'Aerial Duels',
            'aerial_duel_success': 'Aerial Duel Success Rate',
            'defensive_actions': 'Defensive Actions',
            'interceptions': 'Interceptions',
            'tackles': 'Tackles',
            'blocks': 'Blocks',
            'clearances': 'Clearances'
        }
    
    def create_advanced_radar_chart(self, players: List[Dict], metrics: List[str], 
                                  title: str = "Player Comparison Radar") -> go.Figure:
        """Create an advanced radar chart with multiple players and metrics."""
        if not players or not metrics:
            return self._create_empty_chart("No data available")
        
        # Prepare data
        categories = [self.advanced_metrics.get(metric, metric) for metric in metrics]
        
        fig = go.Figure()
        
        for i, player in enumerate(players):
            values = []
            for metric in metrics:
                value = player.get(metric, 0)
                # Normalize values to 0-100 scale
                if metric in ['goals', 'assists', 'shots', 'tackles']:
                    # For counting stats, use min-max normalization
                    max_val = max([p.get(metric, 0) for p in players]) or 1
                    normalized_value = (value / max_val) * 100
                else:
                    # For rate stats, use as-is if already 0-100, otherwise normalize
                    normalized_value = min(value * 10, 100) if value <= 10 else value
                
                values.append(normalized_value)
            
            fig.add_trace(go.Scatterpolar(
                r=values,
                theta=categories,
                fill='toself',
                name=f"{player.get('player_name', 'Unknown')} ({player.get('team_name', 'Unknown')})",
                line=dict(color=self._get_color(i))
            ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100]
                )),
            showlegend=True,
            title=title,
            font=dict(size=12),
            height=600
        )
        
        return fig
    
    def create_heatmap_visualization(self, data: pd.DataFrame, 
                                   x_col: str, y_col: str, value_col: str,
                                   title: str = "Performance Heatmap") -> go.Figure:
        """Create an interactive heatmap visualization."""
        if data.empty:
            return self._create_empty_chart("No data available")
        
        # Flatten multi-level columns if they exist
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = ['_'.join(col).strip() for col in data.columns.values]
        
        # Ensure columns exist and are numeric where needed
        if value_col not in data.columns:
            # Try to find a similar column
            possible_cols = [col for col in data.columns if value_col.lower() in col.lower()]
            if possible_cols:
                value_col = possible_cols[0]
            else:
                return self._create_empty_chart(f"Column '{value_col}' not found in data")
        
        if x_col not in data.columns:
            possible_cols = [col for col in data.columns if x_col.lower() in col.lower()]
            if possible_cols:
                x_col = possible_cols[0]
            else:
                return self._create_empty_chart(f"Column '{x_col}' not found in data")
        
        if y_col not in data.columns:
            possible_cols = [col for col in data.columns if y_col.lower() in col.lower()]
            if possible_cols:
                y_col = possible_cols[0]
            else:
                return self._create_empty_chart(f"Column '{y_col}' not found in data")
        
        # Convert value column to numeric, handling any non-numeric values
        data[value_col] = pd.to_numeric(data[value_col], errors='coerce')
        
        # Remove rows with NaN values in required columns
        data_clean = data.dropna(subset=[x_col, y_col, value_col])
        
        if data_clean.empty:
            return self._create_empty_chart("No valid data after cleaning")
        
        # Create pivot table for heatmap
        try:
            pivot_data = data_clean.pivot_table(
                values=value_col, 
                index=y_col, 
                columns=x_col, 
                aggfunc='mean',
                fill_value=0
            )
        except Exception as e:
            logger.error(f"Error creating pivot table: {e}")
            return self._create_empty_chart(f"Error creating heatmap: {str(e)}")
        
        fig = go.Figure(data=go.Heatmap(
            z=pivot_data.values,
            x=pivot_data.columns,
            y=pivot_data.index,
            colorscale='Viridis',
            hoverongaps=False,
            hovertemplate='%{y}<br>%{x}<br>%{z}<extra></extra>'
        ))
        
        fig.update_layout(
            title=title,
            xaxis_title=x_col,
            yaxis_title=y_col,
            height=500
        )
        
        return fig
    
    def create_network_visualization(self, players: List[Dict], 
                                   connections: List[Tuple[str, str, float]],
                                   title: str = "Player Network") -> go.Figure:
        """Create a network visualization showing player connections."""
        if not players:
            return self._create_empty_chart("No data available")
        
        # Create node positions
        node_positions = {}
        for i, player in enumerate(players):
            angle = 2 * np.pi * i / len(players)
            node_positions[player['player_name']] = {
                'x': np.cos(angle),
                'y': np.sin(angle),
                'team': player.get('team_name', 'Unknown')
            }
        
        # Create edges
        edge_x = []
        edge_y = []
        edge_info = []
        
        for source, target, weight in connections:
            if source in node_positions and target in node_positions:
                edge_x.extend([node_positions[source]['x'], node_positions[target]['x'], None])
                edge_y.extend([node_positions[source]['y'], node_positions[target]['y'], None])
                edge_info.append(f"{source} → {target}<br>Weight: {weight:.2f}")
        
        # Create nodes
        node_x = [pos['x'] for pos in node_positions.values()]
        node_y = [pos['y'] for pos in node_positions.values()]
        node_text = list(node_positions.keys())
        node_teams = [pos['team'] for pos in node_positions.values()]
        
        fig = go.Figure()
        
        # Add edges
        fig.add_trace(go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=2, color='#888'),
            hoverinfo='none',
            mode='lines',
            name='Connections'
        ))
        
        # Add nodes
        fig.add_trace(go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            marker=dict(size=20, color='lightblue', line=dict(width=2, color='darkblue')),
            text=node_text,
            textposition="middle center",
            hovertemplate='<b>%{text}</b><br>Team: %{customdata}<extra></extra>',
            customdata=node_teams,
            name='Players'
        ))
        
        fig.update_layout(
            title=title,
            showlegend=True,
            hovermode='closest',
            margin=dict(b=20,l=5,r=5,t=40),
            annotations=[ dict(
                text="Player Network Visualization",
                showarrow=False,
                xref="paper", yref="paper",
                x=0.005, y=-0.002,
                xanchor='left', yanchor='bottom',
                font=dict(color='black', size=12)
            )],
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            height=500
        )
        
        return fig
    
    def create_advanced_scatter_plot(self, data: pd.DataFrame, 
                                   x_col: str, y_col: str, size_col: str = None,
                                   color_col: str = None, title: str = "Advanced Scatter Plot") -> go.Figure:
        """Create an advanced scatter plot with multiple dimensions."""
        if data.empty:
            return self._create_empty_chart("No data available")
        
        # Flatten multi-level columns if they exist
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = ['_'.join(col).strip() for col in data.columns.values]
        
        # Ensure columns exist
        required_cols = [x_col, y_col]
        if size_col:
            required_cols.append(size_col)
        if color_col:
            required_cols.append(color_col)
        
        missing_cols = [col for col in required_cols if col not in data.columns]
        if missing_cols:
            return self._create_empty_chart(f"Missing columns: {missing_cols}")
        
        # Convert numeric columns to proper types
        for col in [x_col, y_col]:
            if col in data.columns:
                data[col] = pd.to_numeric(data[col], errors='coerce')
        
        if size_col and size_col in data.columns:
            data[size_col] = pd.to_numeric(data[size_col], errors='coerce')
        
        # Remove rows with NaN values in required columns
        data_clean = data.dropna(subset=required_cols)
        
        if data_clean.empty:
            return self._create_empty_chart("No valid data after cleaning")
        
        fig = px.scatter(
            data_clean, 
            x=x_col, 
            y=y_col,
            size=size_col,
            color=color_col,
            hover_data=[col for col in data_clean.columns if col not in [x_col, y_col, size_col, color_col]],
            title=title,
            height=500
        )
        
        # Add trend line
        try:
            if len(data_clean) > 1:
                trend_y = np.poly1d(np.polyfit(data_clean[x_col], data_clean[y_col], 1))(data_clean[x_col])
                fig.add_trace(go.Scatter(
                    x=data_clean[x_col],
                    y=trend_y,
                    mode='lines',
                    name='Trend Line',
                    line=dict(dash='dash', color='red')
                ))
        except Exception as e:
            logger.warning(f"Could not add trend line: {e}")
        
        return fig
    
    def create_performance_timeline(self, player_data: List[Dict], 
                                  metric: str, title: str = "Performance Timeline") -> go.Figure:
        """Create a performance timeline for a player across matches."""
        if not player_data:
            return self._create_empty_chart("No data available")
        
        # Sort by match number or date
        sorted_data = sorted(player_data, key=lambda x: x.get('match_number', 0))
        
        matches = [f"Match {i+1}" for i in range(len(sorted_data))]
        values = [match.get(metric, 0) for match in sorted_data]
        
        fig = go.Figure()
        
        # Add line trace
        fig.add_trace(go.Scatter(
            x=matches,
            y=values,
            mode='lines+markers',
            name=metric,
            line=dict(color=self.color_palette['primary'], width=3),
            marker=dict(size=8)
        ))
        
        # Add moving average
        if len(values) > 3:
            window_size = min(3, len(values) // 2)
            moving_avg = pd.Series(values).rolling(window=window_size).mean()
            fig.add_trace(go.Scatter(
                x=matches,
                y=moving_avg,
                mode='lines',
                name=f'Moving Average ({window_size})',
                line=dict(dash='dash', color=self.color_palette['secondary'])
            ))
        
        fig.update_layout(
            title=title,
            xaxis_title="Match",
            yaxis_title=metric,
            height=400
        )
        
        return fig
    
    def create_team_formation_heatmap(self, team_data: Dict, 
                                    formation: str = "4-3-3",
                                    title: str = "Team Formation Heatmap") -> go.Figure:
        """Create a heatmap showing team formation and player positions."""
        # Define formation positions
        formations = {
            "4-3-3": {
                "GK": [(0.5, 0.1)],
                "DEF": [(0.2, 0.3), (0.4, 0.3), (0.6, 0.3), (0.8, 0.3)],
                "MID": [(0.3, 0.5), (0.5, 0.5), (0.7, 0.5)],
                "FWD": [(0.2, 0.7), (0.5, 0.7), (0.8, 0.7)]
            },
            "4-4-2": {
                "GK": [(0.5, 0.1)],
                "DEF": [(0.2, 0.3), (0.4, 0.3), (0.6, 0.3), (0.8, 0.3)],
                "MID": [(0.2, 0.5), (0.4, 0.5), (0.6, 0.5), (0.8, 0.5)],
                "FWD": [(0.3, 0.7), (0.7, 0.7)]
            }
        }
        
        if formation not in formations:
            formation = "4-3-3"
        
        fig = go.Figure()
        
        # Add field background
        fig.add_shape(
            type="rect",
            x0=0, y0=0, x1=1, y1=1,
            line=dict(color="green", width=2),
            fillcolor="lightgreen"
        )
        
        # Add center line
        fig.add_shape(
            type="line",
            x0=0, y0=0.5, x1=1, y1=0.5,
            line=dict(color="white", width=2, dash="dash")
        )
        
        # Add goal areas
        fig.add_shape(
            type="rect",
            x0=0, y0=0, x1=1, y1=0.2,
            line=dict(color="white", width=2),
            fillcolor="rgba(255,255,255,0.1)"
        )
        
        fig.add_shape(
            type="rect",
            x0=0, y0=0.8, x1=1, y1=1,
            line=dict(color="white", width=2),
            fillcolor="rgba(255,255,255,0.1)"
        )
        
        # Add players
        colors = ['red', 'blue', 'green', 'orange', 'purple', 'brown', 'pink', 'gray', 'olive', 'cyan']
        
        for i, (position, coords) in enumerate(formations[formation].items()):
            for j, (x, y) in enumerate(coords):
                fig.add_trace(go.Scatter(
                    x=[x], y=[y],
                    mode='markers+text',
                    marker=dict(size=20, color=colors[i % len(colors)]),
                    text=[f"{position}{j+1}"],
                    textposition="middle center",
                    name=position,
                    showlegend=True
                ))
        
        fig.update_layout(
            title=title,
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[0, 1]),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[0, 1]),
            height=500,
            showlegend=True
        )
        
        return fig
    
    def create_advanced_bar_chart(self, data: pd.DataFrame, 
                                x_col: str, y_col: str, 
                                color_col: str = None, title: str = "Advanced Bar Chart") -> go.Figure:
        """Create an advanced bar chart with multiple dimensions."""
        if data.empty:
            return self._create_empty_chart("No data available")
        
        # Flatten multi-level columns if they exist
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = ['_'.join(col).strip() for col in data.columns.values]
        
        # Ensure columns exist
        required_cols = [x_col, y_col]
        if color_col:
            required_cols.append(color_col)
        
        missing_cols = [col for col in required_cols if col not in data.columns]
        if missing_cols:
            return self._create_empty_chart(f"Missing columns: {missing_cols}")
        
        # Convert numeric columns to proper types
        if y_col in data.columns:
            data[y_col] = pd.to_numeric(data[y_col], errors='coerce')
        
        # Remove rows with NaN values in required columns
        data_clean = data.dropna(subset=required_cols)
        
        if data_clean.empty:
            return self._create_empty_chart("No valid data after cleaning")
        
        fig = px.bar(
            data_clean,
            x=x_col,
            y=y_col,
            color=color_col,
            title=title,
            height=500,
            hover_data=[col for col in data_clean.columns if col not in [x_col, y_col, color_col]]
        )
        
        # Add value labels on bars
        fig.update_traces(texttemplate='%{y:.1f}', textposition='outside')
        
        # Rotate x-axis labels
        fig.update_layout(xaxis_tickangle=-45)
        
        return fig
    
    def create_metric_comparison_matrix(self, players: List[Dict], 
                                     metrics: List[str], 
                                     title: str = "Metric Comparison Matrix") -> go.Figure:
        """Create a matrix showing metric comparisons between players."""
        if not players or not metrics:
            return self._create_empty_chart("No data available")
        
        # Create comparison matrix
        player_names = [p.get('player_name', f'Player {i+1}') for i, p in enumerate(players)]
        matrix_data = []
        
        for i, player1 in enumerate(players):
            row = []
            for j, player2 in enumerate(players):
                if i == j:
                    row.append(0)  # Self-comparison
                else:
                    # Calculate similarity score based on metrics
                    similarity = self._calculate_similarity(player1, player2, metrics)
                    row.append(similarity)
            matrix_data.append(row)
        
        fig = go.Figure(data=go.Heatmap(
            z=matrix_data,
            x=player_names,
            y=player_names,
            colorscale='RdYlBu_r',
            hoverongaps=False,
            hovertemplate='%{y} vs %{x}<br>Similarity: %{z:.2f}<extra></extra>'
        ))
        
        fig.update_layout(
            title=title,
            height=500
        )
        
        return fig
    
    def create_advanced_pie_chart(self, data: pd.DataFrame, 
                                values_col: str, names_col: str,
                                title: str = "Advanced Pie Chart") -> go.Figure:
        """Create an advanced pie chart with custom styling."""
        if data.empty:
            return self._create_empty_chart("No data available")
        
        fig = px.pie(
            data,
            values=values_col,
            names=names_col,
            title=title,
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        
        # Add percentage labels
        fig.update_traces(textposition='inside', textinfo='percent+label')
        
        return fig
    
    def _calculate_similarity(self, player1: Dict, player2: Dict, metrics: List[str]) -> float:
        """Calculate similarity score between two players based on metrics."""
        similarities = []
        
        for metric in metrics:
            val1 = player1.get(metric, 0)
            val2 = player2.get(metric, 0)
            
            if val1 == 0 and val2 == 0:
                similarities.append(1.0)  # Both zero = perfect similarity
            elif val1 == 0 or val2 == 0:
                similarities.append(0.0)  # One zero, one not = no similarity
            else:
                # Calculate relative similarity
                similarity = 1 - abs(val1 - val2) / max(val1, val2)
                similarities.append(max(0, similarity))
        
        return np.mean(similarities)
    
    def _get_color(self, index: int) -> str:
        """Get color for chart series."""
        colors = [
            '#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd',
            '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf'
        ]
        return colors[index % len(colors)]
    
    def _generate_player_connections(self, players: List[Dict]) -> List[Tuple[str, str, float]]:
        """Generate connections between players for network visualization."""
        connections = []
        
        # Simple connection logic based on team and position
        for i, player1 in enumerate(players):
            for j, player2 in enumerate(players[i+1:], i+1):
                if player1.get("team_name") == player2.get("team_name"):
                    # Same team - strong connection
                    weight = 0.8
                elif player1.get("position") == player2.get("position"):
                    # Same position - medium connection
                    weight = 0.5
                else:
                    # Different team and position - weak connection
                    weight = 0.2
                
                connections.append((
                    player1.get("player_name", f"Player {i}"),
                    player2.get("player_name", f"Player {j}"),
                    weight
                ))
        
        return connections
    
    def _create_empty_chart(self, message: str) -> go.Figure:
        """Create an empty chart with a message."""
        fig = go.Figure()
        fig.add_annotation(
            text=message,
            xref="paper", yref="paper",
            x=0.5, y=0.5, xanchor='center', yanchor='middle',
            showarrow=False,
            font=dict(size=16, color="gray")
        )
        fig.update_layout(
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            height=400
        )
        return fig
