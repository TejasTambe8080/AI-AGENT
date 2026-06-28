"""
Cash Flow Analysis Module
Purpose: Analyze cash flow performance and trends
Author: AI Automation Engineer
Date: 2024
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from datetime import datetime
from src.utils.logger import get_logger
from src.utils.helpers import calculate_percentage, safe_divide
from src.utils.config_manager import config

logger = get_logger(__name__)


class CashFlowAnalyzer:
    """
    Cash Flow Analyzer class to analyze cash flow performance
    """
    
    def __init__(self):
        """Initialize CashFlowAnalyzer"""
        self.analysis_results = {}
        self.cashflow_risks = []
        logger.info("CashFlowAnalyzer initialized")
    
    def analyze_cashflow(self, collections_df: pd.DataFrame, 
                        construction_df: pd.DataFrame,
                        aop_df: pd.DataFrame) -> Dict[str, Any]:
        """
        Analyze cash flow
        
        Args:
            collections_df: Collections dataframe
            construction_df: Construction dataframe
            aop_df: AOP targets dataframe
            
        Returns:
            Dictionary with analysis results
        """
        logger.info("Starting cash flow analysis...")
        
        # Calculate inflows
        inflows = self.calculate_inflows(collections_df)
        
        # Calculate outflows
        outflows = self.calculate_outflows(construction_df)
        
        # Calculate net cash flow
        net_cashflow = self.calculate_net_cashflow(inflows, outflows)
        
        # Prepare results
        results = {
            'inflows': inflows,
            'outflows': outflows,
            'net_cashflow': net_cashflow,
            'cashflow_trends': self.analyze_trends(collections_df, construction_df),
            'cashflow_by_project': self.analyze_by_project(collections_df, construction_df),
            'cashflow_metrics': self.calculate_metrics(inflows, outflows)
        }
        
        # Compare with AOP
        if not aop_df.empty:
            results['aop_comparison'] = self.compare_with_aop(results, aop_df)
        
        # Identify risks
        results['risks'] = self.identify_cashflow_risks(results, aop_df)
        
        self.analysis_results = results
        logger.info("Cash flow analysis completed successfully")
        return results
    
    def calculate_inflows(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Calculate cash inflows from collections
        
        Args:
            df: Collections dataframe
            
        Returns:
            Inflow metrics
        """
        inflows = {
            'total_collections': df['Amount Collected'].sum() if 'Amount Collected' in df.columns else 0,
            'collections_this_month': self.get_this_month_collections(df),
            'collections_last_month': self.get_last_month_collections(df),
            'projected_collections': self.project_future_collections(df)
        }
        
        return inflows
    
    def get_this_month_collections(self, df: pd.DataFrame) -> float:
        """
        Get collections for current month
        
        Args:
            df: Collections dataframe
            
        Returns:
            This month's collections
        """
        if 'Collection Date' not in df.columns or 'Amount Collected' not in df.columns:
            return 0
        
        current_month = datetime.now().strftime('%Y-%m')
        df_copy = df.copy()
        df_copy['Month'] = pd.to_datetime(df_copy['Collection Date']).dt.strftime('%Y-%m')
        
        this_month = df_copy[df_copy['Month'] == current_month]
        return this_month['Amount Collected'].sum()
    
    def get_last_month_collections(self, df: pd.DataFrame) -> float:
        """
        Get collections for last month
        
        Args:
            df: Collections dataframe
            
        Returns:
            Last month's collections
        """
        if 'Collection Date' not in df.columns or 'Amount Collected' not in df.columns:
            return 0
        
        from datetime import timedelta
        last_month = (datetime.now() - timedelta(days=30)).strftime('%Y-%m')
        df_copy = df.copy()
        df_copy['Month'] = pd.to_datetime(df_copy['Collection Date']).dt.strftime('%Y-%m')
        
        last_month_data = df_copy[df_copy['Month'] == last_month]
        return last_month_data['Amount Collected'].sum()
    
    def project_future_collections(self, df: pd.DataFrame) -> float:
        """
        Project future collections based on outstanding amounts
        
        Args:
            df: Collections dataframe
            
        Returns:
            Projected collections
        """
        if 'Outstanding' not in df.columns:
            return 0
        
        # Simple projection: 60% of outstanding will be collected next month
        return df['Outstanding'].sum() * 0.6
    
    def calculate_outflows(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Calculate cash outflows from construction costs
        
        Args:
            df: Construction dataframe
            
        Returns:
            Outflow metrics
        """
        outflows = {
            'total_construction_costs': df['Cost Impact'].sum() if 'Cost Impact' in df.columns else 0,
            'planned_costs': self.calculate_planned_costs(df),
            'actual_costs': self.calculate_actual_costs(df),
            'cost_variance': 0
        }
        
        if 'Cost Impact' in df.columns:
            outflows['cost_variance'] = outflows['actual_costs'] - outflows['planned_costs']
        
        return outflows
    
    def calculate_planned_costs(self, df: pd.DataFrame) -> float:
        """
        Calculate planned construction costs
        
        Args:
            df: Construction dataframe
            
        Returns:
            Planned costs
        """
        if 'Planned Cost' in df.columns:
            return df['Planned Cost'].sum()
        return 0
    
    def calculate_actual_costs(self, df: pd.DataFrame) -> float:
        """
        Calculate actual construction costs
        
        Args:
            df: Construction dataframe
            
        Returns:
            Actual costs
        """
        if 'Actual Cost' in df.columns:
            return df['Actual Cost'].sum()
        elif 'Cost Impact' in df.columns:
            return df['Cost Impact'].sum()
        return 0
    
    def calculate_net_cashflow(self, inflows: Dict[str, Any], 
                             outflows: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate net cash flow
        
        Args:
            inflows: Inflow metrics
            outflows: Outflow metrics
            
        Returns:
            Net cash flow metrics
        """
        total_inflow = inflows['total_collections']
        total_outflow = outflows['total_construction_costs']
        
        net_cashflow = {
            'total_net_cashflow': total_inflow - total_outflow,
            'net_cashflow_this_month': inflows.get('collections_this_month', 0) - total_outflow,
            'cashflow_ratio': safe_divide(total_inflow, total_outflow)
        }
        
        return net_cashflow
    
    def analyze_trends(self, collections_df: pd.DataFrame, 
                      construction_df: pd.DataFrame) -> pd.DataFrame:
        """
        Analyze cash flow trends over time
        
        Args:
            collections_df: Collections dataframe
            construction_df: Construction dataframe
            
        Returns:
            Cash flow trends
        """
        # This would need date columns to properly analyze trends
        # Simplified implementation
        trends_data = []
        
        # Monthly collections trend
        if 'Collection Date' in collections_df.columns and 'Amount Collected' in collections_df.columns:
            df_copy = collections_df.copy()
            df_copy['Month'] = pd.to_datetime(df_copy['Collection Date']).dt.to_period('M')
            monthly_collections = df_copy.groupby('Month')['Amount Collected'].sum().reset_index()
            
            for _, row in monthly_collections.iterrows():
                trends_data.append({
                    'Month': str(row['Month']),
                    'Type': 'Collections',
                    'Amount': row['Amount Collected']
                })
        
        # Monthly construction costs trend
        if 'Planned Date' in construction_df.columns and 'Cost Impact' in construction_df.columns:
            df_copy = construction_df.copy()
            df_copy['Month'] = pd.to_datetime(df_copy['Planned Date']).dt.to_period('M')
            monthly_costs = df_copy.groupby('Month')['Cost Impact'].sum().reset_index()
            
            for _, row in monthly_costs.iterrows():
                trends_data.append({
                    'Month': str(row['Month']),
                    'Type': 'Construction Costs',
                    'Amount': row['Cost Impact']
                })
        
        return pd.DataFrame(trends_data)
    
    def analyze_by_project(self, collections_df: pd.DataFrame, 
                          construction_df: pd.DataFrame) -> pd.DataFrame:
        """
        Analyze cash flow by project
        
        Args:
            collections_df: Collections dataframe
            construction_df: Construction dataframe
            
        Returns:
            Project-wise cash flow
        """
        project_cashflow = {}
        
        # Collections by project
        if 'Project' in collections_df.columns and 'Amount Collected' in collections_df.columns:
            project_collections = collections_df.groupby('Project')['Amount Collected'].sum().to_dict()
            for project, amount in project_collections.items():
                if project not in project_cashflow:
                    project_cashflow[project] = {'collections': 0, 'costs': 0}
                project_cashflow[project]['collections'] = amount
        
        # Construction costs by project
        if 'Project' in construction_df.columns and 'Cost Impact' in construction_df.columns:
            project_costs = construction_df.groupby('Project')['Cost Impact'].sum().to_dict()
            for project, amount in project_costs.items():
                if project not in project_cashflow:
                    project_cashflow[project] = {'collections': 0, 'costs': 0}
                project_cashflow[project]['costs'] = amount
        
        # Calculate net cash flow
        for project in project_cashflow:
            project_cashflow[project]['net_cashflow'] = (
                project_cashflow[project]['collections'] - 
                project_cashflow[project]['costs']
            )
        
        # Convert to dataframe
        df = pd.DataFrame([
            {
                'Project': project,
                'Collections': data['collections'],
                'Construction Costs': data['costs'],
                'Net Cash Flow': data['net_cashflow']
            }
            for project, data in project_cashflow.items()
        ])
        
        return df
    
    def calculate_metrics(self, inflows: Dict[str, Any], 
                         outflows: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate additional cash flow metrics
        
        Args:
            inflows: Inflow metrics
            outflows: Outflow metrics
            
        Returns:
            Additional metrics
        """
        metrics = {
            'operating_cash_flow': inflows['total_collections'] - outflows['total_construction_costs'],
            'cash_flow_margin': safe_divide(inflows['total_collections'] - outflows['total_construction_costs'], 
                                          inflows['total_collections']) * 100,
            'collection_coverage': safe_divide(inflows['total_collections'], outflows['total_construction_costs'])
        }
        
        return metrics
    
    def compare_with_aop(self, results: Dict[str, Any], 
                        aop_df: pd.DataFrame) -> Dict[str, Any]:
        """
        Compare cash flow with AOP targets
        
        Args:
            results: Cash flow results
            aop_df: AOP targets dataframe
            
        Returns:
            Comparison results
        """
        # Filter AOP for cash flow targets
        aop_cashflow = aop_df[aop_df['Metric'].str.contains('Cash Flow|NCF', case=False, na=False)]
        
        if aop_cashflow.empty:
            return {'status': 'No AOP targets found'}
        
        actual_ncf = results['net_cashflow']['total_net_cashflow']
        target_ncf = aop_cashflow['Target Value'].sum()
        
        return {
            'actual_net_cashflow': actual_ncf,
            'target_net_cashflow': target_ncf,
            'variance': actual_ncf - target_ncf,
            'achievement_percentage': safe_divide(actual_ncf, target_ncf) * 100
        }
    
    def identify_cashflow_risks(self, results: Dict[str, Any], 
                              aop_df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Identify cash flow risks
        
        Args:
            results: Cash flow results
            aop_df: AOP targets dataframe
            
        Returns:
            List of cash flow risks
        """
        risks = []
        
        # Check if net cash flow is negative
        if results['net_cashflow']['total_net_cashflow'] < 0:
            risks.append({
                'type': 'Negative Cash Flow',
                'severity': 'HIGH',
                'message': f"Negative net cash flow: ₹{results['net_cashflow']['total_net_cashflow']:,.0f}",
                'metric': 'Net Cash Flow',
                'value': results['net_cashflow']['total_net_cashflow'],
                'recommendation': 'Review expenses and accelerate collections. Consider cost optimization.'
            })
        
        # Check cash flow ratio
        if results['net_cashflow']['cashflow_ratio'] < 0.8:
            risks.append({
                'type': 'Low Cash Flow Coverage',
                'severity': 'MEDIUM',
                'message': f"Cash flow ratio is {results['net_cashflow']['cashflow_ratio']:.2f} (target: > 1.0)",
                'metric': 'Cash Flow Ratio',
                'value': results['net_cashflow']['cashflow_ratio'],
                'recommendation': 'Improve collections and manage costs better.'
            })
        
        self.cashflow_risks = risks
        return risks
    
    def get_analysis_results(self) -> Dict[str, Any]:
        """
        Get cash flow analysis results
        
        Returns:
            Analysis results dictionary
        """
        return self.analysis_results
    
    def get_cashflow_risks(self) -> List[Dict[str, Any]]:
        """
        Get identified cash flow risks
        
        Returns:
            List of cash flow risks
        """
        return self.cashflow_risks


# Helper function for quick cash flow analysis
def analyze_cashflow(collections_df: pd.DataFrame, 
                    construction_df: pd.DataFrame,
                    aop_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Quick function to analyze cash flow
    
    Args:
        collections_df: Collections dataframe
        construction_df: Construction dataframe
        aop_df: AOP targets dataframe
        
    Returns:
        Analysis results
    """
    analyzer = CashFlowAnalyzer()
    return analyzer.analyze_cashflow(collections_df, construction_df, aop_df)