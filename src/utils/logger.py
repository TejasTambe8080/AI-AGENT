"""
Logger Configuration Module
Purpose: Setup centralized logging for the entire application
Author: AI Automation Engineer
Date: 2024
"""

import logging
import sys
from pathlib import Path
from datetime import datetime
import os
from logging.handlers import RotatingFileHandler


class Logger:
    """
    Centralized logger configuration class
    Implements Singleton pattern to ensure single logger instance
    """
    
    _instance = None
    _loggers = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Logger, cls).__new__(cls)
            cls._instance._setup_logging()
        return cls._instance
    
    def _setup_logging(self):
        """Setup logging configuration with file and console handlers"""
        
        # Create logs directory if it doesn't exist
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        
        # Create log filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = log_dir / f"godrej_automation_{timestamp}.log"
        
        # Configure root logger
        self.root_logger = logging.getLogger()
        self.root_logger.setLevel(logging.INFO)
        
        # Remove existing handlers
        for handler in self.root_logger.handlers[:]:
            self.root_logger.removeHandler(handler)
        
        # Create formatters
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(console_formatter)
        self.root_logger.addHandler(console_handler)
        
        # File handler with rotation
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(file_formatter)
        self.root_logger.addHandler(file_handler)
        
        # Log startup message
        self.root_logger.info("="*80)
        self.root_logger.info("GODREJ PROPERTIES - AI SITE PERFORMANCE & CASH FLOW AGENT")
        self.root_logger.info(f"Log file: {log_file}")
        self.root_logger.info("="*80)
    
    def get_logger(self, name):
        """Get or create a logger instance for a specific module"""
        if name not in self._loggers:
            self._loggers[name] = logging.getLogger(name)
        return self._loggers[name]
    
    def info(self, message):
        """Log info message"""
        self.root_logger.info(message)
    
    def debug(self, message):
        """Log debug message"""
        self.root_logger.debug(message)
    
    def warning(self, message):
        """Log warning message"""
        self.root_logger.warning(message)
    
    def error(self, message):
        """Log error message"""
        self.root_logger.error(message)
    
    def critical(self, message):
        """Log critical message"""
        self.root_logger.critical(message)


# Global logger instance
logger = Logger()

# Convenience functions
def get_logger(name):
    """Get logger for a specific module"""
    return logger.get_logger(name)

def log_info(message):
    """Log info message"""
    logger.info(message)

def log_error(message):
    """Log error message"""
    logger.error(message)

def log_warning(message):
    """Log warning message"""
    logger.warning(message)

def log_debug(message):
    """Log debug message"""
    logger.debug(message)