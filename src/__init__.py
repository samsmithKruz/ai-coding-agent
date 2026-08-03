"""AI Coding Agent - Main package"""

from .config import Config, get_config
from .agent import Agent, run_agent
from .utils.logger import setup_logger, get_logger
from .utils.display import (
    console, print_header, print_success, print_error,
    print_warning, print_info, print_step
)

__version__ = "0.1.0"

__all__ = [
    'Agent', 'run_agent',
    'Config', 'get_config',
    'setup_logger', 'get_logger',
    'console', 'print_header', 'print_success', 'print_error',
    'print_warning', 'print_info', 'print_step'
]