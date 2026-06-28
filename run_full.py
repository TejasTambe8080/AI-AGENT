"""
Full application runner with fixed column mapping
"""

import sys
import os
import pandas as pd
from pathlib import Path

# Add src and fix_files to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'fix_files'))

# Import our custom loader
from fix_data_loader import FixedDataLoader

# Patch the main module's data loader
import src.main
from src.utils.logger import logger

# Create a patched version of the GodrejPerformanceAgent class
class PatchedGodrejPerformanceAgent(src.main.GodrejPerformanceAgent):
    def load_data(self):
        """Override load_data with fixed version"""
        logger.info("Step 1: Loading data with column mapping...")
        try:
            loader = FixedDataLoader()
            self.raw_data = loader.load_all_files()
            
            # Check if all files loaded successfully
            empty_files = [key for key, df in self.raw_data.items() if df.empty]
            if empty_files:
                logger.warning(f"Empty dataframes: {empty_files}")
            
            logger.info(f"Loaded {len(self.raw_data)} files successfully")
            return True
        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            return False

# Replace the original class with our patched version
src.main.GodrejPerformanceAgent = PatchedGodrejPerformanceAgent

if __name__ == "__main__":
    # Run the main application
    from src.main import main
    main()