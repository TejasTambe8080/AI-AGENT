"""
AI Summary Module
Purpose: Generate AI-powered summaries and insights
Author: AI Automation Engineer
Date: 2024
"""

import os
import json
from typing import Dict, Any, Optional
from datetime import datetime
from pathlib import Path
from src.utils.logger import get_logger
from src.utils.config_manager import config

logger = get_logger(__name__)


class AISummaryGenerator:
    """
    AI Summary Generator class to generate AI-powered summaries
    """
    
    def __init__(self):
        """Initialize AISummaryGenerator"""
        self.summary_path = Path(config.paths.ai_summary_path)
        self.summary_path.mkdir(parents=True, exist_ok=True)
        
        # Initialize OpenAI client if API key is available
        self.openai_client = None
        if config.ai.api_key and config.ai.api_key != 'your_openai_api_key_here':
            try:
                import openai
                openai.api_key = config.ai.api_key
                self.openai_client = openai
                logger.info("OpenAI client initialized")
            except Exception as e:
                logger.warning(f"Failed to initialize OpenAI client: {str(e)}")
        
        logger.info("AISummaryGenerator initialized")
    
    def generate_summary(self, data: Dict[str, Any], 
                        analysis_results: Dict[str, Any],
                        rule_results: Dict[str, Any]) -> Dict[str, str]:
        """
        Generate AI-powered summary
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results from all analyzers
            rule_results: Rule execution results
            
        Returns:
            Dictionary with summary outputs
        """
        logger.info("Generating AI summary...")
        
        summaries = {}
        
        # Generate leadership summary
        summaries['leadership'] = self.generate_leadership_summary(
            data, analysis_results, rule_results
        )
        
        # Generate action plan
        summaries['action_plan'] = self.generate_action_plan(rule_results)
        
        # Generate recommendations
        summaries['recommendations'] = self.generate_recommendations(
            data, analysis_results, rule_results
        )
        
        # Generate risk assessment
        summaries['risk_assessment'] = self.generate_risk_assessment(
            data, analysis_results, rule_results
        )
        
        # Save summaries to files
        self._save_summaries(summaries)
        
        logger.info("AI summary generated successfully")
        return summaries
    
    def generate_leadership_summary(self, data: Dict[str, Any],
                                  analysis_results: Dict[str, Any],
                                  rule_results: Dict[str, Any]) -> str:
        """
        Generate leadership summary
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results from all analyzers
            rule_results: Rule execution results
            
        Returns:
            Leadership summary text
        """
        # Prepare context for summary
        context = {
            'sales': analysis_results.get('sales', {}),
            'collections': analysis_results.get('collections', {}),
            'construction': analysis_results.get('construction', {}),
            'cashflow': analysis_results.get('cashflow', {}),
            'violations': rule_results.get('violations', []),
            'action_items': rule_results.get('action_items', []),
            'summary': rule_results.get('rule_results', {}).get('summary', {})
        }
        
        # Try using OpenAI if available
        if self.openai_client:
            try:
                summary = self._generate_with_openai(context, 'leadership')
                return summary
            except Exception as e:
                logger.warning(f"OpenAI generation failed, using fallback: {str(e)}")
        
        # Fallback to template-based summary
        return self._generate_leadership_summary_fallback(context)
    
    def _generate_with_openai(self, context: Dict[str, Any], 
                            summary_type: str) -> str:
        """
        Generate summary using OpenAI
        
        Args:
            context: Context data
            summary_type: Type of summary to generate
            
        Returns:
            Generated summary
        """
        # Prepare prompt
        if summary_type == 'leadership':
            prompt = self._get_leadership_prompt(context)
        elif summary_type == 'action_plan':
            prompt = self._get_action_plan_prompt(context)
        elif summary_type == 'recommendations':
            prompt = self._get_recommendations_prompt(context)
        elif summary_type == 'risk_assessment':
            prompt = self._get_risk_assessment_prompt(context)
        else:
            raise ValueError(f"Unknown summary type: {summary_type}")
        
        # Call OpenAI API
        response = self.openai_client.ChatCompletion.create(
            model=config.ai.model,
            messages=[
                {"role": "system", "content": "You are a senior business analyst at a real estate development company. Provide concise, professional summaries and insights."},
                {"role": "user", "content": prompt}
            ],
            temperature=config.ai.temperature,
            max_tokens=config.ai.max_tokens
        )
        
        return response.choices[0].message.content
    
    def _get_leadership_prompt(self, context: Dict[str, Any]) -> str:
        """Get prompt for leadership summary"""
        return f"""
        Based on the following real estate site performance data, provide a concise leadership summary:
        
        Sales Performance:
        - Total Sales: {context['sales'].get('total_booking_value', 0)}
        - Sales Achievement: {context['sales'].get('aop_comparison', {}).get('achievement_percentage', 0)}%
        - Units Sold: {context['sales'].get('total_units', 0)}
        
        Collections Performance:
        - Total Collections: {context['collections'].get('total_amount_collected', 0)}
        - Collections Achievement: {context['collections'].get('aop_comparison', {}).get('achievement_percentage', 0)}%
        - Overdue Amount: {context['collections'].get('total_outstanding', 0)}
        
        Construction Performance:
        - Progress: {context['construction'].get('aop_comparison', {}).get('actual_progress', 0)}%
        - Delayed Milestones: {context['construction'].get('delayed_milestones', 0)}
        - Cost Impact: {context['construction'].get('cost_impact', {}).get('total_cost_impact', 0)}
        
        Cash Flow:
        - Net Cash Flow: {context['cashflow'].get('net_cashflow', {}).get('total_net_cashflow', 0)}
        - Cash Flow Ratio: {context['cashflow'].get('net_cashflow', {}).get('cashflow_ratio', 0)}
        
        Violations:
        - Total: {len(context['violations'])}
        - Critical: {sum(1 for v in context['violations'] if v.get('severity') == 'CRITICAL')}
        - High: {sum(1 for v in context['violations'] if v.get('severity') == 'HIGH')}
        
        Provide a 2-3 paragraph executive summary highlighting:
        1. Overall performance status
        2. Key achievements and areas of concern
        3. Top 3 priorities for leadership focus
        4. Decision items requiring immediate attention
        """
    
    def _get_action_plan_prompt(self, context: Dict[str, Any]) -> str:
        """Get prompt for action plan"""
        return f"""
        Based on the following violations, create a detailed action plan:
        
        {json.dumps(context['violations'], indent=2)}
        
        For each violation, provide:
        1. Specific action steps
        2. Owner assignment
        3. Timeline (immediate, 7 days, 15 days, 30 days)
        4. Success criteria
        5. Resources required
        """
    
    def _get_recommendations_prompt(self, context: Dict[str, Any]) -> str:
        """Get prompt for recommendations"""
        return f"""
        Based on the following analysis, provide strategic recommendations:
        
        Sales: {context['sales']}
        Collections: {context['collections']}
        Construction: {context['construction']}
        Cash Flow: {context['cashflow']}
        Violations: {context['violations']}
        
        Provide 5-7 specific, actionable recommendations categorized by:
        1. Strategic (long-term)
        2. Tactical (short-term)
        3. Operational (immediate)
        """
    
    def _get_risk_assessment_prompt(self, context: Dict[str, Any]) -> str:
        """Get prompt for risk assessment"""
        return f"""
        Based on the following data, provide a risk assessment:
        
        Current Status:
        - Sales Achievement: {context['sales'].get('aop_comparison', {}).get('achievement_percentage', 0)}%
        - Collections Achievement: {context['collections'].get('aop_comparison', {}).get('achievement_percentage', 0)}%
        - Construction Progress: {context['construction'].get('aop_comparison', {}).get('actual_progress', 0)}%
        - Net Cash Flow: {context['cashflow'].get('net_cashflow', {}).get('total_net_cashflow', 0)}
        
        Violations: {len(context['violations'])}
        
        Provide a risk assessment including:
        1. Top 5 risks and their impact
        2. Risk mitigation strategies
        3. Early warning indicators
        4. Contingency plans
        """
    
    def _generate_leadership_summary_fallback(self, context: Dict[str, Any]) -> str:
        """Generate fallback leadership summary without AI"""
        summary = []
        summary.append("=" * 80)
        summary.append("GODREJ PROPERTIES - SITE PERFORMANCE & CASH FLOW REPORT")
        summary.append("=" * 80)
        summary.append(f"Report Date: {datetime.now().strftime('%B %d, %Y')}")
        summary.append("")
        
        # Summary metrics
        summary.append("EXECUTIVE SUMMARY")
        summary.append("-" * 40)
        
        sales_achievement = context['sales'].get('aop_comparison', {}).get('achievement_percentage', 0)
        collections_achievement = context['collections'].get('aop_comparison', {}).get('achievement_percentage', 0)
        construction_progress = context['construction'].get('aop_comparison', {}).get('actual_progress', 0)
        net_cashflow = context['cashflow'].get('net_cashflow', {}).get('total_net_cashflow', 0)
        
        summary.append(f"Sales Achievement: {sales_achievement:.1f}%")
        summary.append(f"Collections Achievement: {collections_achievement:.1f}%")
        summary.append(f"Construction Progress: {construction_progress:.1f}%")
        summary.append(f"Net Cash Flow: ₹{net_cashflow:,.0f}")
        summary.append(f"Total Violations: {len(context['violations'])}")
        
        summary.append("")
        summary.append("KEY OBSERVATIONS")
        summary.append("-" * 40)
        
        # Sales observations
        if sales_achievement < 80:
            summary.append("• Sales below target - Immediate focus required")
        else:
            summary.append("• Sales on track")
        
        # Collections observations
        if collections_achievement < 85:
            summary.append("• Collections below target - Need aggressive follow-up")
        else:
            summary.append("• Collections on track")
        
        # Construction observations
        if construction_progress < 80:
            summary.append("• Construction behind schedule - Need acceleration")
        else:
            summary.append("• Construction progressing well")
        
        # Cash flow observations
        if net_cashflow < 0:
            summary.append("• Negative cash flow - Immediate attention required")
        else:
            summary.append("• Positive cash flow")
        
        summary.append("")
        summary.append("TOP 3 PRIORITIES")
        summary.append("-" * 40)
        
        # Top priorities
        priorities = []
        if sales_achievement < 80:
            priorities.append("1. Boost sales performance - Achieve 80%+ target")
        if collections_achievement < 85:
            priorities.append("2. Improve collections - Target 85%+ achievement")
        if net_cashflow < 0:
            priorities.append("3. Improve cash flow - Target positive cash flow")
        if not priorities:
            priorities.append("1. Maintain current performance levels")
            priorities.append("2. Monitor key metrics closely")
            priorities.append("3. Prepare for next month targets")
        
        summary.extend(priorities)
        
        summary.append("")
        summary.append("=" * 80)
        
        return "\n".join(summary)
    
    def generate_action_plan(self, rule_results: Dict[str, Any]) -> str:
        """
        Generate action plan from rule violations
        
        Args:
            rule_results: Rule execution results
            
        Returns:
            Action plan text
        """
        action_plan = []
        action_plan.append("=" * 80)
        action_plan.append("ACTION PLAN - SITE PERFORMANCE IMPROVEMENT")
        action_plan.append("=" * 80)
        action_plan.append(f"Generated: {datetime.now().strftime('%B %d, %Y')}")
        action_plan.append("")
        
        violations = rule_results.get('violations', [])
        if not violations:
            action_plan.append("No action items required. All metrics are on track.")
            action_plan.append("")
            action_plan.append("Continue monitoring key performance indicators.")
            return "\n".join(action_plan)
        
        # Group by owner
        grouped_by_owner = {}
        for violation in violations:
            owner = violation.get('owner', 'Unassigned')
            if owner not in grouped_by_owner:
                grouped_by_owner[owner] = []
            grouped_by_owner[owner].append(violation)
        
        for owner, items in grouped_by_owner.items():
            action_plan.append(f"{owner} - Action Items")
            action_plan.append("-" * 40)
            
            for i, item in enumerate(items, 1):
                action_plan.append(f"{i}. {item.get('action', 'Action required')}")
                action_plan.append(f"   Issue: {item.get('message', '')}")
                action_plan.append(f"   Severity: {item.get('severity', 'MEDIUM')}")
                action_plan.append(f"   Due: {'Immediate' if item.get('severity') in ['CRITICAL', 'HIGH'] else 'Within 7 days'}")
                action_plan.append("")
        
        action_plan.append("=" * 80)
        return "\n".join(action_plan)
    
    def generate_recommendations(self, data: Dict[str, Any],
                               analysis_results: Dict[str, Any],
                               rule_results: Dict[str, Any]) -> str:
        """
        Generate strategic recommendations
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results from all analyzers
            rule_results: Rule execution results
            
        Returns:
            Recommendations text
        """
        recommendations = []
        recommendations.append("=" * 80)
        recommendations.append("STRATEGIC RECOMMENDATIONS")
        recommendations.append("=" * 80)
        recommendations.append("")
        
        # Use template-based recommendations
        sales_analysis = analysis_results.get('sales', {})
        collections_analysis = analysis_results.get('collections', {})
        construction_analysis = analysis_results.get('construction', {})
        cashflow_analysis = analysis_results.get('cashflow', {})
        
        recommendations.append("STRATEGIC (Long-term)")
        recommendations.append("-" * 40)
        recommendations.append("1. Implement integrated project management system for real-time tracking")
        recommendations.append("2. Develop predictive analytics for sales and collections forecasting")
        recommendations.append("3. Build data quality framework for consistent reporting")
        recommendations.append("4. Establish automated early warning system for risks")
        recommendations.append("")
        
        recommendations.append("TACTICAL (Short-term)")
        recommendations.append("-" * 40)
        
        if sales_analysis.get('aop_comparison', {}).get('achievement_percentage', 100) < 80:
            recommendations.append("1. Launch promotional campaigns for slow-moving product types")
        if collections_analysis.get('aop_comparison', {}).get('achievement_percentage', 100) < 85:
            recommendations.append("2. Implement collection drive for overdue accounts")
        if construction_analysis.get('delayed_milestones', 0) > 0:
            recommendations.append("3. Review construction timeline and resource allocation")
        
        recommendations.append("")
        recommendations.append("OPERATIONAL (Immediate)")
        recommendations.append("-" * 40)
        
        violations = rule_results.get('violations', [])
        if violations:
            for violation in violations[:3]:
                recommendations.append(f"• {violation.get('action', 'Take immediate action')}")
        
        if not violations:
            recommendations.append("• Continue current operational practices")
        
        recommendations.append("")
        recommendations.append("=" * 80)
        return "\n".join(recommendations)
    
    def generate_risk_assessment(self, data: Dict[str, Any],
                               analysis_results: Dict[str, Any],
                               rule_results: Dict[str, Any]) -> str:
        """
        Generate risk assessment
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results from all analyzers
            rule_results: Rule execution results
            
        Returns:
            Risk assessment text
        """
        risk_assessment = []
        risk_assessment.append("=" * 80)
        risk_assessment.append("RISK ASSESSMENT REPORT")
        risk_assessment.append("=" * 80)
        risk_assessment.append(f"Assessment Date: {datetime.now().strftime('%B %d, %Y')}")
        risk_assessment.append("")
        
        # Identify risks
        risks = []
        
        # Sales risk
        sales_achievement = analysis_results.get('sales', {}).get('aop_comparison', {}).get('achievement_percentage', 100)
        if sales_achievement < 80:
            risks.append({
                'risk': 'Sales Underperformance',
                'impact': 'Revenue shortfall, project delays',
                'probability': 'HIGH',
                'mitigation': 'Increase marketing efforts, review pricing strategy'
            })
        
        # Collections risk
        collections_achievement = analysis_results.get('collections', {}).get('aop_comparison', {}).get('achievement_percentage', 100)
        if collections_achievement < 85:
            risks.append({
                'risk': 'Collections Shortfall',
                'impact': 'Cash flow issues, project funding gap',
                'probability': 'HIGH',
                'mitigation': 'Intensify collection efforts, negotiate payment plans'
            })
        
        # Construction risk
        construction_progress = analysis_results.get('construction', {}).get('aop_comparison', {}).get('actual_progress', 0)
        if construction_progress < 80:
            risks.append({
                'risk': 'Construction Delay',
                'impact': 'Project completion delay, cost overrun',
                'probability': 'MEDIUM',
                'mitigation': 'Accelerate activities, review resource allocation'
            })
        
        # Cash flow risk
        net_cashflow = analysis_results.get('cashflow', {}).get('net_cashflow', {}).get('total_net_cashflow', 0)
        if net_cashflow < 0:
            risks.append({
                'risk': 'Negative Cash Flow',
                'impact': 'Funding shortage, project stoppage',
                'probability': 'HIGH',
                'mitigation': 'Reduce costs, accelerate collections'
            })
        
        risk_assessment.append("TOP 5 RISKS")
        risk_assessment.append("-" * 40)
        
        for i, risk in enumerate(risks[:5], 1):
            risk_assessment.append(f"{i}. {risk['risk']}")
            risk_assessment.append(f"   Impact: {risk['impact']}")
            risk_assessment.append(f"   Probability: {risk['probability']}")
            risk_assessment.append(f"   Mitigation: {risk['mitigation']}")
            risk_assessment.append("")
        
        risk_assessment.append("EARLY WARNING INDICATORS")
        risk_assessment.append("-" * 40)
        risk_assessment.append("• Sales achievement below 70%")
        risk_assessment.append("• Collections achievement below 80%")
        risk_assessment.append("• Construction progress below 60%")
        risk_assessment.append("• Negative cash flow for 2 consecutive months")
        risk_assessment.append("• 10+ days delay in milestone completion")
        
        risk_assessment.append("")
        risk_assessment.append("CONTINGENCY PLANS")
        risk_assessment.append("-" * 40)
        risk_assessment.append("• Fund availability: Maintain 3 months operating reserve")
        risk_assessment.append("• Resource backup: Maintain vendor/contractor backup list")
        risk_assessment.append("• Timeline buffer: Build 15% buffer in project timelines")
        risk_assessment.append("• Communication: Regular stakeholder updates")
        
        risk_assessment.append("")
        risk_assessment.append("=" * 80)
        return "\n".join(risk_assessment)
    
    def _save_summaries(self, summaries: Dict[str, str]):
        """
        Save summaries to files
        
        Args:
            summaries: Dictionary of summaries
        """
        for key, content in summaries.items():
            if key == 'leadership':
                filename = self.summary_path / f"leadership_summary_{datetime.now().strftime('%Y%m%d')}.txt"
            elif key == 'action_plan':
                filename = self.summary_path / f"action_plan_{datetime.now().strftime('%Y%m%d')}.txt"
            elif key == 'recommendations':
                filename = self.summary_path / f"recommendations_{datetime.now().strftime('%Y%m%d')}.txt"
            elif key == 'risk_assessment':
                filename = self.summary_path / f"risk_assessment_{datetime.now().strftime('%Y%m%d')}.txt"
            else:
                filename = self.summary_path / f"{key}_{datetime.now().strftime('%Y%m%d')}.txt"
            
            with open(filename, 'w') as f:
                f.write(content)
            
            logger.info(f"Summary saved: {filename}")


# Helper function for quick summary generation
def generate_summary(data: Dict[str, Any], 
                    analysis_results: Dict[str, Any],
                    rule_results: Dict[str, Any]) -> Dict[str, str]:
    """
    Quick function to generate AI summary
    
    Args:
        data: Dictionary of dataframes
        analysis_results: Analysis results from all analyzers
        rule_results: Rule execution results
        
    Returns:
        Dictionary with summary outputs
    """
    generator = AISummaryGenerator()
    return generator.generate_summary(data, analysis_results, rule_results)