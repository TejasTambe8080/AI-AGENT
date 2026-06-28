"""
Render.com Entry Point
This file is executed when the application starts on Render
"""

import sys
import os
import subprocess

print("="*80)
print("GODREJ PROPERTIES - AI AGENT (RENDER DEPLOYMENT)")
print("="*80)
print(f"Python Version: {sys.version}")
print(f"Working Directory: {os.getcwd()}")
print("="*80)

# Check if data folder exists, create if not
if not os.path.exists('data'):
    os.makedirs('data')
    print("✅ Created data folder")

# Check if output folder exists, create if not
if not os.path.exists('output'):
    os.makedirs('output')
    print("✅ Created output folder")

print("="*80)
print("Starting Streamlit Server...")
print("="*80)

# Run streamlit
subprocess.run([
    "streamlit", "run", "streamlit_app.py",
    "--server.port", os.getenv("PORT", "8501"),
    "--server.address", "0.0.0.0"
])