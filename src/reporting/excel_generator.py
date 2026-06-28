"""
Excel Report Generator Module
Purpose: Generate comprehensive Excel reports
Author: AI Automation Engineer
Date: 2024
"""

import pandas as pd
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows
from src.utils.logger import get_logger
from src.utils.config_manager import config

logger = get_logger(__name__)


class ExcelGenerator:
    """
    Excel Generator class to create comprehensive Excel reports
    """
    
    def __init__(self):
        """Initialize ExcelGenerator"""
        self.report_path = Path(config.paths.report_path)
        self.report_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"ExcelGenerator initialized. Output path: {self.report_path}")
    
    def generate_all_reports(self, data: Dict[str, pd.DataFrame], 
                           analysis_results: Dict[str, Any],
                           rule_results: Dict[str, Any]) -> Dict[str, str]:
        """
        Generate all Excel reports
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results from all analyzers
            rule_results: Rule execution results
            
        Returns:
            Dictionary with report file paths
        """
        logger.info("Generating all Excel reports...")
        
        reports = {}
        
        # Generate comprehensive final report
        final_report_path = self.generate_final_report(data, analysis_results, rule_results)
        reports['final_report'] = final_report_path
        
        # Generate individual reports
        reports['cashflow_report'] = self.generate_cashflow_report(data, analysis_results)
        reports['sales_report'] = self.generate_sales_report(data, analysis_results)
        reports['collections_report'] = self.generate_collections_report(data, analysis_results)
        reports['construction_report'] = self.generate_construction_report(data, analysis_results)
        reports['escalation_report'] = self.generate_escalation_report(rule_results)
        reports['data_quality_report'] = self.generate_data_quality_report(data)
        
        logger.info(f"All reports generated successfully in {self.report_path}")
        return reports
    
    def generate_final_report(self, data: Dict[str, pd.DataFrame],
                            analysis_results: Dict[str, Any],
                            rule_results: Dict[str, Any]) -> str:
        """
        Generate comprehensive final report
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results from all analyzers
            rule_results: Rule execution results
            
        Returns:
            Report file path
        """
        filename = self.report_path / f"Final_Report_{datetime.now().strftime('%Y%m%d')}.xlsx"
        
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Executive Summary
            self._write_executive_summary(writer, analysis_results, rule_results)
            
            # Sales Report
            self._write_sales_summary(writer, data.get('sales', pd.DataFrame()), analysis_results.get('sales', {}))
            
            # Collections Report
            self._write_collections_summary(writer, data.get('collections', pd.DataFrame()), analysis_results.get('collections', {}))
            
            # Construction Report
            self._write_construction_summary(writer, data.get('construction', pd.DataFrame()), analysis_results.get('construction', {}))
            
            # Cash Flow Report
            self._write_cashflow_summary(writer, analysis_results.get('cashflow', {}))
            
            # Escalations
            self._write_escalations(writer, rule_results)
            
            # Data Quality
            self._write_data_quality(writer, data)
            
            # Action Items
            self._write_action_items(writer, rule_results)
        
        return str(filename)
    
    def _write_executive_summary(self, writer, analysis_results: Dict[str, Any], 
                                rule_results: Dict[str, Any]):
        """
        Write executive summary sheet
        
        Args:
            writer: Excel writer object
            analysis_results: Analysis results
            rule_results: Rule execution results
        """
        summary_data = {
            'Metric': [
                'Total Sales',
                'Total Collections',
                'Total Construction Costs',
                'Net Cash Flow',
                'Sales Achievement %',
                'Collections Achievement %',
                'Construction Progress %',
                'Total Violations',
                'Critical Violations',
                'High Violations',
                'Overall Status'
            ],
            'Value': [
                f"₹{analysis_results.get('sales', {}).get('total_booking_value', 0):,.0f}",
                f"₹{analysis_results.get('collections', {}).get('total_amount_collected', 0):,.0f}",
                f"₹{analysis_results.get('construction', {}).get('cost_impact', {}).get('total_cost_impact', 0):,.0f}",
                f"₹{analysis_results.get('cashflow', {}).get('net_cashflow', {}).get('total_net_cashflow', 0):,.0f}",
                f"{analysis_results.get('sales', {}).get('aop_comparison', {}).get('achievement_percentage', 0):.1f}%",
                f"{analysis_results.get('collections', {}).get('aop_comparison', {}).get('achievement_percentage', 0):.1f}%",
                f"{analysis_results.get('construction', {}).get('aop_comparison', {}).get('achievement_percentage', 0):.1f}%",
                rule_results.get('rule_results', {}).get('summary', {}).get('total_violations', 0),
                rule_results.get('rule_results', {}).get('summary', {}).get('critical_violations', 0),
                rule_results.get('rule_results', {}).get('summary', {}).get('high_violations', 0),
                rule_results.get('rule_results', {}).get('summary', {}).get('overall_status', 'N/A')
            ]
        }
        
        df = pd.DataFrame(summary_data)
        df.to_excel(writer, sheet_name='Executive Summary', index=False)
    
    def _write_sales_summary(self, writer, sales_df: pd.DataFrame, sales_analysis: Dict[str, Any]):
        """
        Write sales summary sheet
        
        Args:
            writer: Excel writer object
            sales_df: Sales dataframe
            sales_analysis: Sales analysis results
        """
        # Sales by project
        if 'Project' in sales_df.columns:
            project_sales = sales_df.groupby('Project').agg({
                'Booking Value': 'sum',
                'Unit': 'count'
            }).reset_index()
            project_sales.columns = ['Project', 'Total Booking Value', 'Units Sold']
            project_sales.to_excel(writer, sheet_name='Sales by Project', index=False)
        
        # Sales summary
        sales_data = {
            'Metric': ['Total Booking Value', 'Total Units', 'Unique Customers', 'Unique Projects'],
            'Value': [
                sales_analysis.get('total_booking_value', 0),
                sales_analysis.get('total_units', 0),
                sales_analysis.get('unique_customers', 0),
                sales_analysis.get('unique_projects', 0)
            ]
        }
        df = pd.DataFrame(sales_data)
        df.to_excel(writer, sheet_name='Sales Summary', index=False)
    
    def _write_collections_summary(self, writer, collections_df: pd.DataFrame, 
                                  collections_analysis: Dict[str, Any]):
        """
        Write collections summary sheet
        
        Args:
            writer: Excel writer object
            collections_df: Collections dataframe
            collections_analysis: Collections analysis results
        """
        # Collections by project
        if 'Project' in collections_df.columns:
            project_collections = collections_df.groupby('Project').agg({
                'Amount Collected': 'sum',
                'Outstanding': 'sum'
            }).reset_index()
            project_collections.to_excel(writer, sheet_name='Collections by Project', index=False)
        
        # Collections summary
        collections_data = {
            'Metric': ['Total Demand', 'Total Collected', 'Total Outstanding', 'Collection Ratio'],
            'Value': [
                collections_analysis.get('total_demand_raised', 0),
                collections_analysis.get('total_amount_collected', 0),
                collections_analysis.get('total_outstanding', 0),
                f"{collections_analysis.get('collection_efficiency', {}).get('collection_ratio', 0):.1f}%"
            ]
        }
        df = pd.DataFrame(collections_data)
        df.to_excel(writer, sheet_name='Collections Summary', index=False)
    
    def _write_construction_summary(self, writer, construction_df: pd.DataFrame,
                                  construction_analysis: Dict[str, Any]):
        """
        Write construction summary sheet
        
        Args:
            writer: Excel writer object
            construction_df: Construction dataframe
            construction_analysis: Construction analysis results
        """
        # Construction by project
        if 'Project' in construction_df.columns:
            project_construction = construction_df.groupby('Project').agg({
                'Actual Progress': 'mean',
                'Delay Days': 'sum'
            }).reset_index()
            project_construction.to_excel(writer, sheet_name='Construction by Project', index=False)
        
        # Construction summary
        construction_data = {
            'Metric': ['Total Milestones', 'Completed', 'Delayed', 'On Track', 'Avg Progress', 'Total Delays'],
            'Value': [
                construction_analysis.get('total_milestones', 0),
                construction_analysis.get('completed_milestones', 0),
                construction_analysis.get('delayed_milestones', 0),
                construction_analysis.get('on_track_milestones', 0),
                f"{construction_analysis.get('aop_comparison', {}).get('actual_progress', 0):.1f}%",
                construction_analysis.get('total_delay_days', 0)
            ]
        }
        df = pd.DataFrame(construction_data)
        df.to_excel(writer, sheet_name='Construction Summary', index=False)
    
    def _write_cashflow_summary(self, writer, cashflow_analysis: Dict[str, Any]):
        """
        Write cash flow summary sheet
        
        Args:
            writer: Excel writer object
            cashflow_analysis: Cash flow analysis results
        """
        cashflow_data = {
            'Metric': ['Total Inflows', 'Total Outflows', 'Net Cash Flow', 'Cash Flow Ratio'],
            'Value': [
                cashflow_analysis.get('inflows', {}).get('total_collections', 0),
                cashflow_analysis.get('outflows', {}).get('total_construction_costs', 0),
                cashflow_analysis.get('net_cashflow', {}).get('total_net_cashflow', 0),
                f"{cashflow_analysis.get('net_cashflow', {}).get('cashflow_ratio', 0):.2f}"
            ]
        }
        df = pd.DataFrame(cashflow_data)
        df.to_excel(writer, sheet_name='Cash Flow Summary', index=False)
    
    def _write_escalations(self, writer, rule_results: Dict[str, Any]):
        """
        Write escalations sheet
        
        Args:
            writer: Excel writer object
            rule_results: Rule execution results
        """
        escalations = rule_results.get('escalation_summary', [])
        if escalations:
            df = pd.DataFrame(escalations)
            df.to_excel(writer, sheet_name='Escalations', index=False)
        else:
            pd.DataFrame({'Message': ['No escalations found']}).to_excel(writer, sheet_name='Escalations', index=False)
    
    def _write_data_quality(self, writer, data: Dict[str, pd.DataFrame]):
        """
        Write data quality sheet
        
        Args:
            writer: Excel writer object
            data: Dictionary of dataframes
        """
        quality_data = []
        
        for key, df in data.items():
            if df.empty:
                continue
            
            quality_data.append({
                'Dataset': key,
                'Rows': len(df),
                'Columns': len(df.columns),
                'Null Values': df.isna().sum().sum(),
                'Duplicates': df.duplicated().sum(),
                'Missing Required Fields': 'Yes' if any(col not in df.columns for col in config.get_required_fields().get(key, [])) else 'No'
            })
        
        df = pd.DataFrame(quality_data)
        df.to_excel(writer, sheet_name='Data Quality', index=False)
    
    def _write_action_items(self, writer, rule_results: Dict[str, Any]):
        """
        Write action items sheet
        
        Args:
            writer: Excel writer object
            rule_results: Rule execution results
        """
        action_items = rule_results.get('action_items', [])
        if action_items:
            df = pd.DataFrame(action_items)
            df.to_excel(writer, sheet_name='Action Items', index=False)
        else:
            pd.DataFrame({'Message': ['No action items required']}).to_excel(writer, sheet_name='Action Items', index=False)
    
    def generate_cashflow_report(self, data: Dict[str, pd.DataFrame], 
                                analysis_results: Dict[str, Any]) -> str:
        """
        Generate cash flow report
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results
            
        Returns:
            Report file path
        """
        filename = self.report_path / f"Cash_Flow_Report_{datetime.now().strftime('%Y%m%d')}.xlsx"
        
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Cash flow statement
            cashflow_data = [
                ['Cash Flow Statement', ''],
                ['', ''],
                ['INFLOWS', ''],
                ['Total Collections', analysis_results.get('cashflow', {}).get('inflows', {}).get('total_collections', 0)],
                ['This Month Collections', analysis_results.get('cashflow', {}).get('inflows', {}).get('collections_this_month', 0)],
                ['', ''],
                ['OUTFLOWS', ''],
                ['Total Construction Costs', analysis_results.get('cashflow', {}).get('outflows', {}).get('total_construction_costs', 0)],
                ['Cost Variance', analysis_results.get('cashflow', {}).get('outflows', {}).get('cost_variance', 0)],
                ['', ''],
                ['NET CASH FLOW', analysis_results.get('cashflow', {}).get('net_cashflow', {}).get('total_net_cashflow', 0)],
                ['Cash Flow Ratio', analysis_results.get('cashflow', {}).get('net_cashflow', {}).get('cashflow_ratio', 0)]
            ]
            df = pd.DataFrame(cashflow_data, columns=['Item', 'Amount'])
            df.to_excel(writer, sheet_name='Cash Flow Statement', index=False)
            
            # Project-wise cash flow
            project_cashflow = analysis_results.get('cashflow', {}).get('cashflow_by_project', pd.DataFrame())
            if not project_cashflow.empty:
                project_cashflow.to_excel(writer, sheet_name='Project Cash Flow', index=False)
        
        return str(filename)
    
    def generate_sales_report(self, data: Dict[str, pd.DataFrame], 
                             analysis_results: Dict[str, Any]) -> str:
        """
        Generate sales report
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results
            
        Returns:
            Report file path
        """
        filename = self.report_path / f"Sales_Report_{datetime.now().strftime('%Y%m%d')}.xlsx"
        
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Sales summary
            sales_summary = pd.DataFrame({
                'Metric': ['Total Sales', 'Units Sold', 'Unique Customers', 'Average Booking Value'],
                'Value': [
                    analysis_results.get('sales', {}).get('total_booking_value', 0),
                    analysis_results.get('sales', {}).get('total_units', 0),
                    analysis_results.get('sales', {}).get('unique_customers', 0),
                    safe_divide(analysis_results.get('sales', {}).get('total_booking_value', 0), 
                              analysis_results.get('sales', {}).get('total_units', 1))
                ]
            })
            sales_summary.to_excel(writer, sheet_name='Sales Summary', index=False)
            
            # Sales by project
            sales_by_project = analysis_results.get('sales', {}).get('sales_by_project', pd.DataFrame())
            if not sales_by_project.empty:
                sales_by_project.to_excel(writer, sheet_name='Sales by Project', index=False)
            
            # Sales by owner
            sales_by_owner = analysis_results.get('sales', {}).get('sales_by_owner', pd.DataFrame())
            if not sales_by_owner.empty:
                sales_by_owner.to_excel(writer, sheet_name='Sales by Owner', index=False)
        
        return str(filename)
    
    def generate_collections_report(self, data: Dict[str, pd.DataFrame], 
                                  analysis_results: Dict[str, Any]) -> str:
        """
        Generate collections report
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results
            
        Returns:
            Report file path
        """
        filename = self.report_path / f"Collections_Report_{datetime.now().strftime('%Y%m%d')}.xlsx"
        
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Collections summary
            collections_summary = pd.DataFrame({
                'Metric': ['Total Demand', 'Total Collected', 'Total Outstanding', 'Collection Ratio'],
                'Value': [
                    analysis_results.get('collections', {}).get('total_demand_raised', 0),
                    analysis_results.get('collections', {}).get('total_amount_collected', 0),
                    analysis_results.get('collections', {}).get('total_outstanding', 0),
                    f"{analysis_results.get('collections', {}).get('collection_efficiency', {}).get('collection_ratio', 0):.1f}%"
                ]
            })
            collections_summary.to_excel(writer, sheet_name='Collections Summary', index=False)
            
            # Overdue analysis
            overdue_analysis = analysis_results.get('collections', {}).get('overdue_analysis', {})
            if overdue_analysis:
                overdue_df = pd.DataFrame({
                    'Metric': ['Total Overdue Items', 'Total Overdue Amount', 'Overdue 30 Days', 'Overdue 60 Days', 'Overdue 90 Days'],
                    'Value': [
                        overdue_analysis.get('total_overdue_items', 0),
                        overdue_analysis.get('total_overdue_amount', 0),
                        overdue_analysis.get('overdue_30_days', 0),
                        overdue_analysis.get('overdue_60_days', 0),
                        overdue_analysis.get('overdue_90_days', 0)
                    ]
                })
                overdue_df.to_excel(writer, sheet_name='Overdue Analysis', index=False)
        
        return str(filename)
    
    def generate_construction_report(self, data: Dict[str, pd.DataFrame], 
                                   analysis_results: Dict[str, Any]) -> str:
        """
        Generate construction report
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results
            
        Returns:
            Report file path
        """
        filename = self.report_path / f"Construction_Report_{datetime.now().strftime('%Y%m%d')}.xlsx"
        
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Construction summary
            construction_summary = pd.DataFrame({
                'Metric': ['Total Milestones', 'Completed', 'Delayed', 'On Track', 'Avg Progress', 'Total Delays'],
                'Value': [
                    analysis_results.get('construction', {}).get('total_milestones', 0),
                    analysis_results.get('construction', {}).get('completed_milestones', 0),
                    analysis_results.get('construction', {}).get('delayed_milestones', 0),
                    analysis_results.get('construction', {}).get('on_track_milestones', 0),
                    f"{analysis_results.get('construction', {}).get('aop_comparison', {}).get('actual_progress', 0):.1f}%",
                    analysis_results.get('construction', {}).get('total_delay_days', 0)
                ]
            })
            construction_summary.to_excel(writer, sheet_name='Construction Summary', index=False)
            
            # Delay reasons
            delay_reasons = analysis_results.get('construction', {}).get('delay_reasons', {})
            if delay_reasons:
                delay_df = pd.DataFrame({
                    'Reason': list(delay_reasons.get('top_reasons', {}).keys()),
                    'Count': list(delay_reasons.get('top_reasons', {}).values())
                })
                delay_df.to_excel(writer, sheet_name='Delay Reasons', index=False)
        
        return str(filename)
    
    def generate_escalation_report(self, rule_results: Dict[str, Any]) -> str:
        """
        Generate escalation report
        
        Args:
            rule_results: Rule execution results
            
        Returns:
            Report file path
        """
        filename = self.report_path / f"Escalation_Report_{datetime.now().strftime('%Y%m%d')}.xlsx"
        
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Escalations
            escalations = rule_results.get('escalation_summary', [])
            if escalations:
                df = pd.DataFrame(escalations)
                df.to_excel(writer, sheet_name='Escalations', index=False)
            else:
                pd.DataFrame({'Message': ['No escalations found']}).to_excel(writer, sheet_name='Escalations', index=False)
            
            # Action items
            action_items = rule_results.get('action_items', [])
            if action_items:
                df = pd.DataFrame(action_items)
                df.to_excel(writer, sheet_name='Action Items', index=False)
        
        return str(filename)
    
    def generate_data_quality_report(self, data: Dict[str, pd.DataFrame]) -> str:
        """
        Generate data quality report
        
        Args:
            data: Dictionary of dataframes
            
        Returns:
            Report file path
        """
        filename = self.report_path / f"Data_Quality_Report_{datetime.now().strftime('%Y%m%d')}.xlsx"
        
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            quality_data = []
            
            for key, df in data.items():
                if df.empty:
                    continue
                
                for col in df.columns:
                    null_count = df[col].isna().sum()
                    null_pct = (null_count / len(df)) * 100
                    
                    quality_data.append({
                        'Dataset': key,
                        'Column': col,
                        'Data Type': str(df[col].dtype),
                        'Total': len(df[col]),
                        'Null Count': null_count,
                        'Null %': f"{null_pct:.1f}%",
                        'Unique Values': df[col].nunique(),
                        'Status': 'PASS' if null_pct < 10 else 'WARNING' if null_pct < 30 else 'CRITICAL'
                    })
            
            df = pd.DataFrame(quality_data)
            df.to_excel(writer, sheet_name='Data Quality', index=False)
        
        return str(filename)


# Helper function for quick report generation
def generate_all_reports(data: Dict[str, pd.DataFrame], 
                        analysis_results: Dict[str, Any],
                        rule_results: Dict[str, Any]) -> Dict[str, str]:
    """
    Quick function to generate all reports
    
    Args:
        data: Dictionary of dataframes
        analysis_results: Analysis results from all analyzers
        rule_results: Rule execution results
        
    Returns:
        Dictionary with report file paths
    """
    generator = ExcelGenerator()
    return generator.generate_all_reports(data, analysis_results, rule_results)