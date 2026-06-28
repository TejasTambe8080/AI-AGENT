"""
Godrej Properties - AI Site Performance & Cash Flow Agent
Enterprise Solution for Automated Monthly Performance Review

Author: AI Automation Engineer
Version: 1.0.0
"""

__version__ = "1.0.0"
__author__ = "AI Automation Engineer"
__description__ = "AI-powered site performance and cash flow analysis agent"

from src.utils.logger import logger, get_logger
from src.utils.config_manager import config

__all__ = [
    'logger',
    'get_logger',
    'config'
]