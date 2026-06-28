"""
Construction Analysis Module
Purpose: Analyze construction progress and performance
Author: AI Automation Engineer
Date: 2024
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from datetime import datetime
from src.utils.logger import get_logger
from src.utils.helpers import calculate_percentage, safe_divide, days_between
from src.utils.config_manager import config

logger = get_logger(__name__)


class ConstructionAnalyzer:
    """
    Construction Analyzer class to analyze construction performance
    """
    
    def __init__(self):
        """Initialize ConstructionAnalyzer"""
        self.analysis_results = {}
        self.construction_risks = []
        self.delayed_milestones = []
        logger.info("ConstructionAnalyzer initialized")
    
    def analyze_construction(self, construction_df: pd.DataFrame, 
                           aop_df: pd.DataFrame) -> Dict[str, Any]:
        """
        Analyze construction performance
        
        Args:
            construction_df: Construction dataframe
            aop_df: AOP targets dataframe
            
        Returns:
            Dictionary with analysis results
        """
        logger.info("Starting construction analysis...")
        
        if construction_df.empty:
            logger.warning("Construction data is empty")
            return {'status': 'EMPTY', 'message': 'No construction data available'}
        
        # Calculate key metrics
        results = {
            'total_milestones': len(construction_df),
            'completed_milestones': self.count_completed(construction_df),
            'delayed_milestones': self.count_delayed(construction_df),
            'on_track_milestones': self.count_on_track(construction_df),
            'total_delay_days': construction_df['Delay Days'].sum() if 'Delay Days' in construction_df.columns else 0,
            'avg_delay_days': construction_df['Delay Days'].mean() if 'Delay Days' in construction_df.columns else 0,
            'delay_reasons': self.analyze_delay_reasons(construction_df),
            'progress_by_project': self.analyze_by_project(construction_df),
            'progress_by_milestone': self.analyze_by_milestone(construction_df),
            'cost_impact': self.analyze_cost_impact(construction_df)
        }
        
        # Compare with AOP
        if not aop_df.empty:
            results['aop_comparison'] = self.compare_with_aop(construction_df, aop_df)
        
        # Identify risks
        results['risks'] = self.identify_construction_risks(construction_df, aop_df)
        results['missing_delay_reasons'] = self.identify_missing_delay_reasons(construction_df)
        
        self.analysis_results = results
        self.delayed_milestones = results.get('delayed_milestones_list', [])
        logger.info("Construction analysis completed successfully")
        return results
    
    def count_completed(self, df: pd.DataFrame) -> int:
        """
        Count completed milestones
        
        Args:
            df: Construction dataframe
            
        Returns:
            Number of completed milestones
        """
        if 'Actual Progress' in df.columns:
            return len(df[df['Actual Progress'] >= 100])
        return 0
    
    def count_delayed(self, df: pd.DataFrame) -> int:
        """
        Count delayed milestones
        
        Args:
            df: Construction dataframe
            
        Returns:
            Number of delayed milestones
        """
        threshold = config.business_rules.construction_delay_threshold
        
        if 'Delay Days' in df.columns:
            delayed = df[df['Delay Days'] > threshold]
            return len(delayed)
        return 0
    
    def count_on_track(self, df: pd.DataFrame) -> int:
        """
        Count on-track milestones
        
        Args:
            df: Construction dataframe
            
        Returns:
            Number of on-track milestones
        """
        threshold = config.business_rules.construction_delay_threshold
        
        if 'Delay Days' in df.columns:
            on_track = df[
                (df['Delay Days'] <= threshold) & 
                (df['Delay Days'] >= 0)
            ]
            return len(on_track)
        return 0
    
    def analyze_delay_reasons(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Analyze delay reasons
        
        Args:
            df: Construction dataframe
            
        Returns:
            Delay reason analysis
        """
        delay_analysis = {}
        
        if 'Delay Reason' in df.columns:
            # Get delay reasons for delayed milestones
            delayed = df[df['Delay Days'] > 0]
            
            if not delayed.empty:
                reason_counts = delayed['Delay Reason'].value_counts()
                
                delay_analysis = {
                    'top_reasons': reason_counts.head(5).to_dict(),
                    'reason_distribution': reason_counts.to_dict(),
                    'unique_reasons': delayed['Delay Reason'].nunique(),
                    'most_common_reason': delayed['Delay Reason'].mode().iloc[0] if not delayed.empty else 'None'
                }
        
        return delay_analysis
    
    def analyze_by_project(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Analyze construction by project
        
        Args:
            df: Construction dataframe
            
        Returns:
            Project-wise construction analysis
        """
        if 'Project' not in df.columns:
            return pd.DataFrame()
        
        project_analysis = df.groupby('Project').agg({
            'Actual Progress': 'mean' if 'Actual Progress' in df.columns else 'count',
            'Delay Days': 'sum' if 'Delay Days' in df.columns else 'count',
            'Milestone': 'count'
        }).reset_index()
        
        if 'Actual Progress' in df.columns:
            project_analysis['Avg Progress'] = project_analysis['Actual Progress'].round(2)
        
        if 'Delay Days' in df.columns:
            project_analysis['Total Delays'] = project_analysis['Delay Days']
        
        return project_analysis
    
    def analyze_by_milestone(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Analyze construction by milestone
        
        Args:
            df: Construction dataframe
            
        Returns:
            Milestone-wise construction analysis
        """
        if 'Milestone' not in df.columns:
            return pd.DataFrame()
        
        milestone_analysis = df.groupby('Milestone').agg({
            'Actual Progress': 'mean' if 'Actual Progress' in df.columns else 'count',
            'Delay Days': 'sum' if 'Delay Days' in df.columns else 'count'
        }).reset_index()
        
        if 'Actual Progress' in df.columns:
            milestone_analysis['Avg Progress'] = milestone_analysis['Actual Progress'].round(2)
        
        return milestone_analysis
    
    def analyze_cost_impact(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Analyze cost impact of delays
        
        Args:
            df: Construction dataframe
            
        Returns:
            Cost impact analysis
        """
        cost_analysis = {}
        
        if 'Cost Impact' in df.columns:
            cost_analysis = {
                'total_cost_impact': df['Cost Impact'].sum(),
                'avg_cost_impact': df['Cost Impact'].mean(),
                'max_cost_impact': df['Cost Impact'].max(),
                'min_cost_impact': df['Cost Impact'].min(),
                'delayed_cost_impact': df[df['Delay Days'] > 0]['Cost Impact'].sum()
            }
        
        return cost_analysis
    
    def compare_with_aop(self, df: pd.DataFrame, aop_df: pd.DataFrame) -> Dict[str, Any]:
        """
        Compare construction with AOP targets
        
        Args:
            df: Construction dataframe
            aop_df: AOP targets dataframe
            
        Returns:
            Comparison results
        """
        # Filter AOP for construction targets
        aop_construction = aop_df[aop_df['Metric'].str.contains('Construction', case=False, na=False)]
        
        if aop_construction.empty:
            return {'status': 'No AOP targets found'}
        
        actual_progress = df['Actual Progress'].mean() if 'Actual Progress' in df.columns else 0
        target_progress = aop_construction['Target Value'].mean() if 'Target Value' in aop_construction.columns else 0
        
        return {
            'actual_progress': actual_progress,
            'target_progress': target_progress,
            'variance': actual_progress - target_progress,
            'achievement_percentage': safe_divide(actual_progress, target_progress) * 100
        }
    
    def identify_construction_risks(self, df: pd.DataFrame, 
                                  aop_df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Identify construction risks based on business rules
        
        Args:
            df: Construction dataframe
            aop_df: AOP targets dataframe
            
        Returns:
            List of construction risks
        """
        risks = []
        threshold = config.business_rules.construction_delay_threshold
        
        # Check for delayed milestones
        if 'Delay Days' in df.columns:
            delayed = df[df['Delay Days'] > threshold]
            
            if not delayed.empty:
                for _, row in delayed.iterrows():
                    risks.append({
                        'type': 'Construction Risk',
                        'severity': 'HIGH' if row['Delay Days'] > 30 else 'MEDIUM',
                        'message': f"Milestone '{row.get('Milestone', 'Unknown')}' delayed by {row['Delay Days']} days",
                        'project': row.get('Project', 'Unknown'),
                        'milestone': row.get('Milestone', 'Unknown'),
                        'delay_days': row['Delay Days'],
                        'recommendation': 'Accelerate construction activities. Review resource allocation and schedule.'
                    })
        
        # Check for cost overrun
        if 'Cost Impact' in df.columns and 'Delay Days' in df.columns:
            cost_overrun = df[df['Cost Impact'] > 0]
            if not cost_overrun.empty:
                for _, row in cost_overrun.iterrows():
                    risks.append({
                        'type': 'Cost Overrun Risk',
                        'severity': 'HIGH' if row['Cost Impact'] > 100000 else 'MEDIUM',
                        'message': f"Cost overrun of ₹{row['Cost Impact']:,.0f} for milestone '{row.get('Milestone', 'Unknown')}'",
                        'project': row.get('Project', 'Unknown'),
                        'milestone': row.get('Milestone', 'Unknown'),
                        'cost_overrun': row['Cost Impact'],
                        'recommendation': 'Review budget allocation and identify cost optimization opportunities.'
                    })
        
        self.construction_risks = risks
        return risks
    
    def identify_missing_delay_reasons(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Identify milestones with missing delay reasons
        
        Args:
            df: Construction dataframe
            
        Returns:
            List of milestones with missing delay reasons
        """
        missing_reasons = []
        
        if 'Delay Reason' in df.columns and 'Delay Days' in df.columns:
            delayed = df[df['Delay Days'] > 0]
            missing = delayed[delayed['Delay Reason'].str.strip() == '']
            
            if not missing.empty:
                for _, row in missing.iterrows():
                    missing_reasons.append({
                        'project': row.get('Project', 'Unknown'),
                        'milestone': row.get('Milestone', 'Unknown'),
                        'delay_days': row['Delay Days'],
                        'issue': 'Missing delay reason for delayed milestone',
                        'recommendation': 'Clarification required from construction team'
                    })
        
        return missing_reasons
    
    def get_analysis_results(self) -> Dict[str, Any]:
        """
        Get construction analysis results
        
        Returns:
            Analysis results dictionary
        """
        return self.analysis_results
    
    def get_construction_risks(self) -> List[Dict[str, Any]]:
        """
        Get identified construction risks
        
        Returns:
            List of construction risks
        """
        return self.construction_risks
    
    def get_delayed_milestones(self) -> List[Dict[str, Any]]:
        """
        Get list of delayed milestones
        
        Returns:
            List of delayed milestones
        """
        return self.delayed_milestones


# Helper function for quick construction analysis
def analyze_construction(construction_df: pd.DataFrame, aop_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Quick function to analyze construction
    
    Args:
        construction_df: Construction dataframe
        aop_df: AOP targets dataframe
        
    Returns:
        Analysis results
    """
    analyzer = ConstructionAnalyzer()
    return analyzer.analyze_construction(construction_df, aop_df)