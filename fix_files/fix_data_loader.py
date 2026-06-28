"""
Fixed Data Loader with proper column mapping
"""

import pandas as pd
import os
from pathlib import Path
from column_mapping import COLUMN_MAPPING, AOP_SHEET_MAPPING

class FixedDataLoader:
    def __init__(self, data_path='./data/'):
        self.data_path = Path(data_path)
        self.loaded_data = {}
    
    def load_all_files(self):
        """Load all files with proper column mapping"""
        
        # Define files to load
        files = {
            'sales': 'AI_Assignment_Input_1_Sales_SANITIZED.xlsx',
            'construction': 'AI_Assignment_Input_2_Construction_Tracking.xlsx',
            'collections': 'AI_Assignment_Input_3_Collections_Tracker.xlsx',
            'aop': 'AI_Assignment_Input_4_AOP_Targets.xlsx'
        }
        
        print("\n" + "="*60)
        print("LOADING DATA WITH COLUMN MAPPING")
        print("="*60)
        
        for key, filename in files.items():
            try:
                filepath = self.data_path / filename
                
                if not filepath.exists():
                    print(f"❌ File not found: {filename}")
                    self.loaded_data[key] = pd.DataFrame()
                    continue
                
                print(f"\n📂 Loading {key} from {filename}")
                
                # Load based on file type
                if key == 'aop':
                    df = self.load_aop_file(filepath)
                else:
                    # Load the first sheet
                    df = pd.read_excel(filepath, sheet_name=0)
                
                # Apply column mapping
                if key in COLUMN_MAPPING:
                    df = self.apply_mapping(df, key)
                
                print(f"✅ Loaded {len(df)} rows, {len(df.columns)} columns")
                print(f"   Columns: {list(df.columns)}")
                
                self.loaded_data[key] = df
                
            except Exception as e:
                print(f"❌ Error loading {key}: {str(e)}")
                self.loaded_data[key] = pd.DataFrame()
        
        return self.loaded_data
    
    def load_aop_file(self, filepath):
        """Load AOP file with multiple sheets"""
        all_sheets = {}
        
        try:
            # Get all sheet names
            excel_file = pd.ExcelFile(filepath)
            sheet_names = excel_file.sheet_names
            
            print(f"   Found {len(sheet_names)} sheets: {sheet_names}")
            
            # Load each sheet
            for sheet in sheet_names:
                if sheet in AOP_SHEET_MAPPING:
                    df = pd.read_excel(filepath, sheet_name=sheet)
                    # Skip first few rows if they contain headers
                    if sheet == 'Summary Targets':
                        df = df.iloc[2:]  # Skip the header rows
                    elif sheet == 'Sales Targets':
                        df = df.iloc[1:]  # Skip the title row
                    elif sheet == 'Collections Targets':
                        df = df.iloc[2:]  # Skip the title row
                    elif sheet == 'Construction CoC Targets':
                        df = df.iloc[2:]  # Skip the title row
                    
                    df = self.apply_aop_mapping(df, sheet)
                    all_sheets[sheet] = df
                    print(f"   Loaded sheet '{sheet}': {len(df)} rows")
            
            # Combine all sheets into one dataframe
            if all_sheets:
                # Start with the first sheet
                combined_df = all_sheets.get('Summary Targets', pd.DataFrame())
                # Add other sheets
                for sheet, df in all_sheets.items():
                    if sheet != 'Summary Targets' and not df.empty:
                        combined_df = pd.concat([combined_df, df], ignore_index=True)
                
                return combined_df
            else:
                return pd.DataFrame()
                
        except Exception as e:
            print(f"   Error loading AOP: {str(e)}")
            return pd.DataFrame()
    
    def apply_mapping(self, df, key):
        """Apply column mapping to dataframe"""
        mapping = COLUMN_MAPPING.get(key, {})
        
        # Only rename columns that exist
        rename_dict = {}
        for old_col, new_col in mapping.items():
            if old_col in df.columns:
                rename_dict[old_col] = new_col
        
        if rename_dict:
            print(f"   Mapping columns: {len(rename_dict)} columns")
            df = df.rename(columns=rename_dict)
        
        return df
    
    def apply_aop_mapping(self, df, sheet_name):
        """Apply AOP sheet mapping"""
        mapping = AOP_SHEET_MAPPING.get(sheet_name, {})
        
        # Only rename columns that exist
        rename_dict = {}
        for old_col, new_col in mapping.items():
            if old_col in df.columns:
                rename_dict[old_col] = new_col
        
        if rename_dict:
            df = df.rename(columns=rename_dict)
        
        return df
    
    def get_data(self):
        """Get loaded data"""
        return self.loaded_data
    
    def get_data_summary(self):
        """Get summary of loaded data"""
        summary = {}
        for key, df in self.loaded_data.items():
            if not df.empty:
                summary[key] = {
                    'rows': len(df),
                    'columns': list(df.columns),
                    'null_values': df.isna().sum().sum()
                }
            else:
                summary[key] = {'rows': 0, 'columns': [], 'null_values': 0}
        return summary


def load_data_with_mapping():
    """Quick function to load data with column mapping"""
    loader = FixedDataLoader()
    data = loader.load_all_files()
    return data


if __name__ == "__main__":
    # Test the loader
    data = load_data_with_mapping()
    
    print("\n" + "="*60)
    print("DATA LOADING SUMMARY")
    print("="*60)
    
    for key, df in data.items():
        print(f"\n{key.upper()}:")
        print(f"  Rows: {len(df)}")
        print(f"  Columns: {list(df.columns)}")
        if not df.empty:
            print(f"  Sample data:")
            print(df.head(2))