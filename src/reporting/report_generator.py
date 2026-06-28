"""
Report Generator Module
Purpose: Generate comprehensive reports in multiple formats
Author: AI Automation Engineer
Date: 2024
"""

import pandas as pd
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
import json
import markdown
from jinja2 import Template
from src.utils.logger import get_logger
from src.utils.config_manager import config
from src.reporting.excel_generator import ExcelGenerator
from src.reporting.chart_generator import ChartGenerator

logger = get_logger(__name__)


class ReportGenerator:
    """
    Report Generator class to generate comprehensive reports
    """
    
    def __init__(self):
        """Initialize ReportGenerator"""
        self.excel_gen = ExcelGenerator()
        self.chart_gen = ChartGenerator()
        self.report_path = Path(config.paths.report_path)
        self.report_path.mkdir(parents=True, exist_ok=True)
        logger.info("ReportGenerator initialized")
    
    def generate_all_reports(self, data: Dict[str, pd.DataFrame], 
                           analysis_results: Dict[str, Any],
                           rule_results: Dict[str, Any]) -> Dict[str, str]:
        """
        Generate all reports
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results from all analyzers
            rule_results: Rule execution results
            
        Returns:
            Dictionary with report file paths
        """
        logger.info("Generating all reports...")
        
        reports = {}
        
        # Generate Excel reports
        excel_reports = self.excel_gen.generate_all_reports(data, analysis_results, rule_results)
        reports.update(excel_reports)
        
        # Generate charts
        charts = self.chart_gen.generate_all_charts(data, analysis_results)
        reports['charts'] = charts
        
        # Generate HTML report
        reports['html_report'] = self.generate_html_report(data, analysis_results, rule_results)
        
        # Generate JSON report for API consumption
        reports['json_report'] = self.generate_json_report(data, analysis_results, rule_results)
        
        # Generate markdown report
        reports['markdown_report'] = self.generate_markdown_report(data, analysis_results, rule_results)
        
        logger.info("All reports generated successfully")
        return reports
    
    def generate_html_report(self, data: Dict[str, pd.DataFrame], 
                           analysis_results: Dict[str, Any],
                           rule_results: Dict[str, Any]) -> str:
        """
        Generate HTML report
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results from all analyzers
            rule_results: Rule execution results
            
        Returns:
            HTML report file path
        """
        filename = self.report_path / f"Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        
        # Prepare data for template
        template_data = {
            'title': 'Godrej Properties - Site Performance & Cash Flow Report',
            'date': datetime.now().strftime('%B %d, %Y'),
            'analysis_results': analysis_results,
            'rule_results': rule_results,
            'summary': rule_results.get('rule_results', {}).get('summary', {}),
            'violations': rule_results.get('violations', []),
            'action_items': rule_results.get('action_items', [])
        }
        
        # Render template
        template = self._get_html_template()
        html_content = template.render(**template_data)
        
        # Write to file
        with open(filename, 'w') as f:
            f.write(html_content)
        
        logger.info(f"HTML report generated: {filename}")
        return str(filename)
    
    def _get_html_template(self):
        """Get HTML template for reports"""
        template_str = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>{{ title }}</title>
            <meta charset="UTF-8">
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
                .container { max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
                h1 { color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }
                .date { color: #7f8c8d; margin-bottom: 20px; }
                .summary-box { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin: 20px 0; }
                .metric-card { background: #f8f9fa; padding: 15px; border-radius: 6px; border-left: 4px solid #3498db; }
                .metric-value { font-size: 24px; font-weight: bold; color: #2c3e50; }
                .metric-label { color: #7f8c8d; font-size: 14px; }
                .violation-critical { background: #fee; border-left: 4px solid #e74c3c; }
                .violation-high { background: #fff3cd; border-left: 4px solid #f39c12; }
                .violation-medium { background: #fff; border-left: 4px solid #3498db; }
                .violation-item { padding: 10px; margin: 10px 0; border-radius: 4px; }
                table { width: 100%; border-collapse: collapse; margin: 20px 0; }
                th { background: #34495e; color: white; padding: 10px; text-align: left; }
                td { padding: 10px; border-bottom: 1px solid #ecf0f1; }
                tr:hover { background: #f8f9fa; }
                .badge { display: inline-block; padding: 3px 8px; border-radius: 4px; font-size: 12px; font-weight: bold; }
                .badge-critical { background: #e74c3c; color: white; }
                .badge-high { background: #f39c12; color: white; }
                .badge-medium { background: #3498db; color: white; }
                .badge-pass { background: #2ecc71; color: white; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>{{ title }}</h1>
                <div class="date">Report Date: {{ date }}</div>
                
                <h2>Executive Summary</h2>
                <div class="summary-box">
                    <div class="metric-card">
                        <div class="metric-value">{{ summary.total_violations|default(0) }}</div>
                        <div class="metric-label">Total Violations</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value">{{ summary.critical_violations|default(0) }}</div>
                        <div class="metric-label">Critical Violations</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value">{{ summary.high_violations|default(0) }}</div>
                        <div class="metric-label">High Violations</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value">{{ summary.medium_violations|default(0) }}</div>
                        <div class="metric-label">Medium Violations</div>
                    </div>
                </div>
                
                <h2>Violations</h2>
                {% if violations %}
                    {% for violation in violations %}
                    <div class="violation-item violation-{{ violation.severity|lower }}">
                        <strong>{{ violation.rule|default('Rule Violation') }}</strong>
                        <span class="badge badge-{{ violation.severity|lower }}">{{ violation.severity }}</span>
                        <p>{{ violation.message }}</p>
                        <p><strong>Recommended Action:</strong> {{ violation.recommendation }}</p>
                        <p><strong>Owner:</strong> {{ violation.owner }}</p>
                    </div>
                    {% endfor %}
                {% else %}
                    <p>No violations found. All systems operating normally.</p>
                {% endif %}
                
                <h2>Action Items</h2>
                {% if action_items %}
                <table>
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Owner</th>
                            <th>Action</th>
                            <th>Issue</th>
                            <th>Severity</th>
                            <th>Due Date</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for item in action_items %}
                        <tr>
                            <td>{{ item.id }}</td>
                            <td>{{ item.owner }}</td>
                            <td>{{ item.action }}</td>
                            <td>{{ item.issue }}</td>
                            <td><span class="badge badge-{{ item.severity|lower }}">{{ item.severity }}</span></td>
                            <td>{{ item.due_date }}</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
                {% else %}
                    <p>No action items required.</p>
                {% endif %}
                
                <h2>Key Metrics</h2>
                <table>
                    <thead>
                        <tr>
                            <th>Metric</th>
                            <th>Value</th>
                            <th>Target</th>
                            <th>Achievement</th>
                            <th>Status</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% set sales = analysis_results.sales|default({}) %}
                        {% if sales.aop_comparison %}
                        <tr>
                            <td>Sales</td>
                            <td>{{ sales.aop_comparison.actual_sales|default(0)|round(2) }}</td>
                            <td>{{ sales.aop_comparison.target_sales|default(0)|round(2) }}</td>
                            <td>{{ sales.aop_comparison.achievement_percentage|default(0)|round(1) }}%</td>
                            <td><span class="badge badge-{{ 'pass' if sales.aop_comparison.achievement_percentage|default(0) >= 80 else 'high' }}">{{ 'On Track' if sales.aop_comparison.achievement_percentage|default(0) >= 80 else 'Below Target' }}</span></td>
                        </tr>
                        {% endif %}
                        
                        {% set collections = analysis_results.collections|default({}) %}
                        {% if collections.aop_comparison %}
                        <tr>
                            <td>Collections</td>
                            <td>{{ collections.aop_comparison.actual_collections|default(0)|round(2) }}</td>
                            <td>{{ collections.aop_comparison.target_collections|default(0)|round(2) }}</td>
                            <td>{{ collections.aop_comparison.achievement_percentage|default(0)|round(1) }}%</td>
                            <td><span class="badge badge-{{ 'pass' if collections.aop_comparison.achievement_percentage|default(0) >= 85 else 'high' }}">{{ 'On Track' if collections.aop_comparison.achievement_percentage|default(0) >= 85 else 'Below Target' }}</span></td>
                        </tr>
                        {% endif %}
                        
                        {% set construction = analysis_results.construction|default({}) %}
                        {% if construction.aop_comparison %}
                        <tr>
                            <td>Construction</td>
                            <td>{{ construction.aop_comparison.actual_progress|default(0)|round(1) }}%</td>
                            <td>{{ construction.aop_comparison.target_progress|default(0)|round(1) }}%</td>
                            <td>{{ construction.aop_comparison.achievement_percentage|default(0)|round(1) }}%</td>
                            <td><span class="badge badge-{{ 'pass' if construction.aop_comparison.actual_progress|default(0) >= 80 else 'high' }}">{{ 'On Track' if construction.aop_comparison.actual_progress|default(0) >= 80 else 'Behind Schedule' }}</span></td>
                        </tr>
                        {% endif %}
                        
                        {% set cashflow = analysis_results.cashflow|default({}) %}
                        {% if cashflow.net_cashflow %}
                        <tr>
                            <td>Net Cash Flow</td>
                            <td>{{ cashflow.net_cashflow.total_net_cashflow|default(0)|round(2) }}</td>
                            <td>N/A</td>
                            <td>{{ cashflow.net_cashflow.cashflow_ratio|default(0)|round(2) }}</td>
                            <td><span class="badge badge-{{ 'pass' if cashflow.net_cashflow.total_net_cashflow|default(0) >= 0 else 'critical' }}">{{ 'Positive' if cashflow.net_cashflow.total_net_cashflow|default(0) >= 0 else 'Negative' }}</span></td>
                        </tr>
                        {% endif %}
                    </tbody>
                </table>
            </div>
        </body>
        </html>
        """
        
        return Template(template_str)
    
    def generate_json_report(self, data: Dict[str, pd.DataFrame], 
                           analysis_results: Dict[str, Any],
                           rule_results: Dict[str, Any]) -> str:
        """
        Generate JSON report for API consumption
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results from all analyzers
            rule_results: Rule execution results
            
        Returns:
            JSON report file path
        """
        filename = self.report_path / f"Report_{datetime.now().strftime('%Y%m%d')}.json"
        
        # Convert DataFrames to dict
        report_data = {
            'timestamp': datetime.now().isoformat(),
            'analysis_results': analysis_results,
            'rule_results': rule_results,
            'summary': rule_results.get('rule_results', {}).get('summary', {})
        }
        
        with open(filename, 'w') as f:
            json.dump(report_data, f, indent=2, default=str)
        
        logger.info(f"JSON report generated: {filename}")
        return str(filename)
    
    def generate_markdown_report(self, data: Dict[str, pd.DataFrame], 
                               analysis_results: Dict[str, Any],
                               rule_results: Dict[str, Any]) -> str:
        """
        Generate Markdown report
        
        Args:
            data: Dictionary of dataframes
            analysis_results: Analysis results from all analyzers
            rule_results: Rule execution results
            
        Returns:
            Markdown report file path
        """
        filename = self.report_path / f"Report_{datetime.now().strftime('%Y%m%d')}.md"
        
        # Generate markdown content
        md_content = f"""
        # Godrej Properties - Site Performance & Cash Flow Report
        
        **Date:** {datetime.now().strftime('%B %d, %Y')}
        
        ## Executive Summary
        
        - Total Violations: {rule_results.get('rule_results', {}).get('summary', {}).get('total_violations', 0)}
        - Critical Violations: {rule_results.get('rule_results', {}).get('summary', {}).get('critical_violations', 0)}
        - High Violations: {rule_results.get('rule_results', {}).get('summary', {}).get('high_violations', 0)}
        - Medium Violations: {rule_results.get('rule_results', {}).get('summary', {}).get('medium_violations', 0)}
        
        ## Violations
        
        """
        
        for violation in rule_results.get('violations', []):
            md_content += f"""
            ### {violation.get('rule', 'Violation')} - {violation.get('severity', 'MEDIUM')}
            
            - **Message:** {violation.get('message', '')}
            - **Recommendation:** {violation.get('recommendation', '')}
            - **Owner:** {violation.get('owner', 'Unknown')}
            
            """
        
        md_content += """
        ## Action Items
        
        | ID | Owner | Action | Issue | Severity | Due Date |
        |----|-------|--------|-------|----------|----------|
        """
        
        for item in rule_results.get('action_items', []):
            md_content += f"| {item.get('id', '')} | {item.get('owner', '')} | {item.get('action', '')} | {item.get('issue', '')} | {item.get('severity', '')} | {item.get('due_date', '')} |\n"
        
        with open(filename, 'w') as f:
            f.write(md_content)
        
        logger.info(f"Markdown report generated: {filename}")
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
    generator = ReportGenerator()
    return generator.generate_all_reports(data, analysis_results, rule_results)