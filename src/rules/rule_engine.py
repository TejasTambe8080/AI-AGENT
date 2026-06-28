"""
Rule Engine Module
Purpose: Orchestrate and execute business rules
Author: AI Automation Engineer
Date: 2024
"""

import pandas as pd
from typing import Dict, Any, List, Optional
from src.utils.logger import get_logger
from src.rules.business_rules import BusinessRules

logger = get_logger(__name__)


class RuleEngine:
    """
    Rule Engine class to orchestrate business rule execution
    """
    
    def __init__(self):
        """Initialize RuleEngine"""
        self.business_rules = BusinessRules()
        self.execution_results = {}
        self.violations = []
        logger.info("RuleEngine initialized")
    
    def execute_all_rules(self, data: Dict[str, pd.DataFrame], 
                         analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute all business rules
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results from all analyzers
            
        Returns:
            Rule execution results
        """
        logger.info("Starting rule engine execution...")
        
        # Execute rules
        results = self.business_rules.apply_all_rules(data, analysis_results)
        
        # Store results
        self.execution_results = results
        
        # Collect all violations
        for key, value in results.items():
            if isinstance(value, dict) and 'violations' in value:
                self.violations.extend(value.get('violations', []))
        
        # Generate escalation summary
        escalation_summary = self.generate_escalation_summary(results)
        
        # Generate action items
        action_items = self.generate_action_items(results)
        
        final_results = {
            'rule_results': results,
            'escalation_summary': escalation_summary,
            'action_items': action_items,
            'violations': self.violations
        }
        
        logger.info(f"Rule engine execution completed. Found {len(self.violations)} violations")
        return final_results
    
    def generate_escalation_summary(self, results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate escalation summary
        
        Args:
            results: Rule execution results
            
        Returns:
            Escalation summary
        """
        escalations = []
        
        # Check for cross-functional escalations
        escalation_results = results.get('escalation_rules', {})
        if escalation_results.get('violations'):
            for violation in escalation_results['violations']:
                if violation.get('rule') == 'Cross-Functional Escalation':
                    escalations.append({
                        'project': 'Multiple',  # This would need project-level analysis
                        'issue': violation.get('message', ''),
                        'severity': 'CRITICAL',
                        'recommendation': violation.get('recommendation', ''),
                        'owner': violation.get('owner', 'Leadership'),
                        'action': violation.get('action', ''),
                        'type': violation.get('type', 'Cross-Functional')
                    })
        
        # Add other escalations
        for key, value in results.items():
            if key != 'escalation_rules' and isinstance(value, dict) and value.get('violations'):
                for violation in value['violations']:
                    if violation.get('severity') in ['CRITICAL', 'HIGH']:
                        escalations.append({
                            'project': 'Multiple',  # This would need project-level analysis
                            'issue': violation.get('message', ''),
                            'severity': violation.get('severity', 'MEDIUM'),
                            'recommendation': violation.get('recommendation', ''),
                            'owner': violation.get('owner', 'Unknown'),
                            'action': violation.get('action', ''),
                            'type': key.replace('_rules', '').capitalize()
                        })
        
        return escalations
    
    def generate_action_items(self, results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate action items from violations
        
        Args:
            results: Rule execution results
            
        Returns:
            List of action items
        """
        action_items = []
        
        for key, value in results.items():
            if isinstance(value, dict) and value.get('violations'):
                for violation in value['violations']:
                    action_item = {
                        'id': f"ACT-{len(action_items) + 1:04d}",
                        'owner': violation.get('owner', 'Unknown'),
                        'action': violation.get('action', ''),
                        'issue': violation.get('message', ''),
                        'severity': violation.get('severity', 'MEDIUM'),
                        'recommendation': violation.get('recommendation', ''),
                        'category': key.replace('_rules', '').capitalize(),
                        'due_date': 'Immediate' if violation.get('severity') in ['CRITICAL', 'HIGH'] else 'Within 7 days'
                    }
                    action_items.append(action_item)
        
        return action_items
    
    def get_execution_results(self) -> Dict[str, Any]:
        """
        Get execution results
        
        Returns:
            Execution results
        """
        return self.execution_results
    
    def get_violations(self) -> List[Dict[str, Any]]:
        """
        Get all violations
        
        Returns:
            List of violations
        """
        return self.violations


# Helper function for quick rule execution
def execute_rules(data: Dict[str, pd.DataFrame], 
                 analysis_results: Dict[str, Any]) -> Dict[str, Any]:
    """
    Quick function to execute rules
    
    Args:
        data: Dictionary of dataframes
        analysis_results: Analysis results from all analyzers
        
    Returns:
        Rule execution results
    """
    engine = RuleEngine()
    return engine.execute_all_rules(data, analysis_results)