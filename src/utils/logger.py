"""Logging utility for the AI Coding Agent"""

import logging
import sys
from pathlib import Path

# Global logger instance
_logger = None

def setup_logger(log_file=None, level="INFO"):
    """
    Set up the logging system.
    
    Args:
        log_file: Path to log file (optional)
        level: Logging level (DEBUG, INFO, WARNING, ERROR)
    """
    global _logger
    
    # Convert string level to logging level
    log_level = getattr(logging, level.upper(), logging.INFO)
    
    # Create logger
    _logger = logging.getLogger("ai_coding_agent")
    _logger.setLevel(log_level)
    _logger.handlers.clear()  # Remove existing handlers
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler (always present)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    _logger.addHandler(console_handler)
    
    # File handler (if log_file provided)
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(log_level)
        file_handler.setFormatter(formatter)
        _logger.addHandler(file_handler)
    
    return _logger

def get_logger():
    """Get the global logger instance."""
    global _logger
    if _logger is None:
        # Fallback: set up basic logger
        setup_logger()
    return _logger

def debug(msg):
    """Log debug message."""
    get_logger().debug(msg)

def info(msg):
    """Log info message."""
    get_logger().info(msg)

def warning(msg):
    """Log warning message."""
    get_logger().warning(msg)

def error(msg):
    """Log error message."""
    get_logger().error(msg)

def critical(msg):
    """Log critical message."""
    get_logger().critical(msg)