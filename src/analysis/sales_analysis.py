"""
Sales Analysis Module
Purpose: Analyze sales performance against targets
Author: AI Automation Engineer
Date: 2024
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from src.utils.logger import get_logger
from src.utils.helpers import calculate_percentage, safe_divide
from src.utils.config_manager import config

logger = get_logger(__name__)


class SalesAnalyzer:
    """
    Sales Analyzer class to analyze sales performance
    """
    
    def __init__(self):
        """Initialize SalesAnalyzer"""
        self.analysis_results = {}
        self.sales_risks = []
        logger.info("SalesAnalyzer initialized")
    
    def analyze_sales(self, sales_df: pd.DataFrame, aop_df: pd.DataFrame) -> Dict[str, Any]:
        """
        Analyze sales performance
        
        Args:
            sales_df: Sales dataframe
            aop_df: AOP targets dataframe
            
        Returns:
            Dictionary with analysis results
        """
        logger.info("Starting sales analysis...")
        
        if sales_df.empty:
            logger.warning("Sales data is empty")
            return {'status': 'EMPTY', 'message': 'No sales data available'}
        
        # Calculate key metrics
        results = {
            'total_booking_value': sales_df['Booking Value'].sum(),
            'total_payment_received': sales_df['Payment Received'].sum() if 'Payment Received' in sales_df.columns else 0,
            'total_units': len(sales_df),
            'unique_projects': sales_df['Project'].nunique() if 'Project' in sales_df.columns else 0,
            'unique_customers': sales_df['Customer Name'].nunique() if 'Customer Name' in sales_df.columns else 0,
            'product_mix': self.analyze_product_mix(sales_df),
            'monthly_sales': self.analyze_monthly_sales(sales_df),
            'sales_by_project': self.analyze_sales_by_project(sales_df),
            'sales_by_owner': self.analyze_sales_by_owner(sales_df),
            'status_distribution': self.analyze_status_distribution(sales_df)
        }
        
        # Compare with AOP
        if not aop_df.empty:
            results['aop_comparison'] = self.compare_with_aop(sales_df, aop_df)
            results['sales_achievement_percentage'] = self.calculate_achievement(sales_df, aop_df)
        
        # Identify risks
        results['risks'] = self.identify_sales_risks(sales_df, aop_df)
        
        self.analysis_results = results
        logger.info("Sales analysis completed successfully")
        return results
    
    def analyze_product_mix(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Analyze product mix (1BHK, 2BHK, 3BHK)
        
        Args:
            df: Sales dataframe
            
        Returns:
            Product mix analysis
        """
        product_mix = {}
        
        if 'Product Type' in df.columns:
            product_counts = df['Product Type'].value_counts()
            product_values = df.groupby('Product Type')['Booking Value'].sum()
            
            product_mix = {
                'counts': product_counts.to_dict(),
                'values': product_values.to_dict(),
                'percentages': (product_counts / len(df) * 100).round(2).to_dict()
            }
        
        return product_mix
    
    def analyze_monthly_sales(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Analyze monthly sales trends
        
        Args:
            df: Sales dataframe
            
        Returns:
            Monthly sales analysis
        """
        if 'Booking Date' not in df.columns:
            return pd.DataFrame()
        
        df_copy = df.copy()
        df_copy['Month'] = pd.to_datetime(df_copy['Booking Date']).dt.to_period('M')
        
        monthly = df_copy.groupby('Month').agg({
            'Booking Value': 'sum',
            'Payment Received': 'sum' if 'Payment Received' in df_copy.columns else 'count',
            'Unit': 'count'
        }).reset_index()
        
        monthly['Month'] = monthly['Month'].astype(str)
        return monthly
    
    def analyze_sales_by_project(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Analyze sales by project
        
        Args:
            df: Sales dataframe
            
        Returns:
            Project-wise sales analysis
        """
        if 'Project' not in df.columns:
            return pd.DataFrame()
        
        project_analysis = df.groupby('Project').agg({
            'Booking Value': 'sum',
            'Unit': 'count',
            'Customer Name': 'nunique'
        }).reset_index()
        
        project_analysis.columns = ['Project', 'Total Booking Value', 'Units Sold', 'Unique Customers']
        project_analysis['Avg Booking Value'] = safe_divide(
            project_analysis['Total Booking Value'], 
            project_analysis['Units Sold']
        )
        
        return project_analysis
    
    def analyze_sales_by_owner(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Analyze sales by owner
        
        Args:
            df: Sales dataframe
            
        Returns:
            Owner-wise sales analysis
        """
        if 'Sales Owner' not in df.columns:
            return pd.DataFrame()
        
        owner_analysis = df.groupby('Sales Owner').agg({
            'Booking Value': 'sum',
            'Unit': 'count'
        }).reset_index()
        
        owner_analysis.columns = ['Sales Owner', 'Total Booking Value', 'Units Sold']
        owner_analysis['Avg Booking Value'] = safe_divide(
            owner_analysis['Total Booking Value'],
            owner_analysis['Units Sold']
        )
        
        return owner_analysis
    
    def analyze_status_distribution(self, df: pd.DataFrame) -> Dict[str, int]:
        """
        Analyze sales status distribution
        
        Args:
            df: Sales dataframe
            
        Returns:
            Status distribution
        """
        if 'Status' not in df.columns:
            return {}
        
        return df['Status'].value_counts().to_dict()
    
    def compare_with_aop(self, sales_df: pd.DataFrame, aop_df: pd.DataFrame) -> Dict[str, Any]:
        """
        Compare sales with AOP targets
        
        Args:
            sales_df: Sales dataframe
            aop_df: AOP targets dataframe
            
        Returns:
            Comparison results
        """
        # Filter AOP for sales targets
        aop_sales = aop_df[aop_df['Metric'].str.contains('Sales', case=False, na=False)]
        
        if aop_sales.empty:
            return {'status': 'No AOP targets found'}
        
        total_sales = sales_df['Booking Value'].sum()
        total_target = aop_sales['Target Value'].sum()
        
        return {
            'actual_sales': total_sales,
            'target_sales': total_target,
            'variance': total_sales - total_target,
            'variance_percentage': safe_divide(total_sales - total_target, total_target) * 100,
            'achievement_percentage': safe_divide(total_sales, total_target) * 100
        }
    
    def calculate_achievement(self, sales_df: pd.DataFrame, aop_df: pd.DataFrame) -> float:
        """
        Calculate sales achievement percentage
        
        Args:
            sales_df: Sales dataframe
            aop_df: AOP targets dataframe
            
        Returns:
            Achievement percentage
        """
        comparison = self.compare_with_aop(sales_df, aop_df)
        return comparison.get('achievement_percentage', 0)
    
    def identify_sales_risks(self, sales_df: pd.DataFrame, aop_df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Identify sales risks based on business rules
        
        Args:
            sales_df: Sales dataframe
            aop_df: AOP targets dataframe
            
        Returns:
            List of sales risks
        """
        risks = []
        threshold = config.business_rules.sales_target_threshold
        
        # Compare with AOP
        comparison = self.compare_with_aop(sales_df, aop_df)
        
        if comparison.get('achievement_percentage', 100) < threshold:
            risks.append({
                'type': 'Sales Risk',
                'severity': 'HIGH' if comparison['achievement_percentage'] < 50 else 'MEDIUM',
                'message': f"Sales achievement is {comparison['achievement_percentage']:.1f}% of target (Threshold: {threshold}%)",
                'metric': 'Booking Value',
                'actual': comparison.get('actual_sales', 0),
                'target': comparison.get('target_sales', 0),
                'variance': comparison.get('variance', 0),
                'recommendation': 'Immediate sales push required. Review sales strategy and pipeline.'
            })
        
        # Analyze product mix shortfall
        product_mix = self.analyze_product_mix(sales_df)
        if product_mix:
            for product, count in product_mix.get('counts', {}).items():
                if count < 10:  # Threshold for product shortfall
                    risks.append({
                        'type': 'Product Mix Risk',
                        'severity': 'MEDIUM',
                        'message': f"Low sales for {product}: Only {count} units sold",
                        'product': product,
                        'units_sold': count,
                        'recommendation': f'Increase focus on {product} segment. Consider promotional offers.'
                    })
        
        self.sales_risks = risks
        return risks
    
    def get_analysis_results(self) -> Dict[str, Any]:
        """
        Get sales analysis results
        
        Returns:
            Analysis results dictionary
        """
        return self.analysis_results
    
    def get_sales_risks(self) -> List[Dict[str, Any]]:
        """
        Get identified sales risks
        
        Returns:
            List of sales risks
        """
        return self.sales_risks
    
    def generate_sales_report(self, results: Dict[str, Any]) -> pd.DataFrame:
        """
        Generate sales report as dataframe
        
        Args:
            results: Analysis results
            
        Returns:
            Sales report dataframe
        """
        report_data = []
        
        # Summary metrics
        report_data.append({
            'Metric': 'Total Booking Value',
            'Value': f"₹{results.get('total_booking_value', 0):,.2f}",
            'Target': 'N/A',
            'Achievement': 'N/A',
            'Status': 'N/A'
        })
        
        report_data.append({
            'Metric': 'Total Units Sold',
            'Value': results.get('total_units', 0),
            'Target': 'N/A',
            'Achievement': 'N/A',
            'Status': 'N/A'
        })
        
        # AOP comparison
        if 'aop_comparison' in results:
            comp = results['aop_comparison']
            report_data.append({
                'Metric': 'Sales Achievement',
                'Value': f"{comp.get('achievement_percentage', 0):.1f}%",
                'Target': '100%',
                'Achievement': f"{comp.get('achievement_percentage', 0):.1f}%",
                'Status': 'ACHIEVED' if comp.get('achievement_percentage', 0) >= 80 else 'BELOW TARGET'
            })
        
        return pd.DataFrame(report_data)


# Helper function for quick sales analysis
def analyze_sales(sales_df: pd.DataFrame, aop_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Quick function to analyze sales
    
    Args:
        sales_df: Sales dataframe
        aop_df: AOP targets dataframe
        
    Returns:
        Analysis results
    """
    analyzer = SalesAnalyzer()
    return analyzer.analyze_sales(sales_df, aop_df)