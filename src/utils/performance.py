"""
Performance optimization utilities for Football Analytics Engine
"""
import time
import functools
import asyncio
import concurrent.futures
from typing import Any, Callable, List, Dict, Optional, Union
import pandas as pd
import numpy as np
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

@dataclass
class PerformanceMetrics:
    """Performance metrics container."""
    operation: str
    duration: float
    memory_usage: Optional[float] = None
    data_size: Optional[int] = None
    cache_hit: bool = False
    error: Optional[str] = None

class PerformanceOptimizer:
    """Performance optimization utilities."""
    
    def __init__(self):
        """Initialize performance optimizer."""
        self.metrics: List[PerformanceMetrics] = []
        self.cache = {}
        self.cache_ttl = {}
    
    def cached_result(self, ttl_seconds: int = 3600):
        """Decorator for caching function results."""
        def decorator(func: Callable) -> Callable:
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                # Create cache key
                cache_key = f"{func.__name__}_{hash(str(args) + str(sorted(kwargs.items())))}"
                
                # Check if cached result exists and is still valid
                if cache_key in self.cache:
                    if time.time() - self.cache_ttl.get(cache_key, 0) < ttl_seconds:
                        logger.debug(f"Cache hit for {func.__name__}")
                        return self.cache[cache_key]
                
                # Execute function and cache result
                result = func(*args, **kwargs)
                self.cache[cache_key] = result
                self.cache_ttl[cache_key] = time.time()
                
                logger.debug(f"Cached result for {func.__name__}")
                return result
            
            return wrapper
        return decorator
    
    def parallel_processing(self, data: List[Any], func: Callable, 
                          max_workers: int = 4, chunk_size: int = 100) -> List[Any]:
        """Process data in parallel using ThreadPoolExecutor."""
        if len(data) <= chunk_size:
            return [func(item) for item in data]
        
        results = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Split data into chunks
            chunks = [data[i:i + chunk_size] for i in range(0, len(data), chunk_size)]
            
            # Submit chunks for processing
            future_to_chunk = {
                executor.submit(self._process_chunk, chunk, func): chunk 
                for chunk in chunks
            }
            
            # Collect results
            for future in concurrent.futures.as_completed(future_to_chunk):
                try:
                    chunk_results = future.result()
                    results.extend(chunk_results)
                except Exception as e:
                    logger.error(f"Error processing chunk: {e}")
        
        return results
    
    def _process_chunk(self, chunk: List[Any], func: Callable) -> List[Any]:
        """Process a chunk of data."""
        return [func(item) for item in chunk]
    
    def optimize_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Optimize DataFrame memory usage and performance."""
        original_memory = df.memory_usage(deep=True).sum()
        
        # Convert object columns to category if they have low cardinality
        for col in df.select_dtypes(include=['object']).columns:
            if df[col].nunique() / len(df) < 0.5:  # Less than 50% unique values
                df[col] = df[col].astype('category')
        
        # Convert integer columns to appropriate types
        for col in df.select_dtypes(include=['int64']).columns:
            if df[col].min() >= 0:
                if df[col].max() < 255:
                    df[col] = df[col].astype('uint8')
                elif df[col].max() < 65535:
                    df[col] = df[col].astype('uint16')
                elif df[col].max() < 4294967295:
                    df[col] = df[col].astype('uint32')
        
        # Convert float columns to appropriate types
        for col in df.select_dtypes(include=['float64']).columns:
            df[col] = pd.to_numeric(df[col], downcast='float')
        
        optimized_memory = df.memory_usage(deep=True).sum()
        reduction = (original_memory - optimized_memory) / original_memory * 100
        
        logger.info(f"DataFrame optimized: {reduction:.1f}% memory reduction")
        return df
    
    def batch_process(self, data: List[Any], batch_size: int = 1000) -> List[Any]:
        """Process data in batches to avoid memory issues."""
        results = []
        for i in range(0, len(data), batch_size):
            batch = data[i:i + batch_size]
            # Process batch here
            results.extend(batch)
        return results
    
    def profile_function(self, func: Callable) -> Callable:
        """Decorator to profile function performance."""
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            start_memory = self._get_memory_usage()
            
            try:
                result = func(*args, **kwargs)
                
                duration = time.time() - start_time
                end_memory = self._get_memory_usage()
                memory_usage = end_memory - start_memory
                
                # Record metrics
                metrics = PerformanceMetrics(
                    operation=func.__name__,
                    duration=duration,
                    memory_usage=memory_usage
                )
                self.metrics.append(metrics)
                
                logger.info(f"Function {func.__name__} completed in {duration:.2f}s")
                return result
                
            except Exception as e:
                duration = time.time() - start_time
                metrics = PerformanceMetrics(
                    operation=func.__name__,
                    duration=duration,
                    error=str(e)
                )
                self.metrics.append(metrics)
                raise
        
        return wrapper
    
    def _get_memory_usage(self) -> float:
        """Get current memory usage in MB."""
        try:
            import psutil
            process = psutil.Process()
            return process.memory_info().rss / 1024 / 1024  # Convert to MB
        except ImportError:
            return 0.0
    
    def get_performance_report(self) -> Dict[str, Any]:
        """Get performance report from collected metrics."""
        if not self.metrics:
            return {"message": "No performance metrics collected"}
        
        total_operations = len(self.metrics)
        total_duration = sum(m.duration for m in self.metrics)
        avg_duration = total_duration / total_operations
        
        # Group by operation
        operation_stats = {}
        for metric in self.metrics:
            op = metric.operation
            if op not in operation_stats:
                operation_stats[op] = {
                    'count': 0,
                    'total_duration': 0,
                    'avg_duration': 0,
                    'errors': 0
                }
            
            operation_stats[op]['count'] += 1
            operation_stats[op]['total_duration'] += metric.duration
            if metric.error:
                operation_stats[op]['errors'] += 1
        
        # Calculate averages
        for op in operation_stats:
            stats = operation_stats[op]
            stats['avg_duration'] = stats['total_duration'] / stats['count']
        
        return {
            'total_operations': total_operations,
            'total_duration': total_duration,
            'avg_duration': avg_duration,
            'operation_stats': operation_stats,
            'cache_size': len(self.cache)
        }
    
    def clear_cache(self):
        """Clear the performance cache."""
        self.cache.clear()
        self.cache_ttl.clear()
        logger.info("Performance cache cleared")

# Global performance optimizer instance
performance_optimizer = PerformanceOptimizer()

# Convenience decorators
def cached(ttl_seconds: int = 3600):
    """Convenience decorator for caching."""
    return performance_optimizer.cached_result(ttl_seconds)

def profiled(func: Callable) -> Callable:
    """Convenience decorator for profiling."""
    return performance_optimizer.profile_function(func)
