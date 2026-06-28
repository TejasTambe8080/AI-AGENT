"""
Collections Analysis Module
Purpose: Analyze collections performance against targets
Author: AI Automation Engineer
Date: 2024
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from datetime import datetime
from src.utils.logger import get_logger
from src.utils.helpers import calculate_percentage, safe_divide, is_overdue
from src.utils.config_manager import config

logger = get_logger(__name__)


class CollectionsAnalyzer:
    """
    Collections Analyzer class to analyze collections performance
    """
    
    def __init__(self):
        """Initialize CollectionsAnalyzer"""
        self.analysis_results = {}
        self.collection_risks = []
        self.overdue_customers = []
        logger.info("CollectionsAnalyzer initialized")
    
    def analyze_collections(self, collections_df: pd.DataFrame, 
                          aop_df: pd.DataFrame) -> Dict[str, Any]:
        """
        Analyze collections performance
        
        Args:
            collections_df: Collections dataframe
            aop_df: AOP targets dataframe
            
        Returns:
            Dictionary with analysis results
        """
        logger.info("Starting collections analysis...")
        
        if collections_df.empty:
            logger.warning("Collections data is empty")
            return {'status': 'EMPTY', 'message': 'No collections data available'}
        
        # Calculate key metrics
        results = {
            'total_demand_raised': collections_df['Demand Raised'].sum() if 'Demand Raised' in collections_df.columns else 0,
            'total_amount_collected': collections_df['Amount Collected'].sum() if 'Amount Collected' in collections_df.columns else 0,
            'total_outstanding': collections_df['Outstanding'].sum() if 'Outstanding' in collections_df.columns else 0,
            'collection_efficiency': self.calculate_efficiency(collections_df),
            'overdue_analysis': self.analyze_overdue(collections_df),
            'collections_by_project': self.analyze_by_project(collections_df),
            'collections_by_milestone': self.analyze_by_milestone(collections_df),
            'collection_trends': self.analyze_trends(collections_df)
        }
        
        # Compare with AOP
        if not aop_df.empty:
            results['aop_comparison'] = self.compare_with_aop(collections_df, aop_df)
        
        # Identify risks
        results['risks'] = self.identify_collection_risks(collections_df, aop_df)
        results['overdue_customers'] = self.identify_overdue_customers(collections_df)
        
        # Cash flow leakage
        results['cashflow_leakage'] = self.identify_cashflow_leakage(collections_df)
        
        self.analysis_results = results
        logger.info("Collections analysis completed successfully")
        return results
    
    def calculate_efficiency(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Calculate collection efficiency metrics
        
        Args:
            df: Collections dataframe
            
        Returns:
            Efficiency metrics
        """
        efficiency = {}
        
        if 'Amount Collected' in df.columns and 'Demand Raised' in df.columns:
            total_collected = df['Amount Collected'].sum()
            total_demand = df['Demand Raised'].sum()
            
            efficiency = {
                'collection_ratio': safe_divide(total_collected, total_demand) * 100,
                'total_collected': total_collected,
                'total_demand': total_demand,
                'collection_gap': total_demand - total_collected
            }
        
        return efficiency
    
    def analyze_overdue(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Analyze overdue payments
        
        Args:
            df: Collections dataframe
            
        Returns:
            Overdue analysis
        """
        overdue_analysis = {}
        
        if 'Due Date' in df.columns and 'Outstanding' in df.columns:
            df_copy = df.copy()
            
            # Calculate overdue days
            df_copy['Overdue Days'] = df_copy['Due Date'].apply(
                lambda d: (datetime.now() - d).days if pd.notna(d) else 0
            )
            
            # Identify overdue items
            overdue_items = df_copy[df_copy['Overdue Days'] > 0]
            
            overdue_analysis = {
                'total_overdue_items': len(overdue_items),
                'total_overdue_amount': overdue_items['Outstanding'].sum() if not overdue_items.empty else 0,
                'overdue_30_days': len(overdue_items[overdue_items['Overdue Days'] >= 30]),
                'overdue_60_days': len(overdue_items[overdue_items['Overdue Days'] >= 60]),
                'overdue_90_days': len(overdue_items[overdue_items['Overdue Days'] >= 90]),
                'max_overdue_days': overdue_items['Overdue Days'].max() if not overdue_items.empty else 0,
                'avg_overdue_days': overdue_items['Overdue Days'].mean() if not overdue_items.empty else 0
            }
        
        return overdue_analysis
    
    def analyze_by_project(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Analyze collections by project
        
        Args:
            df: Collections dataframe
            
        Returns:
            Project-wise collections analysis
        """
        if 'Project' not in df.columns:
            return pd.DataFrame()
        
        project_analysis = df.groupby('Project').agg({
            'Amount Collected': 'sum' if 'Amount Collected' in df.columns else 'count',
            'Outstanding': 'sum' if 'Outstanding' in df.columns else 'count',
            'Demand Raised': 'sum' if 'Demand Raised' in df.columns else 'count'
        }).reset_index()
        
        project_analysis['Collection Ratio'] = safe_divide(
            project_analysis['Amount Collected'],
            project_analysis['Demand Raised']
        ) * 100
        
        return project_analysis
    
    def analyze_by_milestone(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Analyze collections by milestone
        
        Args:
            df: Collections dataframe
            
        Returns:
            Milestone-wise collections analysis
        """
        if 'Milestone' not in df.columns:
            return pd.DataFrame()
        
        milestone_analysis = df.groupby('Milestone').agg({
            'Amount Collected': 'sum' if 'Amount Collected' in df.columns else 'count',
            'Outstanding': 'sum' if 'Outstanding' in df.columns else 'count'
        }).reset_index()
        
        if 'Amount Collected' in df.columns and 'Outstanding' in df.columns:
            milestone_analysis['Collection Ratio'] = safe_divide(
                milestone_analysis['Amount Collected'],
                milestone_analysis['Amount Collected'] + milestone_analysis['Outstanding']
            ) * 100
        
        return milestone_analysis
    
    def analyze_trends(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Analyze collection trends over time
        
        Args:
            df: Collections dataframe
            
        Returns:
            Collection trends
        """
        if 'Collection Date' not in df.columns or 'Amount Collected' not in df.columns:
            return pd.DataFrame()
        
        df_copy = df.copy()
        df_copy['Month'] = pd.to_datetime(df_copy['Collection Date']).dt.to_period('M')
        
        trends = df_copy.groupby('Month').agg({
            'Amount Collected': 'sum',
            'Outstanding': 'sum' if 'Outstanding' in df_copy.columns else 'count'
        }).reset_index()
        
        trends['Month'] = trends['Month'].astype(str)
        return trends
    
    def compare_with_aop(self, df: pd.DataFrame, aop_df: pd.DataFrame) -> Dict[str, Any]:
        """
        Compare collections with AOP targets
        
        Args:
            df: Collections dataframe
            aop_df: AOP targets dataframe
            
        Returns:
            Comparison results
        """
        # Filter AOP for collections targets
        aop_collections = aop_df[aop_df['Metric'].str.contains('Collection', case=False, na=False)]
        
        if aop_collections.empty:
            return {'status': 'No AOP targets found'}
        
        total_collected = df['Amount Collected'].sum() if 'Amount Collected' in df.columns else 0
        total_target = aop_collections['Target Value'].sum()
        
        return {
            'actual_collections': total_collected,
            'target_collections': total_target,
            'variance': total_collected - total_target,
            'variance_percentage': safe_divide(total_collected - total_target, total_target) * 100,
            'achievement_percentage': safe_divide(total_collected, total_target) * 100
        }
    
    def identify_collection_risks(self, df: pd.DataFrame, aop_df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Identify collection risks based on business rules
        
        Args:
            df: Collections dataframe
            aop_df: AOP targets dataframe
            
        Returns:
            List of collection risks
        """
        risks = []
        threshold = config.business_rules.collections_target_threshold
        
        # Compare with AOP
        comparison = self.compare_with_aop(df, aop_df)
        
        if comparison.get('achievement_percentage', 100) < threshold:
            risks.append({
                'type': 'Collections Risk',
                'severity': 'HIGH' if comparison['achievement_percentage'] < 50 else 'MEDIUM',
                'message': f"Collections achievement is {comparison['achievement_percentage']:.1f}% of target (Threshold: {threshold}%)",
                'metric': 'Amount Collected',
                'actual': comparison.get('actual_collections', 0),
                'target': comparison.get('target_collections', 0),
                'variance': comparison.get('variance', 0),
                'recommendation': 'Intensify collection efforts. Review overdue accounts and implement follow-up.'
            })
        
        return risks
    
    def identify_overdue_customers(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Identify customers with overdue payments
        
        Args:
            df: Collections dataframe
            
        Returns:
            List of overdue customers
        """
        overdue_customers = []
        
        if 'Due Date' in df.columns and 'Customer Name' in df.columns:
            df_copy = df.copy()
            
            # Calculate overdue days
            df_copy['Overdue Days'] = df_copy['Due Date'].apply(
                lambda d: (datetime.now() - d).days if pd.notna(d) else 0
            )
            
            # Filter overdue > 30 days
            overdue_items = df_copy[
                (df_copy['Overdue Days'] > config.business_rules.overdue_days_threshold) &
                (df_copy['Outstanding'] > 0)
            ]
            
            if not overdue_items.empty:
                for _, row in overdue_items.iterrows():
                    overdue_customers.append({
                        'customer_name': row.get('Customer Name', 'Unknown'),
                        'outstanding_amount': row.get('Outstanding', 0),
                        'overdue_days': row.get('Overdue Days', 0),
                        'project': row.get('Project', 'Unknown'),
                        'milestone': row.get('Milestone', 'Unknown')
                    })
        
        self.overdue_customers = overdue_customers
        return overdue_customers
    
    def identify_cashflow_leakage(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Identify cash flow leakage points
        
        Args:
            df: Collections dataframe
            
        Returns:
            List of cash flow leakage issues
        """
        leakage = []
        
        if 'Construction Milestone Achieved' in df.columns and 'Amount Collected' in df.columns:
            df_copy = df.copy()
            
            # Identify milestones achieved but collection not received
            df_copy['Collection Received'] = df_copy['Amount Collected'] > 0
            
            leakage_items = df_copy[
                (df_copy['Construction Milestone Achieved'] == True) &
                (df_copy['Collection Received'] == False)
            ]
            
            if not leakage_items.empty:
                for _, row in leakage_items.iterrows():
                    leakage.append({
                        'project': row.get('Project', 'Unknown'),
                        'milestone': row.get('Milestone', 'Unknown'),
                        'customer': row.get('Customer Name', 'Unknown'),
                        'amount_due': row.get('Outstanding', 0),
                        'impact': 'Cash flow leakage due to milestone completion without collection'
                    })
        
        return leakage
    
    def get_analysis_results(self) -> Dict[str, Any]:
        """
        Get collections analysis results
        
        Returns:
            Analysis results dictionary
        """
        return self.analysis_results
    
    def get_collection_risks(self) -> List[Dict[str, Any]]:
        """
        Get identified collection risks
        
        Returns:
            List of collection risks
        """
        return self.collection_risks
    
    def get_overdue_customers(self) -> List[Dict[str, Any]]:
        """
        Get list of overdue customers
        
        Returns:
            List of overdue customers
        """
        return self.overdue_customers


# Helper function for quick collections analysis
def analyze_collections(collections_df: pd.DataFrame, aop_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Quick function to analyze collections
    
    Args:
        collections_df: Collections dataframe
        aop_df: AOP targets dataframe
        
    Returns:
        Analysis results
    """
    analyzer = CollectionsAnalyzer()
    return analyzer.analyze_collections(collections_df, aop_df)