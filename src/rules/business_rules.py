"""
Business Rules Module
Purpose: Define and apply business rules for the application
Author: AI Automation Engineer
Date: 2024
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
from src.utils.logger import get_logger
from src.utils.config_manager import config
from src.utils.helpers import safe_divide, calculate_percentage

logger = get_logger(__name__)


class BusinessRules:
    """
    Business Rules class to define and apply all business rules
    """
    
    def __init__(self):
        """Initialize BusinessRules"""
        self.rules_applied = []
        self.violations = []
        self.alerts = []
        logger.info("BusinessRules initialized")
    
    def apply_all_rules(self, data: Dict[str, pd.DataFrame], 
                       analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply all business rules
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results from all analyzers
            
        Returns:
            Dictionary with rule application results
        """
        logger.info("Applying all business rules...")
        
        results = {
            'sales_rules': self.apply_sales_rules(data.get('sales', pd.DataFrame()), analysis_results.get('sales', {})),
            'collections_rules': self.apply_collections_rules(data.get('collections', pd.DataFrame()), analysis_results.get('collections', {})),
            'construction_rules': self.apply_construction_rules(data.get('construction', pd.DataFrame()), analysis_results.get('construction', {})),
            'cashflow_rules': self.apply_cashflow_rules(analysis_results.get('cashflow', {})),
            'data_quality_rules': self.apply_data_quality_rules(data),
            'escalation_rules': self.apply_escalation_rules(analysis_results)
        }
        
        # Generate summary
        results['summary'] = self.generate_rule_summary(results)
        
        self.rules_applied = results
        logger.info("All business rules applied successfully")
        return results
    
    def apply_sales_rules(self, sales_df: pd.DataFrame, 
                         sales_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply sales business rules
        
        Args:
            sales_df: Sales dataframe
            sales_analysis: Sales analysis results
            
        Returns:
            Sales rule violations
        """
        violations = []
        threshold = config.business_rules.sales_target_threshold
        
        # Rule 1: Sales achievement below 80% of AOP target
        achievement = sales_analysis.get('aop_comparison', {}).get('achievement_percentage', 100)
        if achievement < threshold:
            violations.append({
                'rule': 'Sales Target Achievement',
                'severity': 'HIGH',
                'message': f"Sales achievement is {achievement:.1f}% of target (threshold: {threshold}%)",
                'recommendation': 'Immediate sales push required. Review sales strategy and pipeline.',
                'owner': 'Sales Head',
                'action': 'Investigate sales underperformance and implement corrective measures'
            })
        
        # Rule 2: Product mix shortfall
        product_mix = sales_analysis.get('product_mix', {})
        if product_mix:
            for product, count in product_mix.get('counts', {}).items():
                if count < 5:  # Minimum units threshold
                    violations.append({
                        'rule': 'Product Mix Shortfall',
                        'severity': 'MEDIUM',
                        'message': f"Low sales for {product}: Only {count} units sold",
                        'recommendation': f'Increase focus on {product} segment. Consider promotional offers.',
                        'owner': 'Sales Head',
                        'action': f'Develop marketing strategy for {product}'
                    })
        
        return {
            'violations': violations,
            'status': 'CRITICAL' if any(v['severity'] == 'HIGH' for v in violations) else 'WARNING' if violations else 'PASS'
        }
    
    def apply_collections_rules(self, collections_df: pd.DataFrame, 
                              collections_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply collections business rules
        
        Args:
            collections_df: Collections dataframe
            collections_analysis: Collections analysis results
            
        Returns:
            Collections rule violations
        """
        violations = []
        threshold = config.business_rules.collections_target_threshold
        
        # Rule 3: Monthly collections below 85% of target
        achievement = collections_analysis.get('aop_comparison', {}).get('achievement_percentage', 100)
        if achievement < threshold:
            violations.append({
                'rule': 'Collections Target Achievement',
                'severity': 'HIGH',
                'message': f"Collections achievement is {achievement:.1f}% of target (threshold: {threshold}%)",
                'recommendation': 'Intensify collection efforts. Review overdue accounts.',
                'owner': 'Collections Team',
                'action': 'Implement aggressive collection strategy'
            })
        
        # Rule 4: Customer overdue more than 30 days
        overdue_customers = collections_analysis.get('overdue_customers', [])
        overdue_threshold = config.business_rules.overdue_days_threshold
        
        for customer in overdue_customers:
            if customer.get('overdue_days', 0) > overdue_threshold:
                violations.append({
                    'rule': 'Customer Overdue',
                    'severity': 'HIGH',
                    'message': f"Customer {customer.get('customer_name', 'Unknown')} overdue by {customer.get('overdue_days', 0)} days",
                    'recommendation': 'Immediate follow-up required. Send reminder and escalate if needed.',
                    'owner': 'Collections Team',
                    'action': f'Contact customer and arrange payment plan',
                    'customer': customer.get('customer_name', 'Unknown'),
                    'amount': customer.get('outstanding_amount', 0)
                })
        
        # Rule 5: Cash flow leakage (milestone achieved but collection pending)
        leakage = collections_analysis.get('cashflow_leakage', [])
        for item in leakage:
            violations.append({
                'rule': 'Cash Flow Leakage',
                'severity': 'HIGH',
                'message': f"Milestone {item.get('milestone', 'Unknown')} achieved but collection pending",
                'recommendation': 'Immediately collect pending amount',
                'owner': 'Collections Team',
                'action': f"Collect ₹{item.get('amount_due', 0):,.0f} from {item.get('customer', 'Unknown')}",
                'customer': item.get('customer', 'Unknown'),
                'amount': item.get('amount_due', 0)
            })
        
        return {
            'violations': violations,
            'status': 'CRITICAL' if any(v['severity'] == 'HIGH' for v in violations) else 'WARNING' if violations else 'PASS'
        }
    
    def apply_construction_rules(self, construction_df: pd.DataFrame, 
                               construction_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply construction business rules
        
        Args:
            construction_df: Construction dataframe
            construction_analysis: Construction analysis results
            
        Returns:
            Construction rule violations
        """
        violations = []
        threshold = config.business_rules.construction_delay_threshold
        
        # Rule 6: Milestone delayed by more than 15 days
        delayed_milestones = []
        if 'Delay Days' in construction_df.columns:
            delayed = construction_df[construction_df['Delay Days'] > threshold]
            for _, row in delayed.iterrows():
                violation = {
                    'rule': 'Construction Delay',
                    'severity': 'HIGH' if row['Delay Days'] > 30 else 'MEDIUM',
                    'message': f"Milestone '{row.get('Milestone', 'Unknown')}' delayed by {row['Delay Days']} days",
                    'recommendation': 'Accelerate construction activities. Review resource allocation.',
                    'owner': 'Construction Head',
                    'action': f"Recover {row['Delay Days']} days delay",
                    'milestone': row.get('Milestone', 'Unknown'),
                    'delay_days': row['Delay Days']
                }
                violations.append(violation)
                delayed_milestones.append(row.get('Milestone', 'Unknown'))
        
        # Rule 7: Delay reason missing for delayed milestone
        missing_reason = construction_analysis.get('missing_delay_reasons', [])
        for item in missing_reason:
            violations.append({
                'rule': 'Missing Delay Reason',
                'severity': 'MEDIUM',
                'message': f"Delay reason missing for milestone '{item.get('milestone', 'Unknown')}'",
                'recommendation': 'Clarification required from construction team',
                'owner': 'Construction Head',
                'action': 'Provide reason for delay',
                'milestone': item.get('milestone', 'Unknown')
            })
        
        # Rule 8: Cost overrun (actual cost exceeds target by more than 10%)
        cost_threshold = config.business_rules.cost_overrun_threshold
        cost_analysis = construction_analysis.get('cost_impact', {})
        
        if 'Cost Impact' in construction_df.columns:
            cost_overrun = construction_df[construction_df['Cost Impact'] > 0]
            for _, row in cost_overrun.iterrows():
                # Calculate cost overrun percentage
                if 'Planned Cost' in row:
                    overrun_pct = safe_divide(row['Cost Impact'], row['Planned Cost']) * 100
                    if overrun_pct > cost_threshold:
                        violations.append({
                            'rule': 'Cost Overrun',
                            'severity': 'HIGH' if overrun_pct > 20 else 'MEDIUM',
                            'message': f"Cost overrun of {overrun_pct:.1f}% for milestone '{row.get('Milestone', 'Unknown')}'",
                            'recommendation': 'Review budget allocation and identify cost optimization opportunities.',
                            'owner': 'Finance Head',
                            'action': 'Conduct cost review and implement controls',
                            'milestone': row.get('Milestone', 'Unknown'),
                            'overrun_amount': row['Cost Impact'],
                            'overrun_percentage': overrun_pct
                        })
        
        return {
            'violations': violations,
            'status': 'CRITICAL' if any(v['severity'] == 'HIGH' for v in violations) else 'WARNING' if violations else 'PASS'
        }
    
    def apply_cashflow_rules(self, cashflow_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply cash flow business rules
        
        Args:
            cashflow_analysis: Cash flow analysis results
            
        Returns:
            Cash flow rule violations
        """
        violations = []
        
        # Check for negative cash flow
        net_cashflow = cashflow_analysis.get('net_cashflow', {})
        if net_cashflow.get('total_net_cashflow', 0) < 0:
            violations.append({
                'rule': 'Negative Cash Flow',
                'severity': 'HIGH',
                'message': f"Negative net cash flow: ₹{net_cashflow.get('total_net_cashflow', 0):,.0f}",
                'recommendation': 'Review expenses and accelerate collections.',
                'owner': 'Finance Head',
                'action': 'Implement cash flow improvement measures'
            })
        
        # Check for low cash flow coverage
        if net_cashflow.get('cashflow_ratio', 0) < 0.8:
            violations.append({
                'rule': 'Low Cash Flow Coverage',
                'severity': 'MEDIUM',
                'message': f"Cash flow ratio is {net_cashflow.get('cashflow_ratio', 0):.2f} (target: > 1.0)",
                'recommendation': 'Improve collections and manage costs better.',
                'owner': 'Finance Head',
                'action': 'Optimize working capital management'
            })
        
        return {
            'violations': violations,
            'status': 'CRITICAL' if any(v['severity'] == 'HIGH' for v in violations) else 'WARNING' if violations else 'PASS'
        }
    
    def apply_data_quality_rules(self, data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """
        Apply data quality rules
        
        Args:
            data: Dictionary of dataframes
            
        Returns:
            Data quality rule violations
        """
        violations = []
        
        for key, df in data.items():
            if df.empty:
                continue
            
            # Check for missing required fields
            required_fields = config.get_required_fields().get(key, [])
            for field in required_fields:
                if field not in df.columns:
                    violations.append({
                        'rule': 'Missing Required Field',
                        'severity': 'HIGH',
                        'message': f"Required field '{field}' missing in {key} data",
                        'recommendation': 'Check data source and ensure required fields are present',
                        'owner': 'Data Team',
                        'action': f'Add missing field {field} to {key} data'
                    })
                elif df[field].isna().sum() > 0:
                    violations.append({
                        'rule': 'Missing Values',
                        'severity': 'MEDIUM',
                        'message': f"Field '{field}' has {df[field].isna().sum()} missing values in {key} data",
                        'recommendation': 'Review data quality and fill missing values',
                        'owner': 'Data Team',
                        'action': f'Clean missing values in {field}'
                    })
            
            # Check for duplicate records
            duplicates = df.duplicated()
            if duplicates.any():
                violations.append({
                    'rule': 'Duplicate Records',
                    'severity': 'MEDIUM',
                    'message': f"Found {duplicates.sum()} duplicate records in {key} data",
                    'recommendation': 'Remove duplicate records to maintain data integrity',
                    'owner': 'Data Team',
                    'action': 'Clean duplicate records'
                })
        
        return {
            'violations': violations,
            'status': 'CRITICAL' if any(v['severity'] == 'HIGH' for v in violations) else 'WARNING' if violations else 'PASS'
        }
    
    def apply_escalation_rules(self, analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply escalation rules
        
        Args:
            analysis_results: Analysis results from all analyzers
            
        Returns:
            Escalation rule violations
        """
        violations = []
        
        # Check for cross-functional escalation conditions
        
        # Sales risk + Collections risk
        sales_risk = analysis_results.get('sales', {}).get('risks', [])
        collections_risk = analysis_results.get('collections', {}).get('risks', [])
        
        if sales_risk and collections_risk:
            violations.append({
                'rule': 'Cross-Functional Escalation',
                'severity': 'CRITICAL',
                'message': 'Sales risk AND Collections risk present - Cross-functional escalation required',
                'recommendation': 'Immediate leadership intervention needed',
                'owner': 'Leadership',
                'action': 'Conduct cross-functional review meeting',
                'type': 'Sales + Collections'
            })
        
        # Sales risk + Construction risk
        construction_risk = analysis_results.get('construction', {}).get('risks', [])
        
        if sales_risk and construction_risk:
            violations.append({
                'rule': 'Cross-Functional Escalation',
                'severity': 'CRITICAL',
                'message': 'Sales risk AND Construction risk present - Cross-functional escalation required',
                'recommendation': 'Immediate leadership intervention needed',
                'owner': 'Leadership',
                'action': 'Conduct cross-functional review meeting',
                'type': 'Sales + Construction'
            })
        
        return {
            'violations': violations,
            'status': 'CRITICAL' if violations else 'PASS'
        }
    
    def generate_rule_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate summary of all rule applications
        
        Args:
            results: Results from all rule applications
            
        Returns:
            Rule summary
        """
        total_violations = 0
        critical_violations = 0
        high_violations = 0
        medium_violations = 0
        
        for key, value in results.items():
            if isinstance(value, dict) and 'violations' in value:
                violations = value.get('violations', [])
                total_violations += len(violations)
                critical_violations += sum(1 for v in violations if v.get('severity') == 'CRITICAL')
                high_violations += sum(1 for v in violations if v.get('severity') == 'HIGH')
                medium_violations += sum(1 for v in violations if v.get('severity') == 'MEDIUM')
        
        return {
            'total_violations': total_violations,
            'critical_violations': critical_violations,
            'high_violations': high_violations,
            'medium_violations': medium_violations,
            'overall_status': 'CRITICAL' if critical_violations > 0 else 'WARNING' if total_violations > 0 else 'PASS'
        }
    
    def get_rules_applied(self) -> List[str]:
        """
        Get list of applied rules
        
        Returns:
            List of rule names
        """
        return [
            'Sales Target Achievement',
            'Product Mix Shortfall',
            'Collections Target Achievement',
            'Customer Overdue',
            'Cash Flow Leakage',
            'Construction Delay',
            'Missing Delay Reason',
            'Cost Overrun',
            'Negative Cash Flow',
            'Low Cash Flow Coverage',
            'Missing Required Fields',
            'Missing Values',
            'Duplicate Records',
            'Cross-Functional Escalation'
        ]
    
    def get_violations(self) -> List[Dict[str, Any]]:
        """
        Get all violations
        
        Returns:
            List of violations
        """
        return self.violations
    
    def get_alerts(self) -> List[Dict[str, Any]]:
        """
        Get all alerts
        
        Returns:
            List of alerts
        """
        return self.alerts


# Helper function for quick rule application
def apply_all_rules(data: Dict[str, pd.DataFrame], 
                   analysis_results: Dict[str, Any]) -> Dict[str, Any]:
    """
    Quick function to apply all rules
    
    Args:
        data: Dictionary of dataframes
        analysis_results: Analysis results from all analyzers
        
    Returns:
        Rule application results
    """
    rules = BusinessRules()
    return rules.apply_all_rules(data, analysis_results)