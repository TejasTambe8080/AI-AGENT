"""
Email Generator Module
Purpose: Generate email communications for stakeholders
Author: AI Automation Engineer
Date: 2024
"""

import pandas as pd
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path
from src.utils.logger import get_logger
from src.utils.config_manager import config

logger = get_logger(__name__)


class EmailGenerator:
    """
    Email Generator class to generate stakeholder communications
    """
    
    def __init__(self):
        """Initialize EmailGenerator"""
        self.summary_path = Path(config.paths.ai_summary_path)
        self.summary_path.mkdir(parents=True, exist_ok=True)
        logger.info("EmailGenerator initialized")
    
    def generate_all_emails(self, data: Dict[str, pd.DataFrame], 
                           analysis_results: Dict[str, Any],
                           rule_results: Dict[str, Any]) -> Dict[str, str]:
        """
        Generate emails for all stakeholders
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results from all analyzers
            rule_results: Rule execution results
            
        Returns:
            Dictionary with email contents
        """
        logger.info("Generating stakeholder emails...")
        
        emails = {}
        
        emails['sales_head'] = self.generate_sales_head_email(data, analysis_results, rule_results)
        emails['collections_team'] = self.generate_collections_email(data, analysis_results, rule_results)
        emails['construction_head'] = self.generate_construction_email(data, analysis_results, rule_results)
        emails['finance_head'] = self.generate_finance_email(data, analysis_results, rule_results)
        emails['leadership'] = self.generate_leadership_email(data, analysis_results, rule_results)
        
        # Save emails to files
        self._save_emails(emails)
        
        logger.info("All emails generated successfully")
        return emails
    
    def generate_sales_head_email(self, data: Dict[str, pd.DataFrame],
                                analysis_results: Dict[str, Any],
                                rule_results: Dict[str, Any]) -> str:
        """
        Generate email for Sales Head
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results from all analyzers
            rule_results: Rule execution results
            
        Returns:
            Email content
        """
        sales_analysis = analysis_results.get('sales', {})
        sales_violations = self._get_violations_by_rule(rule_results, 'Sales')
        
        email = []
        email.append("Subject: Monthly Sales Performance Review")
        email.append("")
        email.append(f"Date: {datetime.now().strftime('%B %d, %Y')}")
        email.append("To: Sales Head")
        email.append("From: AI Performance Monitoring System")
        email.append("")
        email.append("Dear Sales Head,")
        email.append("")
        email.append("Please find below the monthly sales performance summary:")
        email.append("")
        
        # Key metrics
        email.append("SALES PERFORMANCE SUMMARY")
        email.append("-" * 40)
        email.append(f"Total Booking Value: ₹{sales_analysis.get('total_booking_value', 0):,.0f}")
        email.append(f"Units Sold: {sales_analysis.get('total_units', 0)}")
        email.append(f"Unique Customers: {sales_analysis.get('unique_customers', 0)}")
        
        aop_comparison = sales_analysis.get('aop_comparison', {})
        if aop_comparison:
            email.append(f"Sales Achievement: {aop_comparison.get('achievement_percentage', 0):.1f}%")
            email.append(f"Variance: ₹{aop_comparison.get('variance', 0):,.0f}")
        
        email.append("")
        email.append("SALES BY PRODUCT")
        email.append("-" * 40)
        product_mix = sales_analysis.get('product_mix', {})
        if product_mix:
            for product, count in product_mix.get('counts', {}).items():
                email.append(f"{product}: {count} units")
        
        email.append("")
        email.append("SALES BY PROJECT")
        email.append("-" * 40)
        sales_by_project = sales_analysis.get('sales_by_project', pd.DataFrame())
        if not sales_by_project.empty:
            for _, row in sales_by_project.iterrows():
                email.append(f"{row['Project']}: ₹{row['Total Booking Value']:,.0f} ({row['Units Sold']} units)")
        
        email.append("")
        if sales_violations:
            email.append("ACTION REQUIRED")
            email.append("-" * 40)
            for violation in sales_violations:
                email.append(f"• {violation.get('message', '')}")
                email.append(f"  Recommended: {violation.get('recommendation', '')}")
        
        email.append("")
        email.append("Please review and provide your action plan for improvement.")
        email.append("")
        email.append("Regards,")
        email.append("AI Performance Monitoring System")
        email.append("Godrej Properties")
        
        return "\n".join(email)
    
    def generate_collections_email(self, data: Dict[str, pd.DataFrame],
                                 analysis_results: Dict[str, Any],
                                 rule_results: Dict[str, Any]) -> str:
        """
        Generate email for Collections Team
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results from all analyzers
            rule_results: Rule execution results
            
        Returns:
            Email content
        """
        collections_analysis = analysis_results.get('collections', {})
        collections_violations = self._get_violations_by_rule(rule_results, 'Collections')
        
        email = []
        email.append("Subject: Monthly Collections Performance Review")
        email.append("")
        email.append(f"Date: {datetime.now().strftime('%B %d, %Y')}")
        email.append("To: Collections Team")
        email.append("From: AI Performance Monitoring System")
        email.append("")
        email.append("Dear Collections Team,")
        email.append("")
        email.append("Please find below the monthly collections performance summary:")
        email.append("")
        
        # Key metrics
        email.append("COLLECTIONS PERFORMANCE SUMMARY")
        email.append("-" * 40)
        email.append(f"Total Demand: ₹{collections_analysis.get('total_demand_raised', 0):,.0f}")
        email.append(f"Total Collected: ₹{collections_analysis.get('total_amount_collected', 0):,.0f}")
        email.append(f"Total Outstanding: ₹{collections_analysis.get('total_outstanding', 0):,.0f}")
        email.append(f"Collection Ratio: {collections_analysis.get('collection_efficiency', {}).get('collection_ratio', 0):.1f}%")
        
        aop_comparison = collections_analysis.get('aop_comparison', {})
        if aop_comparison:
            email.append(f"Collections Achievement: {aop_comparison.get('achievement_percentage', 0):.1f}%")
        
        email.append("")
        email.append("OVERDUE ANALYSIS")
        email.append("-" * 40)
        overdue_analysis = collections_analysis.get('overdue_analysis', {})
        if overdue_analysis:
            email.append(f"Total Overdue Items: {overdue_analysis.get('total_overdue_items', 0)}")
            email.append(f"Total Overdue Amount: ₹{overdue_analysis.get('total_overdue_amount', 0):,.0f}")
            email.append(f"Overdue 30+ Days: {overdue_analysis.get('overdue_30_days', 0)}")
            email.append(f"Overdue 60+ Days: {overdue_analysis.get('overdue_60_days', 0)}")
            email.append(f"Overdue 90+ Days: {overdue_analysis.get('overdue_90_days', 0)}")
        
        email.append("")
        email.append("OVERDUE CUSTOMERS - PRIORITY LIST")
        email.append("-" * 40)
        overdue_customers = collections_analysis.get('overdue_customers', [])
        if overdue_customers:
            for customer in overdue_customers[:5]:
                email.append(f"• {customer.get('customer_name', 'Unknown')}: ₹{customer.get('outstanding_amount', 0):,.0f} (Overdue {customer.get('overdue_days', 0)} days)")
        
        email.append("")
        if collections_violations:
            email.append("ACTION REQUIRED")
            email.append("-" * 40)
            for violation in collections_violations:
                email.append(f"• {violation.get('message', '')}")
                email.append(f"  Recommended: {violation.get('recommendation', '')}")
        
        email.append("")
        email.append("Please implement immediate collection follow-up for overdue accounts.")
        email.append("")
        email.append("Regards,")
        email.append("AI Performance Monitoring System")
        email.append("Godrej Properties")
        
        return "\n".join(email)
    
    def generate_construction_email(self, data: Dict[str, pd.DataFrame],
                                  analysis_results: Dict[str, Any],
                                  rule_results: Dict[str, Any]) -> str:
        """
        Generate email for Construction Head
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results from all analyzers
            rule_results: Rule execution results
            
        Returns:
            Email content
        """
        construction_analysis = analysis_results.get('construction', {})
        construction_violations = self._get_violations_by_rule(rule_results, 'Construction')
        
        email = []
        email.append("Subject: Monthly Construction Progress Review")
        email.append("")
        email.append(f"Date: {datetime.now().strftime('%B %d, %Y')}")
        email.append("To: Construction Head")
        email.append("From: AI Performance Monitoring System")
        email.append("")
        email.append("Dear Construction Head,")
        email.append("")
        email.append("Please find below the monthly construction progress summary:")
        email.append("")
        
        # Key metrics
        email.append("CONSTRUCTION PERFORMANCE SUMMARY")
        email.append("-" * 40)
        email.append(f"Total Milestones: {construction_analysis.get('total_milestones', 0)}")
        email.append(f"Completed: {construction_analysis.get('completed_milestones', 0)}")
        email.append(f"Delayed: {construction_analysis.get('delayed_milestones', 0)}")
        email.append(f"On Track: {construction_analysis.get('on_track_milestones', 0)}")
        email.append(f"Average Progress: {construction_analysis.get('aop_comparison', {}).get('actual_progress', 0):.1f}%")
        email.append(f"Total Delay Days: {construction_analysis.get('total_delay_days', 0)}")
        
        email.append("")
        email.append("DELAY ANALYSIS")
        email.append("-" * 40)
        cost_impact = construction_analysis.get('cost_impact', {})
        if cost_impact:
            email.append(f"Total Cost Impact: ₹{cost_impact.get('total_cost_impact', 0):,.0f}")
        
        delay_reasons = construction_analysis.get('delay_reasons', {})
        if delay_reasons:
            email.append("Top Delay Reasons:")
            for reason, count in delay_reasons.get('top_reasons', {}).items():
                email.append(f"  • {reason}: {count} occurrences")
        
        email.append("")
        email.append("DELAYED MILESTONES")
        email.append("-" * 40)
        delayed = construction_analysis.get('delayed_milestones', 0)
        if delayed > 0:
            construction_df = data.get('construction', pd.DataFrame())
            if 'Delay Days' in construction_df.columns:
                delayed_milestones = construction_df[construction_df['Delay Days'] > 15]
                for _, row in delayed_milestones.iterrows():
                    email.append(f"• {row.get('Milestone', 'Unknown')}: {row.get('Delay Days', 0)} days delay")
        
        email.append("")
        if construction_violations:
            email.append("ACTION REQUIRED")
            email.append("-" * 40)
            for violation in construction_violations:
                email.append(f"• {violation.get('message', '')}")
                email.append(f"  Recommended: {violation.get('recommendation', '')}")
        
        email.append("")
        email.append("Please review and provide a recovery plan for delayed milestones.")
        email.append("")
        email.append("Regards,")
        email.append("AI Performance Monitoring System")
        email.append("Godrej Properties")
        
        return "\n".join(email)
    
    def generate_finance_email(self, data: Dict[str, pd.DataFrame],
                             analysis_results: Dict[str, Any],
                             rule_results: Dict[str, Any]) -> str:
        """
        Generate email for Finance Head
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results from all analyzers
            rule_results: Rule execution results
            
        Returns:
            Email content
        """
        cashflow_analysis = analysis_results.get('cashflow', {})
        cashflow_violations = self._get_violations_by_rule(rule_results, 'Cash Flow')
        
        email = []
        email.append("Subject: Monthly Cash Flow & Financial Performance Review")
        email.append("")
        email.append(f"Date: {datetime.now().strftime('%B %d, %Y')}")
        email.append("To: Finance Head")
        email.append("From: AI Performance Monitoring System")
        email.append("")
        email.append("Dear Finance Head,")
        email.append("")
        email.append("Please find below the monthly cash flow and financial performance summary:")
        email.append("")
        
        # Cash flow summary
        email.append("CASH FLOW PERFORMANCE SUMMARY")
        email.append("-" * 40)
        
        inflows = cashflow_analysis.get('inflows', {})
        outflows = cashflow_analysis.get('outflows', {})
        net_cashflow = cashflow_analysis.get('net_cashflow', {})
        
        email.append(f"Total Inflows: ₹{inflows.get('total_collections', 0):,.0f}")
        email.append(f"Total Outflows: ₹{outflows.get('total_construction_costs', 0):,.0f}")
        email.append(f"Net Cash Flow: ₹{net_cashflow.get('total_net_cashflow', 0):,.0f}")
        email.append(f"Cash Flow Ratio: {net_cashflow.get('cashflow_ratio', 0):.2f}")
        
        email.append("")
        email.append("CASH FLOW METRICS")
        email.append("-" * 40)
        metrics = cashflow_analysis.get('cashflow_metrics', {})
        if metrics:
            email.append(f"Operating Cash Flow: ₹{metrics.get('operating_cash_flow', 0):,.0f}")
            email.append(f"Cash Flow Margin: {metrics.get('cash_flow_margin', 0):.1f}%")
        
        email.append("")
        email.append("PROJECT-WISE CASH FLOW")
        email.append("-" * 40)
        project_cashflow = cashflow_analysis.get('cashflow_by_project', pd.DataFrame())
        if not project_cashflow.empty:
            for _, row in project_cashflow.iterrows():
                email.append(f"{row['Project']}: Net ₹{row.get('Net Cash Flow', 0):,.0f}")
        
        email.append("")
        if cashflow_violations:
            email.append("ACTION REQUIRED")
            email.append("-" * 40)
            for violation in cashflow_violations:
                email.append(f"• {violation.get('message', '')}")
                email.append(f"  Recommended: {violation.get('recommendation', '')}")
        
        email.append("")
        email.append("Please review and prepare cash flow improvement strategies.")
        email.append("")
        email.append("Regards,")
        email.append("AI Performance Monitoring System")
        email.append("Godrej Properties")
        
        return "\n".join(email)
    
    def generate_leadership_email(self, data: Dict[str, pd.DataFrame],
                                analysis_results: Dict[str, Any],
                                rule_results: Dict[str, Any]) -> str:
        """
        Generate email for Leadership
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results from all analyzers
            rule_results: Rule execution results
            
        Returns:
            Email content
        """
        email = []
        email.append("Subject: Monthly Site Performance & Cash Flow Review - Executive Summary")
        email.append("")
        email.append(f"Date: {datetime.now().strftime('%B %d, %Y')}")
        email.append("To: Leadership Team")
        email.append("From: AI Performance Monitoring System")
        email.append("")
        email.append("Dear Leadership Team,")
        email.append("")
        email.append("Please find below the executive summary of monthly performance:")
        email.append("")
        
        # Executive summary
        summary = rule_results.get('rule_results', {}).get('summary', {})
        email.append("EXECUTIVE SUMMARY")
        email.append("-" * 40)
        email.append(f"Overall Status: {summary.get('overall_status', 'N/A')}")
        email.append(f"Total Violations: {summary.get('total_violations', 0)}")
        email.append(f"Critical Violations: {summary.get('critical_violations', 0)}")
        email.append(f"High Violations: {summary.get('high_violations', 0)}")
        email.append(f"Medium Violations: {summary.get('medium_violations', 0)}")
        
        email.append("")
        email.append("KEY METRICS")
        email.append("-" * 40)
        
        sales_analysis = analysis_results.get('sales', {})
        collections_analysis = analysis_results.get('collections', {})
        construction_analysis = analysis_results.get('construction', {})
        cashflow_analysis = analysis_results.get('cashflow', {})
        
        email.append(f"Sales Achievement: {sales_analysis.get('aop_comparison', {}).get('achievement_percentage', 0):.1f}%")
        email.append(f"Collections Achievement: {collections_analysis.get('aop_comparison', {}).get('achievement_percentage', 0):.1f}%")
        email.append(f"Construction Progress: {construction_analysis.get('aop_comparison', {}).get('actual_progress', 0):.1f}%")
        email.append(f"Net Cash Flow: ₹{cashflow_analysis.get('net_cashflow', {}).get('total_net_cashflow', 0):,.0f}")
        
        email.append("")
        email.append("TOP RISKS & ESCALATIONS")
        email.append("-" * 40)
        escalations = rule_results.get('escalation_summary', [])
        if escalations:
            for escalation in escalations:
                email.append(f"• {escalation.get('issue', '')}")
                email.append(f"  Action: {escalation.get('action', '')}")
                email.append(f"  Owner: {escalation.get('owner', '')}")
        else:
            email.append("No critical escalations identified.")
        
        email.append("")
        email.append("KEY DECISION ITEMS")
        email.append("-" * 40)
        
        # Generate decision items based on violations
        violations = rule_results.get('violations', [])
        if violations:
            critical_violations = [v for v in violations if v.get('severity') in ['CRITICAL', 'HIGH']]
            if critical_violations:
                for i, violation in enumerate(critical_violations[:5], 1):
                    email.append(f"{i}. {violation.get('message', '')}")
                    email.append(f"   Recommended: {violation.get('recommendation', '')}")
        else:
            email.append("No critical decisions required at this time.")
        
        email.append("")
        email.append("Please review and provide your guidance on the above.")
        email.append("")
        email.append("Regards,")
        email.append("AI Performance Monitoring System")
        email.append("Godrej Properties")
        
        return "\n".join(email)
    
    def _get_violations_by_rule(self, rule_results: Dict[str, Any], 
                               rule_category: str) -> List[Dict[str, Any]]:
        """
        Get violations by rule category
        
        Args:
            rule_results: Rule execution results
            rule_category: Category of rules to filter
            
        Returns:
            List of violations
        """
        violations = []
        
        rule_results_data = rule_results.get('rule_results', {})
        for key, value in rule_results_data.items():
            if key.startswith(rule_category.lower()):
                if isinstance(value, dict) and value.get('violations'):
                    violations.extend(value.get('violations', []))
        
        return violations
    
    def _save_emails(self, emails: Dict[str, str]):
        """
        Save emails to files
        
        Args:
            emails: Dictionary of email contents
        """
        for key, content in emails.items():
            filename = self.summary_path / f"email_{key}_{datetime.now().strftime('%Y%m%d')}.txt"
            with open(filename, 'w') as f:
                f.write(content)
            logger.info(f"Email saved: {filename}")


# Helper function for quick email generation
def generate_all_emails(data: Dict[str, pd.DataFrame], 
                       analysis_results: Dict[str, Any],
                       rule_results: Dict[str, Any]) -> Dict[str, str]:
    """
    Quick function to generate all emails
    
    Args:
        data: Dictionary of dataframes
        analysis_results: Analysis results from all analyzers
        rule_results: Rule execution results
        
    Returns:
        Dictionary with email contents
    """
    generator = EmailGenerator()
    return generator.generate_all_emails(data, analysis_results, rule_results)