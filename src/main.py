"""
Main Application Module
Purpose: Orchestrate the entire workflow
Author: AI Automation Engineer
Date: 2024
"""

import sys
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.logger import get_logger, logger
from src.utils.config_manager import config
from src.data.data_loader import DataLoader
from src.data.data_cleaning import DataCleaner
from src.data.data_validation import DataValidator
from src.data.data_linking import DataLinker
from src.analysis.sales_analysis import SalesAnalyzer
from src.analysis.collections_analysis import CollectionsAnalyzer
from src.analysis.construction_analysis import ConstructionAnalyzer
from src.analysis.cashflow_analysis import CashFlowAnalyzer
from src.rules.rule_engine import RuleEngine
from src.reporting.report_generator import ReportGenerator
from src.ai.ai_summary import AISummaryGenerator
from src.ai.email_generator import EmailGenerator

# Get module logger
log = get_logger(__name__)


class GodrejPerformanceAgent:
    """
    Main application class for Godrej Properties AI Performance Agent
    """
    
    def __init__(self):
        """Initialize the application"""
        self.start_time = datetime.now()
        log.info("=" * 80)
        log.info("GODREJ PROPERTIES - AI SITE PERFORMANCE & CASH FLOW AGENT")
        log.info(f"Started at: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        log.info("=" * 80)
        
        # Initialize components
        self.data_loader = None
        self.data_cleaner = None
        self.data_validator = None
        self.data_linker = None
        self.sales_analyzer = None
        self.collections_analyzer = None
        self.construction_analyzer = None
        self.cashflow_analyzer = None
        self.rule_engine = None
        self.report_generator = None
        self.ai_summary_generator = None
        self.email_generator = None
        
        # Data storage
        self.raw_data = {}
        self.cleaned_data = {}
        self.validation_results = {}
        self.linked_data = {}
        self.analysis_results = {}
        self.rule_results = {}
        self.reports = {}
        self.summaries = {}
        self.emails = {}
    
    def initialize_components(self):
        """Initialize all components"""
        log.info("Initializing components...")
        
        self.data_loader = DataLoader()
        self.data_cleaner = DataCleaner()
        self.data_validator = DataValidator()
        self.data_linker = DataLinker()
        self.sales_analyzer = SalesAnalyzer()
        self.collections_analyzer = CollectionsAnalyzer()
        self.construction_analyzer = ConstructionAnalyzer()
        self.cashflow_analyzer = CashFlowAnalyzer()
        self.rule_engine = RuleEngine()
        self.report_generator = ReportGenerator()
        self.ai_summary_generator = AISummaryGenerator()
        self.email_generator = EmailGenerator()
        
        log.info("All components initialized successfully")
    
    def load_data(self) -> bool:
        """
        Load all input data
        
        Returns:
            True if successful, False otherwise
        """
        log.info("Step 1: Loading data...")
        
        try:
            # Load all files
            self.raw_data = self.data_loader.load_all_files()
            
            # Check if all files loaded successfully
            file_status = self.data_loader.get_file_status()
            failed_files = [key for key, status in file_status.items() if status != 'SUCCESS']
            
            if failed_files:
                log.warning(f"Failed to load files: {failed_files}")
                return False
            
            log.info(f"Loaded {len(self.raw_data)} files successfully")
            return True
            
        except Exception as e:
            log.error(f"Error loading data: {str(e)}")
            return False
    
    def clean_data(self) -> bool:
        """
        Clean all loaded data
        
        Returns:
            True if successful, False otherwise
        """
        log.info("Step 2: Cleaning data...")
        
        try:
            self.cleaned_data = self.data_cleaner.clean_all_data(self.raw_data)
            log.info("Data cleaning completed successfully")
            return True
            
        except Exception as e:
            log.error(f"Error cleaning data: {str(e)}")
            return False
    
    def validate_data(self) -> bool:
        """
        Validate all cleaned data
        
        Returns:
            True if successful, False otherwise
        """
        log.info("Step 3: Validating data...")
        
        try:
            self.validation_results = self.data_validator.validate_all_data(self.cleaned_data)
            
            # Log validation results
            for key, result in self.validation_results.items():
                status = result.get('status', 'UNKNOWN')
                issues = len(result.get('issues', []))
                warnings = len(result.get('warnings', []))
                
                if status == 'CRITICAL':
                    log.warning(f"Validation for {key}: {status} (Issues: {issues}, Warnings: {warnings})")
                elif status == 'WARNING':
                    log.warning(f"Validation for {key}: {status} (Warnings: {warnings})")
                else:
                    log.info(f"Validation for {key}: PASS")
            
            log.info("Data validation completed successfully")
            return True
            
        except Exception as e:
            log.error(f"Error validating data: {str(e)}")
            return False
    
    def link_data(self) -> bool:
        """
        Link all data across datasets
        
        Returns:
            True if successful, False otherwise
        """
        log.info("Step 4: Linking data...")
        
        try:
            self.linked_data = self.data_linker.link_all_data(self.cleaned_data)
            
            # Log linking results
            for key, df in self.linked_data.items():
                log.info(f"Linked dataset '{key}': {len(df)} rows")
            
            log.info("Data linking completed successfully")
            return True
            
        except Exception as e:
            log.error(f"Error linking data: {str(e)}")
            return False
    
    def analyze_data(self) -> bool:
        """
        Analyze all data
        
        Returns:
            True if successful, False otherwise
        """
        log.info("Step 5: Analyzing data...")
        
        try:
            # Sales analysis
            sales_df = self.cleaned_data.get('sales', pd.DataFrame())
            aop_df = self.cleaned_data.get('aop', pd.DataFrame())
            self.analysis_results['sales'] = self.sales_analyzer.analyze_sales(sales_df, aop_df)
            
            # Collections analysis
            collections_df = self.cleaned_data.get('collections', pd.DataFrame())
            self.analysis_results['collections'] = self.collections_analyzer.analyze_collections(collections_df, aop_df)
            
            # Construction analysis
            construction_df = self.cleaned_data.get('construction', pd.DataFrame())
            self.analysis_results['construction'] = self.construction_analyzer.analyze_construction(construction_df, aop_df)
            
            # Cash flow analysis
            self.analysis_results['cashflow'] = self.cashflow_analyzer.analyze_cashflow(collections_df, construction_df, aop_df)
            
            log.info("Data analysis completed successfully")
            return True
            
        except Exception as e:
            log.error(f"Error analyzing data: {str(e)}")
            return False
    
    def apply_rules(self) -> bool:
        """
        Apply business rules
        
        Returns:
            True if successful, False otherwise
        """
        log.info("Step 6: Applying business rules...")
        
        try:
            self.rule_results = self.rule_engine.execute_all_rules(self.cleaned_data, self.analysis_results)
            
            # Log rule results
            summary = self.rule_results.get('rule_results', {}).get('summary', {})
            log.info(f"Rule execution completed. Violations: {summary.get('total_violations', 0)}")
            log.info(f"  Critical: {summary.get('critical_violations', 0)}")
            log.info(f"  High: {summary.get('high_violations', 0)}")
            log.info(f"  Medium: {summary.get('medium_violations', 0)}")
            
            return True
            
        except Exception as e:
            log.error(f"Error applying rules: {str(e)}")
            return False
    
    def generate_reports(self) -> bool:
        """
        Generate all reports
        
        Returns:
            True if successful, False otherwise
        """
        log.info("Step 7: Generating reports...")
        
        try:
            self.reports = self.report_generator.generate_all_reports(
                self.cleaned_data, 
                self.analysis_results, 
                self.rule_results
            )
            
            log.info(f"Generated {len(self.reports)} reports")
            for report_type, report_path in self.reports.items():
                if isinstance(report_path, dict):
                    log.info(f"  {report_type}: Multiple files generated")
                    for key, path in report_path.items():
                        log.info(f"    {key}: {path}")
                else:
                    log.info(f"  {report_type}: {report_path}")
            
            return True
            
        except Exception as e:
            log.error(f"Error generating reports: {str(e)}")
            return False
    
    def generate_summaries(self) -> bool:
        """
        Generate AI summaries
        
        Returns:
            True if successful, False otherwise
        """
        log.info("Step 8: Generating AI summaries...")
        
        try:
            self.summaries = self.ai_summary_generator.generate_summary(
                self.cleaned_data,
                self.analysis_results,
                self.rule_results
            )
            
            log.info(f"Generated {len(self.summaries)} summaries")
            for summary_type, summary in self.summaries.items():
                log.info(f"  {summary_type}: {len(summary)} characters")
            
            return True
            
        except Exception as e:
            log.error(f"Error generating summaries: {str(e)}")
            return False
    
    def generate_emails(self) -> bool:
        """
        Generate stakeholder emails
        
        Returns:
            True if successful, False otherwise
        """
        log.info("Step 9: Generating emails...")
        
        try:
            self.emails = self.email_generator.generate_all_emails(
                self.cleaned_data,
                self.analysis_results,
                self.rule_results
            )
            
            log.info(f"Generated {len(self.emails)} emails")
            for email_type, email in self.emails.items():
                log.info(f"  {email_type}: {len(email)} characters")
            
            return True
            
        except Exception as e:
            log.error(f"Error generating emails: {str(e)}")
            return False
    
    def run(self) -> bool:
        """
        Run the complete workflow
        
        Returns:
            True if successful, False otherwise
        """
        log.info("Starting complete workflow...")
        
        try:
            # Step 1: Load data
            if not self.load_data():
                log.error("Failed to load data. Exiting.")
                return False
            
            # Step 2: Clean data
            if not self.clean_data():
                log.error("Failed to clean data. Exiting.")
                return False
            
            # Step 3: Validate data
            if not self.validate_data():
                log.error("Failed to validate data. Exiting.")
                return False
            
            # Step 4: Link data
            if not self.link_data():
                log.error("Failed to link data. Exiting.")
                return False
            
            # Step 5: Analyze data
            if not self.analyze_data():
                log.error("Failed to analyze data. Exiting.")
                return False
            
            # Step 6: Apply rules
            if not self.apply_rules():
                log.error("Failed to apply rules. Exiting.")
                return False
            
            # Step 7: Generate reports
            if not self.generate_reports():
                log.error("Failed to generate reports. Exiting.")
                return False
            
            # Step 8: Generate summaries
            if not self.generate_summaries():
                log.error("Failed to generate summaries. Exiting.")
                return False
            
            # Step 9: Generate emails
            if not self.generate_emails():
                log.error("Failed to generate emails. Exiting.")
                return False
            
            # Log completion
            end_time = datetime.now()
            duration = end_time - self.start_time
            
            log.info("=" * 80)
            log.info("WORKFLOW COMPLETED SUCCESSFULLY")
            log.info(f"Total execution time: {duration.total_seconds():.2f} seconds")
            log.info(f"Reports generated: {len(self.reports)}")
            log.info(f"Summaries generated: {len(self.summaries)}")
            log.info(f"Emails generated: {len(self.emails)}")
            log.info("=" * 80)
            
            return True
            
        except Exception as e:
            log.error(f"Error in workflow: {str(e)}")
            import traceback
            log.error(traceback.format_exc())
            return False
    
    def get_results(self) -> Dict[str, Any]:
        """
        Get all results
        
        Returns:
            Dictionary with all results
        """
        return {
            'raw_data': self.raw_data,
            'cleaned_data': self.cleaned_data,
            'validation_results': self.validation_results,
            'linked_data': self.linked_data,
            'analysis_results': self.analysis_results,
            'rule_results': self.rule_results,
            'reports': self.reports,
            'summaries': self.summaries,
            'emails': self.emails,
            'execution_time': (datetime.now() - self.start_time).total_seconds()
        }


def main():
    """
    Main entry point for the application
    """
    parser = argparse.ArgumentParser(description='Godrej Properties AI Site Performance & Cash Flow Agent')
    parser.add_argument('--config', type=str, help='Path to configuration file')
    parser.add_argument('--data-dir', type=str, help='Path to data directory')
    parser.add_argument('--output-dir', type=str, help='Path to output directory')
    
    args = parser.parse_args()
    
    # Update configuration if provided
    if args.data_dir:
        config.paths.data_path = args.data_dir
    if args.output_dir:
        config.paths.output_path = args.output_dir
        config.paths.report_path = Path(args.output_dir) / 'reports'
        config.paths.chart_path = Path(args.output_dir) / 'charts'
        config.paths.ai_summary_path = Path(args.output_dir) / 'ai_summaries'
    
    # Run the application
    app = GodrejPerformanceAgent()
    
    # Initialize components
    app.initialize_components()
    
    # Run workflow
    success = app.run()
    
    if success:
        logger.info("Application completed successfully")
        sys.exit(0)
    else:
        logger.error("Application failed")
        sys.exit(1)


if __name__ == "__main__":
    main()