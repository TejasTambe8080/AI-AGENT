"""
All-in-one quick runner for Godrej Properties AI Agent
Handles column mapping and runs the complete workflow
"""

import sys
import os
import pandas as pd
from pathlib import Path
from datetime import datetime

# Add fix_files to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'fix_files'))

# Import from fix_files
from column_mapping import COLUMN_MAPPING

class QuickRunner:
    def __init__(self, data_path='./data/'):
        self.data_path = Path(data_path)
        self.loaded_data = {}
    
    def load_and_map_data(self):
        """Load all files and apply column mapping"""
        files = {
            'sales': 'AI_Assignment_Input_1_Sales_SANITIZED.xlsx',
            'construction': 'AI_Assignment_Input_2_Construction_Tracking.xlsx',
            'collections': 'AI_Assignment_Input_3_Collections_Tracker.xlsx',
            'aop': 'AI_Assignment_Input_4_AOP_Targets.xlsx'
        }
        
        print("\n📂 Loading data files...")
        
        for key, filename in files.items():
            filepath = self.data_path / filename
            if not filepath.exists():
                print(f"  ❌ {filename} not found")
                self.loaded_data[key] = pd.DataFrame()
                continue
            
            try:
                # Load the first sheet
                df = pd.read_excel(filepath, sheet_name=0)
                
                # Apply mapping if available
                if key in COLUMN_MAPPING:
                    mapping = COLUMN_MAPPING[key]
                    rename_dict = {}
                    for old_col, new_col in mapping.items():
                        if old_col in df.columns:
                            rename_dict[old_col] = new_col
                    
                    if rename_dict:
                        df = df.rename(columns=rename_dict)
                
                self.loaded_data[key] = df
                print(f"  ✅ {key}: {len(df)} rows, {len(df.columns)} columns")
                
            except Exception as e:
                print(f"  ❌ Error loading {key}: {str(e)}")
                self.loaded_data[key] = pd.DataFrame()
        
        return self.loaded_data
    
    def run_analysis(self):
        """Run basic analysis on loaded data"""
        print("\n" + "="*60)
        print("DATA ANALYSIS SUMMARY")
        print("="*60)
        
        # Sales Analysis
        if 'sales' in self.loaded_data and not self.loaded_data['sales'].empty:
            sales_df = self.loaded_data['sales']
            print(f"\n📊 SALES:")
            print(f"  Total Booking Value: ₹{sales_df['Booking Value'].sum():,.2f}")
            print(f"  Total Units: {len(sales_df)}")
            if 'Product Type' in sales_df.columns:
                product_mix = sales_df['Product Type'].value_counts()
                print(f"  Product Mix:")
                for product, count in product_mix.items():
                    print(f"    {product}: {count}")
        
        # Collections Analysis
        if 'collections' in self.loaded_data and not self.loaded_data['collections'].empty:
            coll_df = self.loaded_data['collections']
            print(f"\n💰 COLLECTIONS:")
            print(f"  Total Collected: ₹{coll_df['Amount Collected'].sum():,.2f}")
            print(f"  Total Outstanding: ₹{coll_df['Outstanding'].sum():,.2f}")
            if 'Overdue Days' in coll_df.columns:
                overdue = coll_df[coll_df['Overdue Days'] > 30]
                print(f"  Overdue Customers (>30 days): {len(overdue)}")
        
        # Construction Analysis
        if 'construction' in self.loaded_data and not self.loaded_data['construction'].empty:
            const_df = self.loaded_data['construction']
            print(f"\n🏗️ CONSTRUCTION:")
            if 'Actual Progress' in const_df.columns:
                print(f"  Average Progress: {const_df['Actual Progress'].mean():.1f}%")
            if 'Delay Days' in const_df.columns:
                delayed = const_df[const_df['Delay Days'] > 15]
                print(f"  Delayed Milestones (>15 days): {len(delayed)}")
                print(f"  Total Delay Days: {const_df['Delay Days'].sum()}")
    
    def generate_reports(self):
        """Generate basic Excel reports"""
        print("\n📊 Generating reports...")
        
        output_dir = Path('./output/reports')
        output_dir.mkdir(parents=True, exist_ok=True)
        
        with pd.ExcelWriter(output_dir / 'analysis_report.xlsx') as writer:
            for key, df in self.loaded_data.items():
                if not df.empty:
                    df.to_excel(writer, sheet_name=key.capitalize(), index=False)
        
        print(f"  ✅ Report saved to: {output_dir / 'analysis_report.xlsx'}")
        
        # Generate summary report
        summary_data = []
        for key, df in self.loaded_data.items():
            if not df.empty:
                summary_data.append({
                    'Dataset': key.capitalize(),
                    'Rows': len(df),
                    'Columns': len(df.columns),
                    'Null Values': df.isna().sum().sum()
                })
        
        if summary_data:
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(output_dir / 'summary.xlsx', index=False)
            print(f"  ✅ Summary saved to: {output_dir / 'summary.xlsx'}")
    
    def run(self):
        """Run the complete workflow"""
        print("="*80)
        print("GODREJ PROPERTIES - AI PERFORMANCE AGENT")
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)
        
        # Load and map data
        self.load_and_map_data()
        
        # Run analysis
        self.run_analysis()
        
        # Generate reports
        self.generate_reports()
        
        print("\n" + "="*80)
        print("✅ PROCESS COMPLETED SUCCESSFULLY!")
        print("="*80)
        print(f"\n📁 Output files are in: output/reports/")


if __name__ == "__main__":
    runner = QuickRunner()
    runner.run()