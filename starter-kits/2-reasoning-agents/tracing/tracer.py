"""
Tracing utilities for observability
Uses Azure Monitor and OpenTelemetry
"""
from functools import wraps
from typing import Callable, Any
from loguru import logger
import time


def trace_operation(operation_name: str):
    """
    Decorator to trace an operation
    
    Args:
        operation_name: Name of the operation to trace
    
    Example:
        @trace_operation("agent_execution")
        async def my_agent_function():
            pass
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def async_wrapper(*args, **kwargs) -> Any:
            start_time = time.time()
            
            logger.debug(f"🔍 Starting trace: {operation_name}")
            
            try:
                # In production, create OpenTelemetry span here
                # from opentelemetry import trace
                # tracer = trace.get_tracer(__name__)
                # with tracer.start_as_current_span(operation_name):
                
                result = await func(*args, **kwargs)
                
                duration = time.time() - start_time
                logger.debug(f"✓ Trace completed: {operation_name} ({duration:.2f}s)")
                
                return result
                
            except Exception as e:
                duration = time.time() - start_time
                logger.error(f"❌ Trace failed: {operation_name} ({duration:.2f}s) - {e}")
                raise
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs) -> Any:
            start_time = time.time()
            
            logger.debug(f"🔍 Starting trace: {operation_name}")
            
            try:
                result = func(*args, **kwargs)
                
                duration = time.time() - start_time
                logger.debug(f"✓ Trace completed: {operation_name} ({duration:.2f}s)")
                
                return result
                
            except Exception as e:
                duration = time.time() - start_time
                logger.error(f"❌ Trace failed: {operation_name} ({duration:.2f}s) - {e}")
                raise
        
        # Return appropriate wrapper based on whether function is async
        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator


class TracingContext:
    """
    Context manager for grouped tracing operations
    """
    
    def __init__(self, context_name: str):
        """
        Initialize tracing context
        
        Args:
            context_name: Name for this tracing context
        """
        self.context_name = context_name
        self.start_time = None
    
    def __enter__(self):
        """Enter context"""
        self.start_time = time.time()
        logger.debug(f"🔍 Entering context: {self.context_name}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context"""
        duration = time.time() - self.start_time
        
        if exc_type is None:
            logger.debug(f"✓ Context completed: {self.context_name} ({duration:.2f}s)")
        else:
            logger.error(f"❌ Context failed: {self.context_name} ({duration:.2f}s)")
        
        return False  # Don't suppress exceptions
