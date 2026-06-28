"""
CORRECTED RUNNER - Godrej Properties AI Agent
This handles ALL Excel files with proper column mapping
"""

import sys
import os
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime

print("="*80)
print("GODREJ PROPERTIES - AI PERFORMANCE AGENT (CORRECTED)")
print("="*80)

# Step 1: Define column mappings based on actual Excel files
COLUMN_MAPPINGS = {
    'sales': {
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
    },
    'collections': {
        'Project Name': 'Project',
        'Unit Number': 'Unit',
        'SAP Customer Code': 'Customer Code',
        'Customer Name': 'Customer Name',
        'Agreement Value': 'Agreement Value',
        'Milestone Linked': 'Milestone',
        'Demand Raised Date': 'Demand Raised Date',
        'Demand Amount': 'Demand Raised',
        'Due Date': 'Due Date',
        'Amount Collected': 'Amount Collected',
        'Outstanding Amount': 'Outstanding',
        'Days Overdue': 'Overdue Days',
        'Collection Status': 'Collection Status',
        'Collections Owner': 'Collections Owner',
        'Customer Risk Flag': 'Customer Risk Flag',
        'Remarks': 'Remarks',
        'Sales Owner': 'Sales Owner'
    },
    'construction': {
        'Tower': 'Tower',
        'Activity': 'Milestone',
        'Actual Progress %': 'Actual Progress',
        'Delay Days': 'Delay Days',
        'Delay Reason': 'Delay Reason',
        'Planned Cost INR': 'Planned Cost',
        'Actual Cost INR': 'Actual Cost',
        'Additional Cost Expected INR': 'Cost Impact',
        'Responsible Owner': 'Responsible Owner',
        'Planned Start': 'Planned Date',
        'Planned Finish': 'Planned Finish Date'
    }
}

def load_sales_data(filepath):
    """Load and map sales data"""
    print("\n📊 Loading SALES data...")
    df = pd.read_excel(filepath, header=0)
    
    # Rename columns
    rename_dict = {}
    for old, new in COLUMN_MAPPINGS['sales'].items():
        if old in df.columns:
            rename_dict[old] = new
    
    if rename_dict:
        df = df.rename(columns=rename_dict)
    
    # Clean numeric columns
    if 'Booking Value' in df.columns:
        df['Booking Value'] = pd.to_numeric(df['Booking Value'], errors='coerce').fillna(0)
    if 'Payment Received' in df.columns:
        df['Payment Received'] = pd.to_numeric(df['Payment Received'], errors='coerce').fillna(0)
    
    print(f"  ✅ Loaded {len(df)} rows")
    print(f"  Columns: {list(df.columns)}")
    return df

def load_collections_data(filepath):
    """Load and map collections data - header is at row 3"""
    print("\n💰 Loading COLLECTIONS data...")
    
    # Find the header row
    df_raw = pd.read_excel(filepath, header=None)
    header_row = None
    for idx, row in df_raw.iterrows():
        row_values = [str(v).strip() for v in row.values]
        if 'Project Name' in row_values and 'Unit Number' in row_values:
            header_row = idx
            break
    
    if header_row is not None:
        df = pd.read_excel(filepath, header=header_row)
        # Remove empty rows
        df = df.dropna(how='all', subset=['Project Name'])
    else:
        # Fallback
        df = pd.read_excel(filepath, header=3)
    
    # Rename columns
    rename_dict = {}
    for old, new in COLUMN_MAPPINGS['collections'].items():
        if old in df.columns:
            rename_dict[old] = new
    
    if rename_dict:
        df = df.rename(columns=rename_dict)
    
    # Clean numeric columns
    numeric_cols = ['Amount Collected', 'Outstanding', 'Demand Raised', 'Overdue Days']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
    
    # Calculate Demand Raised if missing
    if 'Demand Raised' not in df.columns and 'Demand Amount' in df.columns:
        df['Demand Raised'] = df['Demand Amount']
    
    print(f"  ✅ Loaded {len(df)} rows")
    print(f"  Columns: {list(df.columns)}")
    return df

def load_construction_data(filepath):
    """Load and map construction data - header is at row 2"""
    print("\n🏗️ Loading CONSTRUCTION data...")
    
    # Find the header row
    df_raw = pd.read_excel(filepath, header=None)
    header_row = None
    for idx, row in df_raw.iterrows():
        row_values = [str(v).strip() for v in row.values]
        if 'Tower' in row_values and 'Activity' in row_values:
            header_row = idx
            break
    
    if header_row is not None:
        df = pd.read_excel(filepath, header=header_row)
        # Remove empty rows
        df = df.dropna(how='all', subset=['Tower'])
    else:
        # Fallback
        df = pd.read_excel(filepath, header=2)
    
    # Rename columns
    rename_dict = {}
    for old, new in COLUMN_MAPPINGS['construction'].items():
        if old in df.columns:
            rename_dict[old] = new
    
    if rename_dict:
        df = df.rename(columns=rename_dict)
    
    # Clean numeric columns
    if 'Actual Progress' in df.columns:
        df['Actual Progress'] = pd.to_numeric(df['Actual Progress'], errors='coerce').fillna(0)
    if 'Delay Days' in df.columns:
        df['Delay Days'] = pd.to_numeric(df['Delay Days'], errors='coerce').fillna(0)
    if 'Cost Impact' in df.columns:
        df['Cost Impact'] = pd.to_numeric(df['Cost Impact'], errors='coerce').fillna(0)
    
    print(f"  ✅ Loaded {len(df)} rows")
    print(f"  Columns: {list(df.columns)}")
    return df

def load_aop_data(filepath):
    """Load AOP data from multiple sheets"""
    print("\n📋 Loading AOP data...")
    
    excel_file = pd.ExcelFile(filepath)
    all_data = []
    
    # Process relevant sheets
    for sheet in excel_file.sheet_names:
        if sheet in ['Summary Targets', 'Sales Targets', 'Collections Targets', 'Construction CoC Targets']:
            print(f"  Loading sheet: {sheet}")
            
            if sheet == 'Summary Targets':
                df = pd.read_excel(filepath, sheet_name=sheet, header=2)
                df = df.iloc[:3]  # Only Q1 data
                df['Metric'] = 'Summary'
                all_data.append(df)
            
            elif sheet == 'Sales Targets':
                df = pd.read_excel(filepath, sheet_name=sheet, header=1)
                if 'Booking Value Target' in df.columns:
                    df['Target Value'] = df['Booking Value Target']
                all_data.append(df)
            
            elif sheet == 'Collections Targets':
                df = pd.read_excel(filepath, sheet_name=sheet, header=2)
                if 'Expected Demand Value' in df.columns:
                    df['Target Value'] = df['Expected Demand Value']
                if 'Construction Milestone' in df.columns:
                    df['Milestone'] = df['Construction Milestone']
                all_data.append(df)
            
            elif sheet == 'Construction CoC Targets':
                df = pd.read_excel(filepath, sheet_name=sheet, header=2)
                if 'Planned CoC' in df.columns:
                    df['Target Value'] = df['Planned CoC']
                if 'Activity / Milestone' in df.columns:
                    df['Milestone'] = df['Activity / Milestone']
                all_data.append(df)
    
    if all_data:
        df = pd.concat(all_data, ignore_index=True)
        print(f"  ✅ Loaded {len(df)} rows")
        return df
    else:
        return pd.DataFrame()

def analyze_sales(df):
    """Analyze sales data"""
    print("\n" + "="*60)
    print("📊 SALES ANALYSIS")
    print("="*60)
    
    if df.empty:
        print("No sales data available")
        return
    
    total_booking = df['Booking Value'].sum() if 'Booking Value' in df.columns else 0
    print(f"Total Booking Value: ₹{total_booking:,.2f}")
    print(f"Total Units: {len(df)}")
    
    if 'Product Type' in df.columns:
        print("\nProduct Mix:")
        product_mix = df['Product Type'].value_counts()
        for product, count in product_mix.items():
            print(f"  {product}: {count}")
    
    if 'Status' in df.columns:
        print("\nStatus Distribution:")
        status_dist = df['Status'].value_counts()
        for status, count in status_dist.items():
            print(f"  {status}: {count}")

def analyze_collections(df):
    """Analyze collections data"""
    print("\n" + "="*60)
    print("💰 COLLECTIONS ANALYSIS")
    print("="*60)
    
    if df.empty:
        print("No collections data available")
        return
    
    total_collected = df['Amount Collected'].sum() if 'Amount Collected' in df.columns else 0
    total_outstanding = df['Outstanding'].sum() if 'Outstanding' in df.columns else 0
    total_demand = df['Demand Raised'].sum() if 'Demand Raised' in df.columns else 0
    
    print(f"Total Demand Raised: ₹{total_demand:,.2f}")
    print(f"Total Collected: ₹{total_collected:,.2f}")
    print(f"Total Outstanding: ₹{total_outstanding:,.2f}")
    
    if total_demand > 0:
        collection_ratio = (total_collected / total_demand) * 100
        print(f"Collection Ratio: {collection_ratio:.1f}%")
    
    if 'Overdue Days' in df.columns:
        overdue = df[df['Overdue Days'] > 30]
        print(f"\nOverdue Customers (>30 days): {len(overdue)}")
        if not overdue.empty:
            print("\nTop 5 Overdue Customers:")
            top_overdue = overdue.nlargest(5, 'Outstanding')
            for _, row in top_overdue.iterrows():
                print(f"  {row.get('Customer Name', 'Unknown')}: ₹{row.get('Outstanding', 0):,.2f} (Overdue {row.get('Overdue Days', 0)} days)")

def analyze_construction(df):
    """Analyze construction data"""
    print("\n" + "="*60)
    print("🏗️ CONSTRUCTION ANALYSIS")
    print("="*60)
    
    if df.empty:
        print("No construction data available")
        return
    
    avg_progress = df['Actual Progress'].mean() if 'Actual Progress' in df.columns else 0
    total_delays = df['Delay Days'].sum() if 'Delay Days' in df.columns else 0
    
    print(f"Average Progress: {avg_progress:.1f}%")
    print(f"Total Delay Days: {total_delays}")
    
    if 'Delay Days' in df.columns:
        delayed = df[df['Delay Days'] > 15]
        print(f"\nDelayed Milestones (>15 days): {len(delayed)}")
        
        if not delayed.empty:
            print("\nTop 5 Delayed Milestones:")
            top_delayed = delayed.nlargest(5, 'Delay Days')
            for _, row in top_delayed.iterrows():
                print(f"  {row.get('Milestone', 'Unknown')}: {row.get('Delay Days', 0)} days delay")
    
    if 'Cost Impact' in df.columns:
        total_cost_impact = df['Cost Impact'].sum()
        if total_cost_impact > 0:
            print(f"\nTotal Cost Impact: ₹{total_cost_impact:,.2f}")

def generate_reports(sales_df, collections_df, construction_df, aop_df):
    """Generate Excel reports"""
    print("\n" + "="*60)
    print("📊 GENERATING REPORTS")
    print("="*60)
    
    output_dir = Path('./output/reports')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Create a comprehensive report
    with pd.ExcelWriter(output_dir / 'comprehensive_report.xlsx') as writer:
        if not sales_df.empty:
            sales_df.to_excel(writer, sheet_name='Sales', index=False)
        if not collections_df.empty:
            collections_df.to_excel(writer, sheet_name='Collections', index=False)
        if not construction_df.empty:
            construction_df.to_excel(writer, sheet_name='Construction', index=False)
        if not aop_df.empty:
            aop_df.to_excel(writer, sheet_name='AOP', index=False)
        
        # Create summary sheet
        summary_data = []
        
        # Sales summary
        if not sales_df.empty:
            summary_data.append(['Sales', 'Total Booking Value', sales_df['Booking Value'].sum()])
            summary_data.append(['Sales', 'Total Units', len(sales_df)])
        
        # Collections summary
        if not collections_df.empty:
            summary_data.append(['Collections', 'Total Collected', collections_df['Amount Collected'].sum()])
            summary_data.append(['Collections', 'Total Outstanding', collections_df['Outstanding'].sum()])
            if 'Overdue Days' in collections_df.columns:
                overdue_count = len(collections_df[collections_df['Overdue Days'] > 30])
                summary_data.append(['Collections', 'Overdue >30 Days', overdue_count])
        
        # Construction summary
        if not construction_df.empty:
            summary_data.append(['Construction', 'Average Progress', construction_df['Actual Progress'].mean()])
            summary_data.append(['Construction', 'Total Delays', construction_df['Delay Days'].sum()])
        
        if summary_data:
            summary_df = pd.DataFrame(summary_data, columns=['Category', 'Metric', 'Value'])
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
    
    print(f"  ✅ Report saved to: {output_dir / 'comprehensive_report.xlsx'}")
    return str(output_dir / 'comprehensive_report.xlsx')

def main():
    """Main function"""
    print(f"\nStarted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Check if data folder exists
    if not Path('./data').exists():
        print("\n❌ Error: 'data' folder not found!")
        print("Please create a 'data' folder and place the Excel files there.")
        return
    
    # Load data
    try:
        sales_df = load_sales_data('data/AI_Assignment_Input_1_Sales_SANITIZED.xlsx')
    except Exception as e:
        print(f"❌ Error loading sales data: {e}")
        sales_df = pd.DataFrame()
    
    try:
        collections_df = load_collections_data('data/AI_Assignment_Input_3_Collections_Tracker.xlsx')
    except Exception as e:
        print(f"❌ Error loading collections data: {e}")
        collections_df = pd.DataFrame()
    
    try:
        construction_df = load_construction_data('data/AI_Assignment_Input_2_Construction_Tracking.xlsx')
    except Exception as e:
        print(f"❌ Error loading construction data: {e}")
        construction_df = pd.DataFrame()
    
    try:
        aop_df = load_aop_data('data/AI_Assignment_Input_4_AOP_Targets.xlsx')
    except Exception as e:
        print(f"❌ Error loading AOP data: {e}")
        aop_df = pd.DataFrame()
    
    # Analyze data
    analyze_sales(sales_df)
    analyze_collections(collections_df)
    analyze_construction(construction_df)
    
    # Generate reports
    report_path = generate_reports(sales_df, collections_df, construction_df, aop_df)
    
    print("\n" + "="*80)
    print("✅ PROCESS COMPLETED SUCCESSFULLY!")
    print("="*80)
    print(f"\n📁 Report saved to: {report_path}")
    print(f"📁 Output folder: output/reports/")

if __name__ == "__main__":
    main()