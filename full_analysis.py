"""
FULL ANALYSIS - Godrej Properties AI Agent
COMPLETE ENTERPRISE SOLUTION - WITH FIXED ENCODING
"""

import sys
import os
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import json
import warnings
warnings.filterwarnings('ignore')

# ============================================
# PART 1: DATA LOADING
# ============================================

def load_all_data():
    """Load and map all data"""
    
    # --- Sales ---
    sales_df = pd.read_excel('data/AI_Assignment_Input_1_Sales_SANITIZED.xlsx', header=0)
    rename_map = {
        'Project: Project Name': 'Project',
        'Unit Number': 'Unit',
        'Primary Customer: Full Name': 'Customer Name',
        'Total Agreement Amount': 'Booking Value',
        'Total Payment Received': 'Payment Received',
        'Sales Stage': 'Status',
        'Sales Owner': 'Sales Owner',
        'Type': 'Product Type',
        'Booking Date': 'Booking Date',
        'SAP Customer Code': 'Customer Code'
    }
    sales_df = sales_df.rename(columns={old: new for old, new in rename_map.items() if old in sales_df.columns})
    sales_df['Booking Value'] = pd.to_numeric(sales_df['Booking Value'], errors='coerce').fillna(0)
    sales_df['Payment Received'] = pd.to_numeric(sales_df['Payment Received'], errors='coerce').fillna(0)
    
    # --- Collections ---
    df_raw = pd.read_excel('data/AI_Assignment_Input_3_Collections_Tracker.xlsx', header=None)
    header_row = None
    for idx, row in df_raw.iterrows():
        if 'Project Name' in [str(v).strip() for v in row.values]:
            header_row = idx
            break
    if header_row is not None:
        collections_df = pd.read_excel('data/AI_Assignment_Input_3_Collections_Tracker.xlsx', header=header_row)
        collections_df = collections_df.dropna(how='all', subset=['Project Name'])
    else:
        collections_df = pd.read_excel('data/AI_Assignment_Input_3_Collections_Tracker.xlsx', header=3)
    
    rename_map = {
        'Project Name': 'Project',
        'Unit Number': 'Unit',
        'SAP Customer Code': 'Customer Code',
        'Customer Name': 'Customer Name',
        'Agreement Value': 'Agreement Value',
        'Milestone Linked': 'Milestone',
        'Demand Amount': 'Demand Raised',
        'Amount Collected': 'Amount Collected',
        'Outstanding Amount': 'Outstanding',
        'Days Overdue': 'Overdue Days',
        'Collection Status': 'Collection Status',
        'Collections Owner': 'Collections Owner',
        'Sales Owner': 'Sales Owner'
    }
    collections_df = collections_df.rename(columns={old: new for old, new in rename_map.items() if old in collections_df.columns})
    for col in ['Demand Raised', 'Amount Collected', 'Outstanding', 'Overdue Days']:
        if col in collections_df.columns:
            collections_df[col] = pd.to_numeric(collections_df[col], errors='coerce').fillna(0)
    
    # --- Construction ---
    df_raw = pd.read_excel('data/AI_Assignment_Input_2_Construction_Tracking.xlsx', header=None)
    header_row = None
    for idx, row in df_raw.iterrows():
        if 'Tower' in [str(v).strip() for v in row.values] and 'Activity' in [str(v).strip() for v in row.values]:
            header_row = idx
            break
    if header_row is not None:
        construction_df = pd.read_excel('data/AI_Assignment_Input_2_Construction_Tracking.xlsx', header=header_row)
        construction_df = construction_df.dropna(how='all', subset=['Tower'])
    else:
        construction_df = pd.read_excel('data/AI_Assignment_Input_2_Construction_Tracking.xlsx', header=2)
    
    rename_map = {
        'Activity': 'Milestone',
        'Actual Progress %': 'Actual Progress',
        'Delay Days': 'Delay Days',
        'Delay Reason': 'Delay Reason',
        'Planned Cost INR': 'Planned Cost',
        'Actual Cost INR': 'Actual Cost',
        'Additional Cost Expected INR': 'Cost Impact',
        'Responsible Owner': 'Responsible Owner',
        'Planned Start': 'Planned Date'
    }
    construction_df = construction_df.rename(columns={old: new for old, new in rename_map.items() if old in construction_df.columns})
    for col in ['Actual Progress', 'Delay Days', 'Cost Impact']:
        if col in construction_df.columns:
            construction_df[col] = pd.to_numeric(construction_df[col], errors='coerce').fillna(0)
    
    # --- AOP - Load from all sheets ---
    aop_data = {}
    excel_file = pd.ExcelFile('data/AI_Assignment_Input_4_AOP_Targets.xlsx')
    
    for sheet in excel_file.sheet_names:
        if sheet in ['Summary Targets', 'Sales Targets', 'Collections Targets', 'Construction CoC Targets', 'NCF Details Target', 'Decision Items']:
            try:
                if sheet == 'Summary Targets':
                    df = pd.read_excel('data/AI_Assignment_Input_4_AOP_Targets.xlsx', sheet_name=sheet, header=2)
                    df = df.iloc[:3]
                    df['Source'] = sheet
                    aop_data[sheet] = df
                elif sheet == 'Sales Targets':
                    df = pd.read_excel('data/AI_Assignment_Input_4_AOP_Targets.xlsx', sheet_name=sheet, header=1)
                    df['Source'] = sheet
                    aop_data[sheet] = df
                elif sheet == 'Collections Targets':
                    df = pd.read_excel('data/AI_Assignment_Input_4_AOP_Targets.xlsx', sheet_name=sheet, header=2)
                    df['Source'] = sheet
                    aop_data[sheet] = df
                elif sheet == 'Construction CoC Targets':
                    df = pd.read_excel('data/AI_Assignment_Input_4_AOP_Targets.xlsx', sheet_name=sheet, header=2)
                    df['Source'] = sheet
                    aop_data[sheet] = df
                elif sheet == 'NCF Details Target':
                    df = pd.read_excel('data/AI_Assignment_Input_4_AOP_Targets.xlsx', sheet_name=sheet, header=1)
                    df['Source'] = sheet
                    aop_data[sheet] = df
                elif sheet == 'Decision Items':
                    df = pd.read_excel('data/AI_Assignment_Input_4_AOP_Targets.xlsx', sheet_name=sheet, header=1)
                    df['Source'] = sheet
                    aop_data[sheet] = df
            except Exception as e:
                print(f"  Warning: Could not load sheet {sheet}: {e}")
    
    return sales_df, collections_df, construction_df, aop_data

# ============================================
# PART 2: AOP TARGET EXTRACTION
# ============================================

def extract_aop_targets(aop_data):
    """Extract targets from AOP data"""
    targets = {}
    
    if 'Sales Targets' in aop_data:
        sales_target_df = aop_data['Sales Targets']
        targets['sales_monthly'] = sales_target_df['Booking Value Target'].sum() if 'Booking Value Target' in sales_target_df.columns else 0
        targets['sales_product_mix'] = {
            '1BHK': sales_target_df['1BHK Units Target'].sum() if '1BHK Units Target' in sales_target_df.columns else 0,
            '2BHK': sales_target_df['2BHK Units Target'].sum() if '2BHK Units Target' in sales_target_df.columns else 0,
            '2.5BHK': sales_target_df['2.5BHK Units Target'].sum() if '2.5BHK Units Target' in sales_target_df.columns else 0,
            '3BHK': sales_target_df['3BHK Units Target'].sum() if '3BHK Units Target' in sales_target_df.columns else 0
        }
    
    if 'Collections Targets' in aop_data:
        collections_target_df = aop_data['Collections Targets']
        targets['collections_monthly'] = collections_target_df['Target Value'].sum() if 'Target Value' in collections_target_df.columns else 0
    
    if 'Construction CoC Targets' in aop_data:
        construction_target_df = aop_data['Construction CoC Targets']
        targets['coc_target'] = construction_target_df['Target Cost'].sum() if 'Target Cost' in construction_target_df.columns else 0
    
    if 'NCF Details Target' in aop_data:
        ncf_target_df = aop_data['NCF Details Target']
        targets['ncf_target'] = ncf_target_df['SPV NCF'].sum() if 'SPV NCF' in ncf_target_df.columns else 0
    
    if 'Summary Targets' in aop_data:
        summary_df = aop_data['Summary Targets']
        targets['summary'] = {
            'booking_target': summary_df['Booking Value Target'].sum() if 'Booking Value Target' in summary_df.columns else 0,
            'collections_target': summary_df['Collections Target'].sum() if 'Collections Target' in summary_df.columns else 0,
            'coc_target': summary_df['CoC Target'].sum() if 'CoC Target' in summary_df.columns else 0,
            'ncf_target': summary_df['NCF Pre-BD Target'].sum() if 'NCF Pre-BD Target' in summary_df.columns else 0
        }
    
    return targets

# ============================================
# PART 3: BUSINESS RULES ENGINE
# ============================================

class BusinessRuleEngine:
    def __init__(self, sales_df, collections_df, construction_df, aop_data):
        self.sales_df = sales_df
        self.collections_df = collections_df
        self.construction_df = construction_df
        self.aop_data = aop_data
        self.targets = extract_aop_targets(aop_data)
        self.violations = []
        self.action_items = []
        self.escalations = []
        self.risks = []
        self.clarifications = []
        self.data_quality_issues = []
        self.cashflow_metrics = {}
        
    def apply_all_rules(self):
        """Apply all business rules"""
        print("\n" + "="*80)
        print("APPLYING BUSINESS RULES")
        print("="*80)
        
        self.apply_sales_rules()
        self.apply_collections_rules()
        self.apply_construction_rules()
        self.apply_cashflow_rules()
        self.apply_escalation_rules()
        self.apply_data_quality_rules()
        self.apply_data_linking_rules()
        
        return {
            'violations': self.violations,
            'action_items': self.action_items,
            'escalations': self.escalations,
            'risks': self.risks,
            'clarifications': self.clarifications,
            'data_quality': self.data_quality_issues,
            'cashflow': self.cashflow_metrics,
            'targets': self.targets
        }
    
    def apply_sales_rules(self):
        """Rule 1 & 2: Sales target and product mix"""
        print("\n📊 SALES RULES:")
        
        total_sales = self.sales_df['Booking Value'].sum()
        monthly_target = self.targets.get('sales_monthly', 80)
        if monthly_target == 0:
            monthly_target = self.targets.get('summary', {}).get('booking_target', 80)
        
        achievement_pct = (total_sales / monthly_target) * 100 if monthly_target > 0 else 0
        
        if achievement_pct < 80:
            self.violations.append({
                'rule': 'Sales Target Achievement',
                'severity': 'HIGH',
                'message': f'Sales achievement is {achievement_pct:.1f}% of target (AOP Target: {monthly_target:,.0f})',
                'recommendation': 'Immediate sales push required. Review sales strategy and pipeline.',
                'owner': 'Sales Head',
                'action': 'Boost sales performance - Achieve 80%+ target',
                'current': total_sales,
                'target': monthly_target
            })
            print(f"  ⚠️ Sales Risk: {achievement_pct:.1f}% of target (Target: {monthly_target:,.0f})")
        
        product_counts = self.sales_df['Product Type'].value_counts()
        product_targets = self.targets.get('sales_product_mix', {})
        
        if product_targets:
            for product, target in product_targets.items():
                count = product_counts.get(product, 0)
                if target > 0 and count < target * 0.5:
                    self.violations.append({
                        'rule': 'Product Mix Shortfall',
                        'severity': 'MEDIUM',
                        'message': f'Low sales for {product}: Only {count} units (AOP Target: {target})',
                        'recommendation': f'Increase focus on {product} segment. Consider promotional offers.',
                        'owner': 'Sales Head',
                        'action': f'Develop marketing strategy for {product}',
                        'product': product,
                        'current': count,
                        'target': target
                    })
                    print(f"  ⚠️ Product Mix Shortfall: {product} ({count}/{target})")
    
    def apply_collections_rules(self):
        """Rule 3, 4, 5: Collections rules"""
        print("\n💰 COLLECTIONS RULES:")
        
        total_collected = self.collections_df['Amount Collected'].sum()
        total_demand = self.collections_df['Demand Raised'].sum()
        
        achievement_pct = (total_collected / total_demand) * 100 if total_demand > 0 else 0
        
        if achievement_pct < 85:
            self.violations.append({
                'rule': 'Collections Target Achievement',
                'severity': 'HIGH',
                'message': f'Collections achievement is {achievement_pct:.1f}% of demand (Threshold: 85%)',
                'recommendation': 'Intensify collection efforts. Review overdue accounts.',
                'owner': 'Collections Team',
                'action': 'Implement aggressive collection strategy',
                'current': total_collected,
                'target': total_demand * 0.85
            })
            print(f"  ⚠️ Collections Risk: {achievement_pct:.1f}% of target")
        
        overdue_customers = self.collections_df[self.collections_df['Overdue Days'] > 30]
        
        for _, customer in overdue_customers.iterrows():
            self.violations.append({
                'rule': 'Customer Overdue',
                'severity': 'HIGH' if customer['Overdue Days'] > 60 else 'MEDIUM',
                'message': f"Customer {customer.get('Customer Name', 'Unknown')} overdue by {customer.get('Overdue Days', 0)} days (Amount: INR {customer.get('Outstanding', 0):,.0f})",
                'recommendation': 'Immediate follow-up required. Send reminder and escalate if needed.',
                'owner': 'Collections Team',
                'action': f'Contact customer and arrange payment plan',
                'customer': customer.get('Customer Name', 'Unknown'),
                'amount': customer.get('Outstanding', 0),
                'overdue_days': customer.get('Overdue Days', 0)
            })
        
        print(f"  ⚠️ Overdue Customers: {len(overdue_customers)}")
        
        if not self.construction_df.empty and not self.collections_df.empty:
            completed_milestones = self.construction_df[self.construction_df['Actual Progress'] >= 100]
            leakage_count = 0
            
            for _, milestone in completed_milestones.iterrows():
                milestone_name = milestone.get('Milestone', '')
                if milestone_name and milestone_name not in ['', 'Sr No', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12', '13', '14', '15', '16', '17', '18', '19', '20']:
                    milestone_collections = self.collections_df[self.collections_df['Milestone'] == milestone_name]
                    if milestone_collections.empty or milestone_collections['Amount Collected'].sum() == 0:
                        self.violations.append({
                            'rule': 'Cash Flow Leakage',
                            'severity': 'HIGH',
                            'message': f"Milestone '{milestone_name}' achieved but collection pending",
                            'recommendation': 'Immediately collect pending amount',
                            'owner': 'Collections Team',
                            'action': f'Collect amount for milestone: {milestone_name}',
                            'milestone': milestone_name
                        })
                        leakage_count += 1
            
            if leakage_count > 0:
                print(f"  ⚠️ Cash Flow Leakage: {leakage_count} milestones with pending collections")
    
    def apply_construction_rules(self):
        """Rule 6, 7, 8: Construction rules"""
        print("\n🏗️ CONSTRUCTION RULES:")
        
        delayed_milestones = self.construction_df[self.construction_df['Delay Days'] > 15]
        
        for _, milestone in delayed_milestones.iterrows():
            milestone_name = milestone.get('Milestone', 'Unknown')
            if milestone_name not in ['Sr No', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12', '13', '14', '15', '16', '17', '18', '19', '20']:
                self.violations.append({
                    'rule': 'Construction Delay',
                    'severity': 'HIGH' if milestone['Delay Days'] > 30 else 'MEDIUM',
                    'message': f"Milestone '{milestone_name}' delayed by {milestone.get('Delay Days', 0)} days",
                    'recommendation': 'Accelerate construction activities. Review resource allocation.',
                    'owner': 'Construction Head',
                    'action': f"Recover {milestone.get('Delay Days', 0)} days delay",
                    'milestone': milestone_name,
                    'delay_days': milestone.get('Delay Days', 0)
                })
        
        print(f"  ⚠️ Delayed Milestones: {len(delayed_milestones)}")
        
        missing_reason = self.construction_df[
            (self.construction_df['Delay Days'] > 0) & 
            (self.construction_df['Delay Reason'].isna() | (self.construction_df['Delay Reason'] == '') | (self.construction_df['Delay Reason'] == ' '))
        ]
        
        for _, milestone in missing_reason.iterrows():
            milestone_name = milestone.get('Milestone', 'Unknown')
            if milestone_name not in ['Sr No', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12', '13', '14', '15', '16', '17', '18', '19', '20']:
                self.violations.append({
                    'rule': 'Missing Delay Reason',
                    'severity': 'MEDIUM',
                    'message': f"Delay reason missing for milestone '{milestone_name}'",
                    'recommendation': 'Clarification required from construction team',
                    'owner': 'Construction Head',
                    'action': 'Provide reason for delay',
                    'milestone': milestone_name
                })
                self.clarifications.append({
                    'type': 'Missing Delay Reason',
                    'milestone': milestone_name,
                    'delay_days': milestone.get('Delay Days', 0),
                    'action': 'Construction team to provide delay reason'
                })
        
        print(f"  ⚠️ Missing Delay Reasons: {len(missing_reason)}")
        
        if 'Cost Impact' in self.construction_df.columns:
            cost_overrun = self.construction_df[self.construction_df['Cost Impact'] > 0]
            overrun_count = 0
            
            for _, milestone in cost_overrun.iterrows():
                milestone_name = milestone.get('Milestone', 'Unknown')
                if milestone_name not in ['Sr No', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12', '13', '14', '15', '16', '17', '18', '19', '20']:
                    planned_cost = milestone.get('Planned Cost', 1)
                    overrun_pct = (milestone['Cost Impact'] / planned_cost) * 100 if planned_cost > 0 else 0
                    
                    if overrun_pct > 10:
                        self.violations.append({
                            'rule': 'Cost Overrun',
                            'severity': 'HIGH' if overrun_pct > 20 else 'MEDIUM',
                            'message': f"Cost overrun of {overrun_pct:.1f}% for milestone '{milestone_name}' (INR {milestone['Cost Impact']:,.0f})",
                            'recommendation': 'Review budget allocation and identify cost optimization opportunities.',
                            'owner': 'Finance Head',
                            'action': 'Conduct cost review and implement controls',
                            'milestone': milestone_name,
                            'overrun_amount': milestone['Cost Impact'],
                            'overrun_percentage': overrun_pct
                        })
                        overrun_count += 1
            
            if overrun_count > 0:
                print(f"  ⚠️ Cost Overruns: {overrun_count}")
    
    def apply_cashflow_rules(self):
        """Cash flow rules with AOP comparison"""
        print("\n💵 CASH FLOW RULES:")
        
        total_inflow = self.collections_df['Amount Collected'].sum()
        total_outflow = self.construction_df['Cost Impact'].sum() if 'Cost Impact' in self.construction_df.columns else 0
        net_cashflow = total_inflow - total_outflow
        cashflow_ratio = total_inflow / total_outflow if total_outflow > 0 else 0
        
        ncf_target = self.targets.get('ncf_target', 0)
        if ncf_target == 0:
            ncf_target = self.targets.get('summary', {}).get('ncf_target', 0)
        
        self.cashflow_metrics = {
            'total_inflow': total_inflow,
            'total_outflow': total_outflow,
            'net_cashflow': net_cashflow,
            'cashflow_ratio': cashflow_ratio,
            'ncf_target': ncf_target,
            'ncf_variance': net_cashflow - ncf_target,
            'ncf_variance_pct': ((net_cashflow - ncf_target) / ncf_target * 100) if ncf_target > 0 else 0
        }
        
        print(f"  📊 Net Cash Flow: INR {net_cashflow:,.0f}")
        print(f"  📊 NCF Target: INR {ncf_target:,.0f}")
        print(f"  📊 Variance: INR {self.cashflow_metrics['ncf_variance']:,.0f} ({self.cashflow_metrics['ncf_variance_pct']:.1f}%)")
        
        if net_cashflow < 0:
            self.violations.append({
                'rule': 'Negative Cash Flow',
                'severity': 'HIGH',
                'message': f"Negative net cash flow: INR {net_cashflow:,.0f}",
                'recommendation': 'Review expenses and accelerate collections.',
                'owner': 'Finance Head',
                'action': 'Implement cash flow improvement measures'
            })
            print(f"  ⚠️ Negative Cash Flow: INR {net_cashflow:,.0f}")
        
        if cashflow_ratio < 0.8 and total_outflow > 0:
            self.violations.append({
                'rule': 'Low Cash Flow Coverage',
                'severity': 'MEDIUM',
                'message': f"Cash flow ratio is {cashflow_ratio:.2f} (target: > 1.0)",
                'recommendation': 'Improve collections and manage costs better.',
                'owner': 'Finance Head',
                'action': 'Optimize working capital management'
            })
            print(f"  ⚠️ Low Cash Flow Ratio: {cashflow_ratio:.2f}")
    
    def apply_escalation_rules(self):
        """Cross-functional escalation rules"""
        print("\n🚨 ESCALATION RULES:")
        
        sales_risk = any(v['rule'] == 'Sales Target Achievement' for v in self.violations)
        collections_risk = any(v['rule'] == 'Collections Target Achievement' for v in self.violations)
        construction_risk = any(v['rule'] == 'Construction Delay' for v in self.violations)
        
        if sales_risk and collections_risk:
            self.escalations.append({
                'type': 'Sales + Collections',
                'severity': 'CRITICAL',
                'message': 'Sales risk AND Collections risk present - Cross-functional escalation required',
                'recommendation': 'Immediate leadership intervention needed',
                'owner': 'Leadership',
                'action': 'Conduct cross-functional review meeting',
                'project': 'All Projects'
            })
            print("  🚨 Sales + Collections Escalation")
        
        if sales_risk and construction_risk:
            self.escalations.append({
                'type': 'Sales + Construction',
                'severity': 'CRITICAL',
                'message': 'Sales risk AND Construction risk present - Cross-functional escalation required',
                'recommendation': 'Immediate leadership intervention needed',
                'owner': 'Leadership',
                'action': 'Conduct cross-functional review meeting',
                'project': 'All Projects'
            })
            print("  🚨 Sales + Construction Escalation")
        
        if not self.escalations:
            print("  ✅ No cross-functional escalations required")
    
    def apply_data_quality_rules(self):
        """Data quality rules"""
        print("\n📋 DATA QUALITY RULES:")
        
        required_fields = {
            'sales': ['Project', 'Unit', 'Customer Name', 'Booking Value'],
            'collections': ['Project', 'Customer Name', 'Milestone', 'Due Date'],
            'construction': ['Tower', 'Milestone', 'Planned Date']
        }
        
        for dataset, fields in required_fields.items():
            df = getattr(self, f'{dataset}_df', pd.DataFrame())
            if not df.empty:
                for field in fields:
                    if field in df.columns:
                        missing = df[field].isna().sum()
                        if missing > 0:
                            issue = {
                                'dataset': dataset,
                                'field': field,
                                'missing_count': missing,
                                'severity': 'HIGH' if missing > 10 else 'MEDIUM',
                                'action': f'Review and fill missing {field} in {dataset} data'
                            }
                            self.data_quality_issues.append(issue)
                            
                            self.violations.append({
                                'rule': 'Missing Required Field',
                                'severity': 'HIGH' if missing > 10 else 'MEDIUM',
                                'message': f"Field '{field}' has {missing} missing values in {dataset} data",
                                'recommendation': 'Review data quality and fill missing values',
                                'owner': 'Data Team',
                                'action': f'Clean missing values in {field}',
                                'dataset': dataset,
                                'field': field
                            })
                            print(f"  ⚠️ Missing {field} in {dataset}: {missing} records")
    
    def apply_data_linking_rules(self):
        """Data linking rules - check mismatches"""
        print("\n🔗 DATA LINKING RULES:")
        
        if not self.sales_df.empty and not self.collections_df.empty:
            sales_projects = set(self.sales_df['Project'].dropna().unique())
            collections_projects = set(self.collections_df['Project'].dropna().unique())
            
            missing_in_collections = sales_projects - collections_projects
            missing_in_sales = collections_projects - sales_projects
            
            if missing_in_collections:
                self.data_quality_issues.append({
                    'type': 'Project Mismatch',
                    'issue': f'Projects in sales but not in collections: {list(missing_in_collections)}',
                    'severity': 'HIGH',
                    'action': 'Review project mapping between sales and collections'
                })
                print(f"  ⚠️ Projects missing in collections: {list(missing_in_collections)}")
            
            if missing_in_sales:
                self.data_quality_issues.append({
                    'type': 'Project Mismatch',
                    'issue': f'Projects in collections but not in sales: {list(missing_in_sales)}',
                    'severity': 'HIGH',
                    'action': 'Review project mapping between collections and sales'
                })
                print(f"  ⚠️ Projects missing in sales: {list(missing_in_sales)}")
        
        if not self.sales_df.empty and not self.collections_df.empty:
            sales_customers = set(self.sales_df['Customer Name'].dropna().unique())
            collections_customers = set(self.collections_df['Customer Name'].dropna().unique())
            
            missing_in_collections = sales_customers - collections_customers
            if missing_in_collections:
                self.data_quality_issues.append({
                    'type': 'Customer Mismatch',
                    'issue': f'Customers in sales but not in collections: {len(missing_in_collections)} customers',
                    'severity': 'MEDIUM',
                    'action': 'Review customer mapping between sales and collections'
                })
                print(f"  ⚠️ {len(missing_in_collections)} customers missing in collections")
    
    def generate_action_items(self):
        """Generate owner-wise action items"""
        print("\n" + "="*80)
        print("ACTION ITEMS")
        print("="*80)
        
        action_items_by_owner = {}
        
        for violation in self.violations:
            owner = violation.get('owner', 'Unassigned')
            if owner not in action_items_by_owner:
                action_items_by_owner[owner] = []
            
            action_items_by_owner[owner].append({
                'issue': violation.get('message', ''),
                'action': violation.get('action', ''),
                'severity': violation.get('severity', 'MEDIUM'),
                'recommendation': violation.get('recommendation', ''),
                'metric': violation.get('rule', '')
            })
        
        for owner, items in action_items_by_owner.items():
            print(f"\n📌 {owner}: {len(items)} items")
            for i, item in enumerate(items[:5], 1):
                print(f"  {i}. [{item['severity']}] {item['action']}")
                print(f"     Issue: {item['issue'][:80]}...")
        
        return action_items_by_owner

# ============================================
# PART 4: REPORT GENERATION
# ============================================

def generate_comprehensive_report(sales_df, collections_df, construction_df, aop_data, rule_results):
    """Generate all required reports"""
    print("\n" + "="*80)
    print("GENERATING REPORTS")
    print("="*80)
    
    output_dir = Path('./output/reports')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    with pd.ExcelWriter(output_dir / f'Final_Report_{timestamp}.xlsx', engine='openpyxl') as writer:
        
        total_sales = sales_df['Booking Value'].sum()
        total_collected = collections_df['Amount Collected'].sum()
        total_outstanding = collections_df['Outstanding'].sum()
        total_demand = collections_df['Demand Raised'].sum()
        collection_ratio = (total_collected / total_demand * 100) if total_demand > 0 else 0
        avg_progress = construction_df['Actual Progress'].mean() if 'Actual Progress' in construction_df.columns else 0
        total_delays = construction_df['Delay Days'].sum() if 'Delay Days' in construction_df.columns else 0
        total_cost_impact = construction_df['Cost Impact'].sum() if 'Cost Impact' in construction_df.columns else 0
        net_cashflow = total_collected - total_cost_impact
        
        targets = rule_results.get('targets', {})
        sales_target = targets.get('sales_monthly', 0) or targets.get('summary', {}).get('booking_target', 0)
        collections_target = targets.get('collections_monthly', 0) or targets.get('summary', {}).get('collections_target', 0)
        ncf_target = targets.get('ncf_target', 0) or targets.get('summary', {}).get('ncf_target', 0)
        
        # Executive Summary
        summary_data = {
            'Metric': [
                'Total Sales (Actual)', 'Sales Target (AOP)', 'Sales Achievement %',
                'Total Collections (Actual)', 'Collections Target (AOP)', 'Collections Achievement %',
                'Total Outstanding', 'Collection Ratio',
                'Construction Progress (Avg)', 'Total Delays (Days)', 'Total Cost Impact',
                'Net Cash Flow', 'NCF Target (AOP)', 'NCF Variance',
                'Total Violations', 'Critical Violations', 'High Violations', 'Escalations'
            ],
            'Value': [
                f"INR {total_sales:,.0f}", f"INR {sales_target:,.0f}",
                f"{(total_sales/sales_target*100):.1f}%" if sales_target > 0 else "N/A",
                f"INR {total_collected:,.0f}", f"INR {collections_target:,.0f}",
                f"{(total_collected/collections_target*100):.1f}%" if collections_target > 0 else "N/A",
                f"INR {total_outstanding:,.0f}", f"{collection_ratio:.1f}%",
                f"{avg_progress:.1f}%", f"{total_delays:.0f}", f"INR {total_cost_impact:,.0f}",
                f"INR {net_cashflow:,.0f}", f"INR {ncf_target:,.0f}",
                f"INR {net_cashflow - ncf_target:,.0f}",
                len(rule_results['violations']),
                sum(1 for v in rule_results['violations'] if v.get('severity') == 'CRITICAL'),
                sum(1 for v in rule_results['violations'] if v.get('severity') == 'HIGH'),
                len(rule_results['escalations'])
            ]
        }
        pd.DataFrame(summary_data).to_excel(writer, sheet_name='Executive Summary', index=False)
        
        # Cash Flow Report
        cashflow_data = {
            'Category': ['Collections Inflow (Actual)', 'Construction Outflow (Actual)', 'Other Costs (Estimated)',
                        'Net Cash Flow (Actual)', 'NCF Target (AOP)', 'NCF Variance', 'Cash Flow Ratio', 'Cash Flow Status'],
            'Amount': [
                total_collected, total_cost_impact, total_cost_impact * 0.15,
                net_cashflow, ncf_target, net_cashflow - ncf_target,
                f"{collection_ratio:.1f}%", 'POSITIVE' if net_cashflow >= 0 else 'NEGATIVE'
            ]
        }
        pd.DataFrame(cashflow_data).to_excel(writer, sheet_name='Cash Flow Report', index=False)
        
        # Progress Update
        progress_data = {
            'Area': ['Sales', 'Sales - Product Mix', 'Collections', 'Construction', 'Construction - Delays', 'Construction - Cost'],
            'Metric': [
                f'INR {total_sales:,.0f} (vs Target: INR {sales_target:,.0f})',
                f'1BHK: {len(sales_df[sales_df["Product Type"]=="1 BHK"])}, 2BHK: {len(sales_df[sales_df["Product Type"]=="2 BHK"])}, 3BHK: {len(sales_df[sales_df["Product Type"]=="3 BHK"])}',
                f'INR {total_collected:,.0f} (vs Target: INR {collections_target:,.0f})',
                f'{avg_progress:.1f}% Complete',
                f'{total_delays:.0f} total delay days',
                f'INR {total_cost_impact:,.0f} cost impact'
            ]
        }
        pd.DataFrame(progress_data).to_excel(writer, sheet_name='Progress Update', index=False)
        
        # Data sheets
        sales_df.to_excel(writer, sheet_name='Sales Data', index=False)
        collections_df.to_excel(writer, sheet_name='Collections Data', index=False)
        construction_df.to_excel(writer, sheet_name='Construction Data', index=False)
        
        # Violations
        if rule_results['violations']:
            pd.DataFrame(rule_results['violations']).to_excel(writer, sheet_name='Violations', index=False)
        
        # Escalations
        if rule_results['escalations']:
            pd.DataFrame(rule_results['escalations']).to_excel(writer, sheet_name='Escalations', index=False)
        else:
            pd.DataFrame([{'Message': 'No escalations required'}]).to_excel(writer, sheet_name='Escalations', index=False)
        
        # Action Plan
        action_items = []
        for v in rule_results['violations']:
            action_items.append({
                'Owner': v.get('owner', 'Unassigned'),
                'Action': v.get('action', ''),
                'Issue': v.get('message', ''),
                'Severity': v.get('severity', 'MEDIUM'),
                'Recommendation': v.get('recommendation', ''),
                'Due Date': 'IMMEDIATE' if v.get('severity') in ['CRITICAL', 'HIGH'] else '7 DAYS'
            })
        if action_items:
            pd.DataFrame(action_items).to_excel(writer, sheet_name='Action Plan', index=False)
        
        # Data Quality
        if rule_results.get('data_quality'):
            pd.DataFrame(rule_results['data_quality']).to_excel(writer, sheet_name='Data Quality', index=False)
        else:
            pd.DataFrame([{'Message': 'No data quality issues found'}]).to_excel(writer, sheet_name='Data Quality', index=False)
        
        # Clarification Required
        if rule_results.get('clarifications'):
            pd.DataFrame(rule_results['clarifications']).to_excel(writer, sheet_name='Clarification Required', index=False)
        else:
            pd.DataFrame([{'Message': 'No clarifications required'}]).to_excel(writer, sheet_name='Clarification Required', index=False)
        
        # Risk Summary
        risk_summary = {
            'Risk Type': ['Sales Risk', 'Collections Risk', 'Construction Risk', 'Cash Flow Risk', 'Data Quality Risk'],
            'Status': [
                'HIGH' if any(v['rule'] == 'Sales Target Achievement' for v in rule_results['violations']) else 'LOW',
                'HIGH' if any(v['rule'] == 'Collections Target Achievement' for v in rule_results['violations']) else 'LOW',
                'HIGH' if any(v['rule'] == 'Construction Delay' for v in rule_results['violations']) else 'LOW',
                'HIGH' if net_cashflow < 0 else 'LOW',
                'HIGH' if len(rule_results.get('data_quality', [])) > 5 else 'LOW'
            ]
        }
        pd.DataFrame(risk_summary).to_excel(writer, sheet_name='Risk Summary', index=False)
    
    print(f"✅ Main Report: {output_dir / f'Final_Report_{timestamp}.xlsx'}")
    
    # Generate draft communications
    generate_draft_communications(rule_results, output_dir, timestamp)
    
    return str(output_dir / f'Final_Report_{timestamp}.xlsx')

def generate_draft_communications(rule_results, output_dir, timestamp):
    """Generate draft emails for stakeholders - Fixed encoding"""
    
    emails_dir = output_dir / 'draft_emails'
    emails_dir.mkdir(parents=True, exist_ok=True)
    
    owner_violations = {}
    for v in rule_results['violations']:
        owner = v.get('owner', 'Unassigned')
        if owner not in owner_violations:
            owner_violations[owner] = []
        owner_violations[owner].append(v)
    
    for owner, violations in owner_violations.items():
        high_count = sum(1 for v in violations if v.get('severity') in ['CRITICAL', 'HIGH'])
        medium_count = sum(1 for v in violations if v.get('severity') == 'MEDIUM')
        
        email_content = f"""
To: {owner}
From: AI Performance Monitoring System
Date: {datetime.now().strftime('%B %d, %Y')}
Subject: [ACTION REQUIRED] Performance Issues - {high_count} Critical/High Items

Dear {owner},

This is an automated notification regarding performance issues that require your immediate attention.

SUMMARY:
- Total Issues: {len(violations)}
- Critical/High Priority: {high_count}
- Medium Priority: {medium_count}

ISSUES IDENTIFIED:
{'-' * 50}
"""
        for i, v in enumerate(violations[:10], 1):
            # Clean messages - remove ₹ symbol
            msg = v.get('message', '').replace('₹', 'INR ').replace('\u20b9', 'INR ')
            action = v.get('action', '').replace('₹', 'INR ').replace('\u20b9', 'INR ')
            
            email_content += f"""
{i}. {msg}
   Severity: {v.get('severity', 'MEDIUM')}
   Action Required: {action}
   Recommendation: {v.get('recommendation', '')}
"""
        
        if len(violations) > 10:
            email_content += f"""
... and {len(violations) - 10} more issues. Please see the full report for details.
"""
        
        email_content += f"""
{'-' * 50}

ACTION REQUIRED:
Please review and take appropriate action on all issues by the end of the week.

A detailed report is available at:
output/reports/Final_Report_{timestamp}.xlsx

Regards,
AI Performance Monitoring System
Godrej Properties
"""
        
        filename = emails_dir / f'email_to_{owner.replace(" ", "_")}_{timestamp}.txt'
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(email_content)
        
        print(f"✅ Email draft: {filename}")

# ============================================
# PART 5: MAIN EXECUTION
# ============================================

def main():
    print("\n" + "="*80)
    print("GODREJ PROPERTIES - AI SITE PERFORMANCE & CASH FLOW AGENT")
    print("FULL ENTERPRISE SOLUTION v2.0")
    print("="*80)
    
    print(f"\nStarted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    print("="*80)
    print("LOADING DATA")
    print("="*80)
    sales_df, collections_df, construction_df, aop_data = load_all_data()
    
    print(f"✅ Sales: {len(sales_df)} rows")
    print(f"✅ Collections: {len(collections_df)} rows")
    print(f"✅ Construction: {len(construction_df)} rows")
    print(f"✅ AOP: {len(aop_data)} sheets")
    
    engine = BusinessRuleEngine(sales_df, collections_df, construction_df, aop_data)
    rule_results = engine.apply_all_rules()
    
    action_items = engine.generate_action_items()
    
    report_path = generate_comprehensive_report(
        sales_df, collections_df, construction_df, aop_data, rule_results
    )
    
    print("\n" + "="*80)
    print("✅ PROCESS COMPLETED SUCCESSFULLY!")
    print("="*80)
    print(f"\n📊 Summary:")
    print(f"  - Total Violations: {len(rule_results['violations'])}")
    print(f"  - Critical: {sum(1 for v in rule_results['violations'] if v.get('severity') == 'CRITICAL')}")
    print(f"  - High: {sum(1 for v in rule_results['violations'] if v.get('severity') == 'HIGH')}")
    print(f"  - Medium: {sum(1 for v in rule_results['violations'] if v.get('severity') == 'MEDIUM')}")
    print(f"  - Escalations: {len(rule_results['escalations'])}")
    print(f"  - Data Quality Issues: {len(rule_results.get('data_quality', []))}")
    print(f"  - Clarifications Required: {len(rule_results.get('clarifications', []))}")
    
    print(f"\n📁 Reports saved to: output/reports/")
    print(f"   - Final_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx")
    print(f"   - Draft emails in: output/reports/draft_emails/")

if __name__ == "__main__":
    main()