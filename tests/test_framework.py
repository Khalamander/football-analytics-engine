"""
Comprehensive testing framework for Football Analytics Engine
"""
import pytest
import unittest
from unittest.mock import Mock, patch, MagicMock
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

class TestBase(unittest.TestCase):
    """Base test class with common utilities."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.sample_data = self._create_sample_data()
        self.sample_query = "Who are the top 5 goal scorers in the Premier League?"
    
    def _create_sample_data(self) -> List[Dict[str, Any]]:
        """Create sample data for testing."""
        return [
            {
                'player_name': 'Erling Haaland',
                'team_name': 'Manchester City',
                'league_name': 'Premier League',
                'age': 23,
                'position': 'Forward',
                'goals': 27,
                'assists': 5,
                'shots': 95,
                'xG': 25.2,
                'xA': 4.8,
                'minutes_played': 2800
            },
            {
                'player_name': 'Harry Kane',
                'team_name': 'Bayern Munich',
                'league_name': 'Bundesliga',
                'age': 30,
                'position': 'Forward',
                'goals': 24,
                'assists': 8,
                'shots': 88,
                'xG': 22.1,
                'xA': 7.2,
                'minutes_played': 2600
            },
            {
                'player_name': 'Kylian Mbappe',
                'team_name': 'Paris Saint-Germain',
                'league_name': 'Ligue 1',
                'age': 25,
                'position': 'Forward',
                'goals': 22,
                'assists': 6,
                'shots': 82,
                'xG': 20.5,
                'xA': 5.9,
                'minutes_played': 2400
            }
        ]
    
    def assert_dataframe_equals(self, df1: pd.DataFrame, df2: pd.DataFrame, 
                               tolerance: float = 1e-6):
        """Assert two DataFrames are equal with tolerance for floats."""
        pd.testing.assert_frame_equal(df1, df2, check_exact=False, 
                                    rtol=tolerance, atol=tolerance)
    
    def assert_dict_contains(self, container: Dict[str, Any], 
                           subset: Dict[str, Any]):
        """Assert that container dict contains all keys from subset."""
        for key, value in subset.items():
            self.assertIn(key, container)
            self.assertEqual(container[key], value)

class TestAIFunctionality(TestBase):
    """Test AI functionality."""
    
    def setUp(self):
        super().setUp()
        # Mock API key for testing
        os.environ['GEMINI_API_KEY'] = 'test_key'
    
    @patch('ai.self_sufficient_ai_engine.genai')
    def test_ai_engine_initialization(self, mock_genai):
        """Test AI engine initialization."""
        from ai.self_sufficient_ai_engine import SelfSufficientAIEngine
        
        engine = SelfSufficientAIEngine()
        self.assertTrue(engine.enabled)
        mock_genai.configure.assert_called_once()
    
    @patch('ai.self_sufficient_ai_engine.genai')
    def test_ai_engine_without_api_key(self, mock_genai):
        """Test AI engine behavior without API key."""
        # Remove API key
        if 'GEMINI_API_KEY' in os.environ:
            del os.environ['GEMINI_API_KEY']
        
        from ai.self_sufficient_ai_engine import SelfSufficientAIEngine
        engine = SelfSufficientAIEngine()
        
        self.assertFalse(engine.enabled)
        self.assertIsNone(engine.model)
    
    @patch('ai.self_sufficient_ai_engine.genai')
    def test_query_processing_without_ai(self, mock_genai):
        """Test query processing when AI is disabled."""
        from ai.self_sufficient_ai_engine import SelfSufficientAIEngine
        
        # Remove API key
        if 'GEMINI_API_KEY' in os.environ:
            del os.environ['GEMINI_API_KEY']
        
        engine = SelfSufficientAIEngine()
        result = engine.process_query(self.sample_query)
        
        self.assertFalse(result['success'])
        self.assertIn('disabled', result['error'].lower())

class TestDataManagement(TestBase):
    """Test data management functionality."""
    
    def setUp(self):
        super().setUp()
        # Mock database for testing
        self.mock_db_path = ":memory:"
    
    @patch('data.dynamic_data_manager.sqlite3')
    def test_data_manager_initialization(self, mock_sqlite3):
        """Test data manager initialization."""
        from data.dynamic_data_manager import DynamicDataManager
        
        manager = DynamicDataManager(self.mock_db_path)
        self.assertEqual(manager.db_path, self.mock_db_path)
        mock_sqlite3.connect.assert_called()
    
    def test_cache_key_generation(self):
        """Test cache key generation."""
        from data.dynamic_data_manager import DynamicDataManager
        
        manager = DynamicDataManager(self.mock_db_path)
        
        params1 = {'league_id': 3, 'position': 'Forward', 'limit': 10}
        params2 = {'position': 'Forward', 'league_id': 3, 'limit': 10}
        
        key1 = manager._generate_cache_key(params1)
        key2 = manager._generate_cache_key(params2)
        
        # Should be the same regardless of order
        self.assertEqual(key1, key2)
    
    @patch('data.dynamic_data_manager.requests.get')
    def test_api_fetch_success(self, mock_get):
        """Test successful API fetch."""
        from data.dynamic_data_manager import DynamicDataManager
        
        # Mock successful API response
        mock_response = Mock()
        mock_response.json.return_value = self.sample_data
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        manager = DynamicDataManager(self.mock_db_path)
        result = manager._fetch_from_api({'league_id': 3, 'limit': 10})
        
        self.assertEqual(result, self.sample_data)
        mock_get.assert_called_once()
    
    @patch('data.dynamic_data_manager.requests.get')
    def test_api_fetch_connection_error(self, mock_get):
        """Test API fetch with connection error."""
        from data.dynamic_data_manager import DynamicDataManager
        
        # Mock connection error
        mock_get.side_effect = ConnectionError("Connection failed")
        
        manager = DynamicDataManager(self.mock_db_path)
        result = manager._fetch_from_api({'league_id': 3, 'limit': 10})
        
        self.assertEqual(result, [])

class TestVisualization(TestBase):
    """Test visualization functionality."""
    
    def setUp(self):
        super().setUp()
        from visualization.auto_visualizer import AutoVisualizationEngine
        self.visualizer = AutoVisualizationEngine()
    
    def test_available_chart_types(self):
        """Test available chart types."""
        chart_types = self.visualizer.get_available_chart_types()
        
        expected_types = [
            'bar_chart', 'scatter_plot', 'line_chart', 'pie_chart',
            'heatmap', 'radar_chart', 'histogram', 'box_plot', 'bubble_chart'
        ]
        
        for chart_type in expected_types:
            self.assertIn(chart_type, chart_types)
    
    def test_bar_chart_creation(self):
        """Test bar chart creation."""
        suggestion = {
            'type': 'bar_chart',
            'parameters': {
                'x_axis': 'player_name',
                'y_axis': 'goals',
                'title': 'Top Goal Scorers'
            }
        }
        
        fig = self.visualizer.create_from_suggestion(suggestion, self.sample_data)
        self.assertIsNotNone(fig)
    
    def test_scatter_plot_creation(self):
        """Test scatter plot creation."""
        suggestion = {
            'type': 'scatter_plot',
            'parameters': {
                'x_axis': 'goals',
                'y_axis': 'assists',
                'title': 'Goals vs Assists'
            }
        }
        
        fig = self.visualizer.create_from_suggestion(suggestion, self.sample_data)
        self.assertIsNotNone(fig)
    
    def test_chart_type_suggestion(self):
        """Test chart type suggestion based on query context."""
        # Test comparison query
        chart_type = self.visualizer.suggest_best_chart_type(
            self.sample_data, "Compare the best players"
        )
        self.assertIn(chart_type, ['scatter_plot', 'bar_chart'])
        
        # Test distribution query
        chart_type = self.visualizer.suggest_best_chart_type(
            self.sample_data, "Show the distribution of goals"
        )
        self.assertEqual(chart_type, 'histogram')

class TestPerformance(TestBase):
    """Test performance optimization."""
    
    def setUp(self):
        super().setUp()
        from utils.performance import PerformanceOptimizer
        self.optimizer = PerformanceOptimizer()
    
    def test_cached_result(self):
        """Test caching functionality."""
        call_count = 0
        
        @self.optimizer.cached_result(ttl_seconds=60)
        def expensive_function(x):
            nonlocal call_count
            call_count += 1
            return x * 2
        
        # First call should execute function
        result1 = expensive_function(5)
        self.assertEqual(result1, 10)
        self.assertEqual(call_count, 1)
        
        # Second call should use cache
        result2 = expensive_function(5)
        self.assertEqual(result2, 10)
        self.assertEqual(call_count, 1)  # Should not increment
    
    def test_dataframe_optimization(self):
        """Test DataFrame optimization."""
        # Create a large DataFrame with inefficient types
        df = pd.DataFrame({
            'id': [1, 2, 3, 4, 5] * 1000,
            'category': ['A', 'B', 'C', 'D', 'E'] * 1000,
            'value': [1.0, 2.0, 3.0, 4.0, 5.0] * 1000
        })
        
        original_memory = df.memory_usage(deep=True).sum()
        optimized_df = self.optimizer.optimize_dataframe(df)
        optimized_memory = optimized_df.memory_usage(deep=True).sum()
        
        # Should use less memory
        self.assertLess(optimized_memory, original_memory)
    
    def test_performance_profiling(self):
        """Test performance profiling."""
        @self.optimizer.profile_function
        def test_function():
            time.sleep(0.01)  # Simulate work
            return "done"
        
        result = test_function()
        self.assertEqual(result, "done")
        
        # Check that metrics were recorded
        self.assertGreater(len(self.optimizer.metrics), 0)
        self.assertEqual(self.optimizer.metrics[-1].operation, 'test_function')

class TestErrorHandling(TestBase):
    """Test error handling functionality."""
    
    def setUp(self):
        super().setUp()
        from utils.error_handler import ErrorHandler
        self.error_handler = ErrorHandler()
    
    def test_error_handling(self):
        """Test error handling and logging."""
        try:
            raise ValueError("Test error")
        except Exception as e:
            error_info = self.error_handler.handle_error(e, "test_context")
            
            self.assertEqual(error_info['error_type'], 'ValueError')
            self.assertEqual(error_info['error_message'], 'Test error')
            self.assertEqual(error_info['context'], 'test_context')
            self.assertIn('user_message', error_info)
    
    def test_user_friendly_messages(self):
        """Test user-friendly error messages."""
        error_messages = {
            ConnectionError: "Unable to connect to the data source",
            TimeoutError: "Request timed out",
            ValueError: "Invalid input provided",
            KeyError: "Required data not found"
        }
        
        for error_type, expected_message in error_messages.items():
            error = error_type("Test message")
            user_message = self.error_handler._get_user_friendly_message(error)
            self.assertIn(expected_message, user_message)

class TestIntegration(TestBase):
    """Integration tests."""
    
    def setUp(self):
        super().setUp()
        # Set up test environment
        os.environ['GEMINI_API_KEY'] = 'test_key'
    
    @patch('ai.self_sufficient_ai_engine.genai')
    @patch('data.dynamic_data_manager.requests.get')
    def test_end_to_end_query_processing(self, mock_get, mock_genai):
        """Test end-to-end query processing."""
        # Mock API response
        mock_response = Mock()
        mock_response.json.return_value = self.sample_data
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        # Mock AI response
        mock_ai_response = Mock()
        mock_ai_response.text = '{"analysis": "Test analysis", "insights": ["Test insight"]}'
        mock_genai.GenerativeModel.return_value.generate_content.return_value = mock_ai_response
        
        from ai.self_sufficient_ai_engine import SelfSufficientAIEngine
        
        engine = SelfSufficientAIEngine()
        result = engine.process_query(self.sample_query)
        
        self.assertTrue(result['success'])
        self.assertIn('data', result)
        self.assertIn('analysis', result)

if __name__ == '__main__':
    # Run tests
    unittest.main(verbosity=2)
