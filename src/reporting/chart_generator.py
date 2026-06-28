"""
Chart Generator Module
Purpose: Generate visual charts for reports
Author: AI Automation Engineer
Date: 2024
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend

from src.utils.logger import get_logger
from src.utils.config_manager import config
from src.utils.helpers import safe_divide

logger = get_logger(__name__)


class ChartGenerator:
    """
    Chart Generator class to create visualizations
    """
    
    def __init__(self):
        """Initialize ChartGenerator"""
        self.chart_path = Path(config.paths.chart_path)
        self.chart_path.mkdir(parents=True, exist_ok=True)
        
        # Set style
        plt.style.use('seaborn-v0_8-whitegrid')
        sns.set_palette("husl")
        
        logger.info(f"ChartGenerator initialized. Output path: {self.chart_path}")
    
    def generate_all_charts(self, data: Dict[str, pd.DataFrame], 
                           analysis_results: Dict[str, Any]) -> Dict[str, str]:
        """
        Generate all charts
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results
            
        Returns:
            Dictionary with chart file paths
        """
        logger.info("Generating all charts...")
        
        charts = {}
        
        # Sales charts
        charts['sales_vs_target'] = self.plot_sales_vs_target(data, analysis_results)
        charts['product_mix'] = self.plot_product_mix(data, analysis_results)
        
        # Collections charts
        charts['collections_vs_target'] = self.plot_collections_vs_target(data, analysis_results)
        charts['collections_trend'] = self.plot_collections_trend(data, analysis_results)
        
        # Construction charts
        charts['construction_progress'] = self.plot_construction_progress(data, analysis_results)
        charts['construction_delays'] = self.plot_construction_delays(data, analysis_results)
        
        # Cash flow charts
        charts['cash_flow'] = self.plot_cash_flow(data, analysis_results)
        charts['cash_flow_trend'] = self.plot_cash_flow_trend(data, analysis_results)
        
        # Cost variance
        charts['cost_variance'] = self.plot_cost_variance(data, analysis_results)
        
        # Summary dashboard
        charts['dashboard'] = self.plot_dashboard(data, analysis_results)
        
        logger.info(f"All charts generated successfully in {self.chart_path}")
        return charts
    
    def plot_sales_vs_target(self, data: Dict[str, pd.DataFrame], 
                           analysis_results: Dict[str, Any]) -> str:
        """
        Plot sales vs target
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results
            
        Returns:
            Chart file path
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        sales_analysis = analysis_results.get('sales', {})
        aop_comparison = sales_analysis.get('aop_comparison', {})
        
        if aop_comparison:
            categories = ['Actual Sales', 'Target Sales']
            values = [
                aop_comparison.get('actual_sales', 0),
                aop_comparison.get('target_sales', 0)
            ]
            
            bars = ax.bar(categories, values, color=['#2ecc71', '#3498db'])
            
            # Add value labels
            for bar, value in zip(bars, values):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'₹{value/1e6:.1f}M',
                       ha='center', va='bottom')
            
            ax.set_title('Sales vs Target', fontsize=14, fontweight='bold')
            ax.set_ylabel('Amount (₹)')
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        filename = self.chart_path / 'sales_vs_target.png'
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        
        return str(filename)
    
    def plot_product_mix(self, data: Dict[str, pd.DataFrame], 
                        analysis_results: Dict[str, Any]) -> str:
        """
        Plot product mix
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results
            
        Returns:
            Chart file path
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        product_mix = analysis_results.get('sales', {}).get('product_mix', {})
        
        if product_mix:
            # Pie chart for counts
            counts = product_mix.get('counts', {})
            if counts:
                ax1.pie(counts.values(), labels=counts.keys(), autopct='%1.1f%%', startangle=90)
                ax1.set_title('Product Mix - Units', fontsize=12, fontweight='bold')
            
            # Bar chart for values
            values = product_mix.get('values', {})
            if values:
                ax2.bar(values.keys(), values.values(), color=['#e74c3c', '#f39c12', '#2ecc71'])
                ax2.set_title('Product Mix - Revenue', fontsize=12, fontweight='bold')
                ax2.set_ylabel('Revenue (₹)')
                ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        filename = self.chart_path / 'product_mix.png'
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        
        return str(filename)
    
    def plot_collections_vs_target(self, data: Dict[str, pd.DataFrame], 
                                 analysis_results: Dict[str, Any]) -> str:
        """
        Plot collections vs target
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results
            
        Returns:
            Chart file path
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        collections_analysis = analysis_results.get('collections', {})
        aop_comparison = collections_analysis.get('aop_comparison', {})
        
        if aop_comparison:
            categories = ['Actual Collections', 'Target Collections']
            values = [
                aop_comparison.get('actual_collections', 0),
                aop_comparison.get('target_collections', 0)
            ]
            
            bars = ax.bar(categories, values, color=['#2ecc71', '#3498db'])
            
            # Add value labels
            for bar, value in zip(bars, values):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'₹{value/1e6:.1f}M',
                       ha='center', va='bottom')
            
            ax.set_title('Collections vs Target', fontsize=14, fontweight='bold')
            ax.set_ylabel('Amount (₹)')
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        filename = self.chart_path / 'collections_vs_target.png'
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        
        return str(filename)
    
    def plot_collections_trend(self, data: Dict[str, pd.DataFrame], 
                             analysis_results: Dict[str, Any]) -> str:
        """
        Plot collections trend
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results
            
        Returns:
            Chart file path
        """
        fig, ax = plt.subplots(figsize=(12, 6))
        
        collection_trends = analysis_results.get('collections', {}).get('collection_trends', pd.DataFrame())
        
        if not collection_trends.empty:
            ax.plot(collection_trends['Month'], collection_trends['Amount Collected'], 
                   marker='o', linewidth=2, color='#3498db')
            
            ax.set_title('Collections Trend', fontsize=14, fontweight='bold')
            ax.set_xlabel('Month')
            ax.set_ylabel('Amount Collected (₹)')
            ax.grid(True, alpha=0.3)
            ax.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        filename = self.chart_path / 'collections_trend.png'
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        
        return str(filename)
    
    def plot_construction_progress(self, data: Dict[str, pd.DataFrame], 
                                 analysis_results: Dict[str, Any]) -> str:
        """
        Plot construction progress
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results
            
        Returns:
            Chart file path
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        construction_analysis = analysis_results.get('construction', {})
        progress_by_project = construction_analysis.get('progress_by_project', pd.DataFrame())
        
        if not progress_by_project.empty and 'Avg Progress' in progress_by_project.columns:
            projects = progress_by_project['Project']
            progress = progress_by_project['Avg Progress']
            
            bars = ax.bar(projects, progress, color=['#2ecc71' if p >= 80 else '#f39c12' if p >= 50 else '#e74c3c' 
                                                    for p in progress])
            
            # Add value labels
            for bar, value in zip(bars, progress):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{value:.1f}%',
                       ha='center', va='bottom')
            
            ax.set_title('Construction Progress by Project', fontsize=14, fontweight='bold')
            ax.set_ylabel('Progress (%)')
            ax.set_ylim(0, 100)
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        filename = self.chart_path / 'construction_progress.png'
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        
        return str(filename)
    
    def plot_construction_delays(self, data: Dict[str, pd.DataFrame], 
                               analysis_results: Dict[str, Any]) -> str:
        """
        Plot construction delays
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results
            
        Returns:
            Chart file path
        """
        fig, ax = plt.subplots(figsize=(12, 6))
        
        construction_df = data.get('construction', pd.DataFrame())
        
        if not construction_df.empty and 'Delay Days' in construction_df.columns:
            # Group by project
            project_delays = construction_df.groupby('Project')['Delay Days'].sum().reset_index()
            
            bars = ax.bar(project_delays['Project'], project_delays['Delay Days'],
                         color=['#e74c3c' if d > 30 else '#f39c12' if d > 15 else '#2ecc71' 
                               for d in project_delays['Delay Days']])
            
            # Add value labels
            for bar, value in zip(bars, project_delays['Delay Days']):
                height = bar.get_height()
                if height > 0:
                    ax.text(bar.get_x() + bar.get_width()/2., height,
                           f'{int(value)} days',
                           ha='center', va='bottom')
            
            ax.set_title('Construction Delays by Project', fontsize=14, fontweight='bold')
            ax.set_ylabel('Total Delay Days')
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        filename = self.chart_path / 'construction_delays.png'
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        
        return str(filename)
    
    def plot_cash_flow(self, data: Dict[str, pd.DataFrame], 
                     analysis_results: Dict[str, Any]) -> str:
        """
        Plot cash flow summary
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results
            
        Returns:
            Chart file path
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        cashflow_analysis = analysis_results.get('cashflow', {})
        
        # Get cash flow components
        inflows = cashflow_analysis.get('inflows', {}).get('total_collections', 0)
        outflows = cashflow_analysis.get('outflows', {}).get('total_construction_costs', 0)
        net = cashflow_analysis.get('net_cashflow', {}).get('total_net_cashflow', 0)
        
        categories = ['Inflows', 'Outflows', 'Net Cash Flow']
        values = [inflows, outflows, net]
        colors = ['#2ecc71' if v >= 0 else '#e74c3c' for v in [inflows, outflows, net]]
        
        bars = ax.bar(categories, values, color=colors)
        
        # Add value labels
        for bar, value in zip(bars, values):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'₹{value/1e6:.1f}M',
                   ha='center', va='bottom' if value >= 0 else 'top')
        
        ax.set_title('Cash Flow Summary', fontsize=14, fontweight='bold')
        ax.set_ylabel('Amount (₹)')
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        filename = self.chart_path / 'cash_flow.png'
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        
        return str(filename)
    
    def plot_cash_flow_trend(self, data: Dict[str, pd.DataFrame], 
                           analysis_results: Dict[str, Any]) -> str:
        """
        Plot cash flow trend
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results
            
        Returns:
            Chart file path
        """
        fig, ax = plt.subplots(figsize=(12, 6))
        
        cashflow_trends = analysis_results.get('cashflow', {}).get('cashflow_trends', pd.DataFrame())
        
        if not cashflow_trends.empty:
            # Pivot for plotting
            pivot_df = cashflow_trends.pivot(index='Month', columns='Type', values='Amount')
            
            pivot_df.plot(kind='bar', ax=ax)
            
            ax.set_title('Cash Flow Trend', fontsize=14, fontweight='bold')
            ax.set_xlabel('Month')
            ax.set_ylabel('Amount (₹)')
            ax.legend(loc='upper left')
            ax.grid(True, alpha=0.3)
            ax.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        filename = self.chart_path / 'cash_flow_trend.png'
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        
        return str(filename)
    
    def plot_cost_variance(self, data: Dict[str, pd.DataFrame], 
                         analysis_results: Dict[str, Any]) -> str:
        """
        Plot cost variance
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results
            
        Returns:
            Chart file path
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        construction_df = data.get('construction', pd.DataFrame())
        
        if not construction_df.empty and 'Cost Impact' in construction_df.columns:
            # Group by project
            cost_impact = construction_df.groupby('Project')['Cost Impact'].sum().reset_index()
            
            colors = ['#e74c3c' if c > 0 else '#2ecc71' for c in cost_impact['Cost Impact']]
            
            bars = ax.bar(cost_impact['Project'], cost_impact['Cost Impact'], color=colors)
            
            # Add value labels
            for bar, value in zip(bars, cost_impact['Cost Impact']):
                height = bar.get_height()
                if abs(value) > 0:
                    ax.text(bar.get_x() + bar.get_width()/2., height,
                           f'₹{value/1e3:.0f}K',
                           ha='center', va='bottom' if value >= 0 else 'top')
            
            ax.set_title('Cost Variance by Project', fontsize=14, fontweight='bold')
            ax.set_ylabel('Cost Impact (₹)')
            ax.grid(True, alpha=0.3)
            ax.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
        
        plt.tight_layout()
        filename = self.chart_path / 'cost_variance.png'
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        
        return str(filename)
    
    def plot_dashboard(self, data: Dict[str, pd.DataFrame], 
                     analysis_results: Dict[str, Any]) -> str:
        """
        Plot comprehensive dashboard
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results
            
        Returns:
            Chart file path
        """
        fig, axes = plt.subplots(2, 2, figsize=(14, 12))
        
        # Sales vs Target
        sales_analysis = analysis_results.get('sales', {})
        aop_sales = sales_analysis.get('aop_comparison', {})
        if aop_sales:
            ax = axes[0, 0]
            categories = ['Actual', 'Target']
            values = [aop_sales.get('actual_sales', 0), aop_sales.get('target_sales', 0)]
            ax.bar(categories, values, color=['#2ecc71', '#3498db'])
            ax.set_title('Sales vs Target', fontweight='bold')
            ax.set_ylabel('Amount (₹)')
            ax.grid(True, alpha=0.3)
        
        # Collections vs Target
        collections_analysis = analysis_results.get('collections', {})
        aop_collections = collections_analysis.get('aop_comparison', {})
        if aop_collections:
            ax = axes[0, 1]
            categories = ['Actual', 'Target']
            values = [aop_collections.get('actual_collections', 0), aop_collections.get('target_collections', 0)]
            ax.bar(categories, values, color=['#2ecc71', '#3498db'])
            ax.set_title('Collections vs Target', fontweight='bold')
            ax.set_ylabel('Amount (₹)')
            ax.grid(True, alpha=0.3)
        
        # Construction Progress
        construction_analysis = analysis_results.get('construction', {})
        progress = construction_analysis.get('aop_comparison', {})
        if progress:
            ax = axes[1, 0]
            categories = ['Actual', 'Target']
            values = [progress.get('actual_progress', 0), progress.get('target_progress', 0)]
            ax.bar(categories, values, color=['#2ecc71', '#3498db'])
            ax.set_title('Construction Progress vs Target', fontweight='bold')
            ax.set_ylabel('Progress (%)')
            ax.grid(True, alpha=0.3)
        
        # Cash Flow
        cashflow_analysis = analysis_results.get('cashflow', {})
        net_cashflow = cashflow_analysis.get('net_cashflow', {})
        if net_cashflow:
            ax = axes[1, 1]
            categories = ['Inflows', 'Outflows', 'Net']
            values = [
                cashflow_analysis.get('inflows', {}).get('total_collections', 0),
                cashflow_analysis.get('outflows', {}).get('total_construction_costs', 0),
                net_cashflow.get('total_net_cashflow', 0)
            ]
            colors = ['#2ecc71', '#e74c3c', '#3498db' if values[2] >= 0 else '#e74c3c']
            ax.bar(categories, values, color=colors)
            ax.set_title('Cash Flow Summary', fontweight='bold')
            ax.set_ylabel('Amount (₹)')
            ax.grid(True, alpha=0.3)
        
        plt.suptitle('Performance Dashboard', fontsize=16, fontweight='bold')
        plt.tight_layout()
        filename = self.chart_path / 'dashboard.png'
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        
        return str(filename)


# Helper function for quick chart generation
def generate_all_charts(data: Dict[str, pd.DataFrame], 
                       analysis_results: Dict[str, Any]) -> Dict[str, str]:
    """
    Quick function to generate all charts
    
    Args:
        data: Dictionary of dataframes
        analysis_results: Analysis results from all analyzers
        
    Returns:
        Dictionary with chart file paths
    """
    generator = ChartGenerator()
    return generator.generate_all_charts(data, analysis_results)