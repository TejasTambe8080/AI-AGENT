"""
Configuration Manager Module
Purpose: Load and manage application configuration from .env file
Author: AI Automation Engineer
Date: 2024
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from dataclasses import dataclass
from typing import Optional, Dict, Any
import json


@dataclass
class PathConfig:
    """Configuration for file paths"""
    data_path: str
    output_path: str
    report_path: str
    log_path: str
    chart_path: str
    ai_summary_path: str
    config_path: str
    
    def __post_init__(self):
        """Create directories if they don't exist"""
        for path in [self.data_path, self.output_path, self.report_path, 
                    self.log_path, self.chart_path, self.ai_summary_path,
                    self.config_path]:
            Path(path).mkdir(parents=True, exist_ok=True)


@dataclass
class BusinessRulesConfig:
    """Business rules thresholds"""
    sales_target_threshold: float = 80.0
    collections_target_threshold: float = 85.0
    construction_delay_threshold: int = 15
    cost_overrun_threshold: float = 10.0
    overdue_days_threshold: int = 30


@dataclass
class AIConfig:
    """AI/LLM Configuration"""
    api_key: Optional[str] = None
    model: str = "gpt-4-turbo-preview"
    temperature: float = 0.3
    max_tokens: int = 2000
    enable_ai_summary: bool = True


@dataclass
class LoggingConfig:
    """Logging configuration"""
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    file_size_mb: int = 10
    backup_count: int = 5


class ConfigManager:
    """
    Configuration Manager class
    Loads and manages all application configuration
    """
    
    def __init__(self, env_file: str = ".env"):
        """
        Initialize configuration manager
        
        Args:
            env_file: Path to .env file
        """
        self.env_file = env_file
        self._load_env()
        self._init_configs()
    
    def _load_env(self):
        """Load environment variables from .env file"""
        if Path(self.env_file).exists():
            load_dotenv(self.env_file)
        else:
            # Create default .env file if not exists
            self._create_default_env()
    
    def _create_default_env(self):
        """Create default .env file"""
        default_env = """
# OpenAI API Configuration
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4-turbo-preview

# Data Paths
DATA_PATH=./data/
OUTPUT_PATH=./output/
REPORT_PATH=./output/reports/
CHART_PATH=./output/charts/
AI_SUMMARY_PATH=./output/ai_summaries/
LOG_PATH=./logs/

# Logging Configuration
LOG_LEVEL=INFO
LOG_FORMAT=%(asctime)s - %(name)s - %(levelname)s - %(message)s

# Business Rules Configuration
SALES_TARGET_THRESHOLD=80
COLLECTIONS_TARGET_THRESHOLD=85
CONSTRUCTION_DELAY_THRESHOLD=15
COST_OVERUN_THRESHOLD=10
OVERDUE_DAYS_THRESHOLD=30

# Output Settings
GENERATE_AI_SUMMARY=True
GENERATE_CHARTS=True
EXPORT_EXCEL=True
GENERATE_DASHBOARD=False
"""
        with open(self.env_file, 'w') as f:
            f.write(default_env)
        load_dotenv(self.env_file)
    
    def _init_configs(self):
        """Initialize all configuration objects"""
        # Path configurations
        self.paths = PathConfig(
            data_path=os.getenv('DATA_PATH', './data/'),
            output_path=os.getenv('OUTPUT_PATH', './output/'),
            report_path=os.getenv('REPORT_PATH', './output/reports/'),
            log_path=os.getenv('LOG_PATH', './logs/'),
            chart_path=os.getenv('CHART_PATH', './output/charts/'),
            ai_summary_path=os.getenv('AI_SUMMARY_PATH', './output/ai_summaries/'),
            config_path='./config/'
        )
        
        # Business rules
        self.business_rules = BusinessRulesConfig(
            sales_target_threshold=float(os.getenv('SALES_TARGET_THRESHOLD', 80.0)),
            collections_target_threshold=float(os.getenv('COLLECTIONS_TARGET_THRESHOLD', 85.0)),
            construction_delay_threshold=int(os.getenv('CONSTRUCTION_DELAY_THRESHOLD', 15)),
            cost_overrun_threshold=float(os.getenv('COST_OVERUN_THRESHOLD', 10.0)),
            overdue_days_threshold=int(os.getenv('OVERDUE_DAYS_THRESHOLD', 30))
        )
        
        # AI Configuration
        self.ai = AIConfig(
            api_key=os.getenv('OPENAI_API_KEY'),
            model=os.getenv('OPENAI_MODEL', 'gpt-4-turbo-preview'),
            enable_ai_summary=os.getenv('GENERATE_AI_SUMMARY', 'True').lower() == 'true'
        )
        
        # Logging Configuration
        self.logging = LoggingConfig(
            level=os.getenv('LOG_LEVEL', 'INFO'),
            format=os.getenv('LOG_FORMAT', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        )
        
        # Output flags
        self.generate_charts = os.getenv('GENERATE_CHARTS', 'True').lower() == 'true'
        self.export_excel = os.getenv('EXPORT_EXCEL', 'True').lower() == 'true'
        self.generate_dashboard = os.getenv('GENERATE_DASHBOARD', 'False').lower() == 'true'
    
    def get_input_files(self) -> Dict[str, str]:
        """Get dictionary of input file names"""
        return {
            'sales': 'AI_Assignment_Input_1_Sales_SANITIZED.xlsx',
            'construction': 'AI_Assignment_Input_2_Construction_Tracking.xlsx',
            'collections': 'AI_Assignment_Input_3_Collections_Tracker.xlsx',
            'aop': 'AI_Assignment_Input_4_AOP_Targets.xlsx'
        }
    
    def get_required_fields(self) -> Dict[str, list]:
        """Get required fields for each input file"""
        return {
            'sales': ['Project', 'Tower', 'Unit', 'Customer Name', 'Booking Value', 'Payment Received', 'Status'],
            'construction': ['Project', 'Tower', 'Milestone', 'Planned Date', 'Actual Progress', 'Delay Reason'],
            'collections': ['Project', 'Customer Code', 'Milestone', 'Amount Collected', 'Outstanding', 'Due Date'],
            'aop': ['Project', 'Metric', 'Target Value', 'Month']
        }
    
    def get_linking_fields(self) -> Dict[str, list]:
        """Get fields used for linking datasets"""
        return {
            'primary': ['Project', 'Tower', 'Unit'],
            'secondary': ['Customer Code', 'Customer Name'],
            'tertiary': ['Milestone', 'Month']
        }


# Global config instance
config = ConfigManager()