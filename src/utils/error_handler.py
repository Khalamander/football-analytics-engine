"""
Comprehensive error handling and logging utilities for Football Analytics Engine
"""
import logging
import traceback
import functools
from typing import Any, Callable, Optional, Dict, Union
from datetime import datetime
import json
from pathlib import Path

class ErrorHandler:
    """Centralized error handling and logging."""
    
    def __init__(self, log_file: str = "logs/error.log"):
        """Initialize error handler with logging configuration."""
        self.log_file = log_file
        self._setup_logging()
    
    def _setup_logging(self):
        """Setup logging configuration."""
        # Create logs directory if it doesn't exist
        Path(self.log_file).parent.mkdir(parents=True, exist_ok=True)
        
        # Configure logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger(__name__)
    
    def handle_error(self, error: Exception, context: str = "", 
                    user_message: str = None, log_level: int = logging.ERROR) -> Dict[str, Any]:
        """Handle and log errors with context."""
        error_info = {
            'timestamp': datetime.now().isoformat(),
            'error_type': type(error).__name__,
            'error_message': str(error),
            'context': context,
            'traceback': traceback.format_exc(),
            'user_message': user_message or self._get_user_friendly_message(error)
        }
        
        # Log the error
        self.logger.log(log_level, f"Error in {context}: {error}")
        self.logger.debug(f"Full traceback: {traceback.format_exc()}")
        
        return error_info
    
    def _get_user_friendly_message(self, error: Exception) -> str:
        """Convert technical errors to user-friendly messages."""
        error_messages = {
            'ConnectionError': "Unable to connect to the data source. Please check your internet connection.",
            'TimeoutError': "Request timed out. Please try again.",
            'ValueError': "Invalid input provided. Please check your query and try again.",
            'KeyError': "Required data not found. Please try a different query.",
            'JSONDecodeError': "Failed to parse response. Please try again.",
            'FileNotFoundError': "Required file not found. Please check your installation.",
            'PermissionError': "Permission denied. Please check file permissions.",
            'MemoryError': "Insufficient memory. Please try with fewer data points.",
            'AttributeError': "Configuration error. Please check your settings.",
            'ImportError': "Missing dependency. Please install required packages."
        }
        
        return error_messages.get(type(error).__name__, 
                                "An unexpected error occurred. Please try again.")
    
    def log_performance(self, operation: str, duration: float, 
                       additional_info: Dict[str, Any] = None):
        """Log performance metrics."""
        info = {
            'operation': operation,
            'duration_seconds': duration,
            'timestamp': datetime.now().isoformat()
        }
        
        if additional_info:
            info.update(additional_info)
        
        self.logger.info(f"Performance: {operation} took {duration:.2f}s")
        self.logger.debug(f"Performance details: {json.dumps(info, indent=2)}")
    
    def log_data_quality(self, quality_score: float, details: Dict[str, Any]):
        """Log data quality metrics."""
        self.logger.info(f"Data quality score: {quality_score:.1f}%")
        self.logger.debug(f"Data quality details: {json.dumps(details, indent=2)}")
    
    def log_api_call(self, endpoint: str, method: str, status_code: int, 
                    duration: float, response_size: int = None):
        """Log API call details."""
        info = {
            'endpoint': endpoint,
            'method': method,
            'status_code': status_code,
            'duration_seconds': duration,
            'response_size_bytes': response_size,
            'timestamp': datetime.now().isoformat()
        }
        
        if status_code >= 400:
            self.logger.warning(f"API call failed: {method} {endpoint} - {status_code}")
        else:
            self.logger.info(f"API call: {method} {endpoint} - {status_code} ({duration:.2f}s)")
        
        self.logger.debug(f"API call details: {json.dumps(info, indent=2)}")

def error_handler(context: str = "", user_message: str = None, 
                 reraise: bool = False, return_default: Any = None):
    """Decorator for automatic error handling."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                handler = ErrorHandler()
                error_info = handler.handle_error(e, context, user_message)
                
                if reraise:
                    raise
                
                if return_default is not None:
                    return return_default
                
                # Return error info for functions that expect it
                return {
                    'success': False,
                    'error': error_info['user_message'],
                    'error_details': error_info
                }
        
        return wrapper
    return decorator

def performance_monitor(operation_name: str = None):
    """Decorator for performance monitoring."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = datetime.now()
            operation = operation_name or func.__name__
            
            try:
                result = func(*args, **kwargs)
                
                # Log successful operation
                duration = (datetime.now() - start_time).total_seconds()
                handler = ErrorHandler()
                handler.log_performance(operation, duration)
                
                return result
                
            except Exception as e:
                # Log failed operation
                duration = (datetime.now() - start_time).total_seconds()
                handler = ErrorHandler()
                handler.log_performance(operation, duration, {'error': str(e)})
                raise
        
        return wrapper
    return decorator

# Global error handler instance
error_handler_instance = ErrorHandler()
