"""
Streamlit Web Dashboard - Godrej Properties AI Agent
Deployed on Render.com
"""

import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import sys
import os
import io
import base64
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="Godrej Properties - AI Agent",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1a5276;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #5d6d7e;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f3f8;
        padding: 1.2rem;
        border-radius: 10px;
        border-left: 4px solid #2e86c1;
        margin: 0.5rem 0;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: bold;
        color: #1a5276;
    }
    .metric-label {
        font-size: 0.9rem;
        color: #5d6d7e;
    }
    .warning-box {
        background-color: #fdebd0;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #e67e22;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #d5f5e3;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #27ae60;
        margin: 1rem 0;
    }
    .critical-box {
        background-color: #fadbd8;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #e74c3c;
        margin: 1rem 0;
    }
    .stButton > button {
        width: 100%;
        background-color: #1a5276;
        color: white;
        font-weight: bold;
        padding: 0.75rem;
        font-size: 1.1rem;
    }
    .stButton > button:hover {
        background-color: #2e86c1;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# ============================================
# DATA LOADING FUNCTIONS
# ============================================

@st.cache_data
def load_data():
    """Load data from files"""
    data_path = Path('./data')
    loaded_data = {}
    
    files = {
        'sales': 'AI_Assignment_Input_1_Sales_SANITIZED.xlsx',
        'construction': 'AI_Assignment_Input_2_Construction_Tracking.xlsx',
        'collections': 'AI_Assignment_Input_3_Collections_Tracker.xlsx',
        'aop': 'AI_Assignment_Input_4_AOP_Targets.xlsx'
    }
    
    for key, filename in files.items():
        filepath = data_path / filename
        if filepath.exists():
            try:
                # Load based on file type
                if key == 'sales':
                    df = pd.read_excel(filepath, header=0)
                elif key == 'collections':
                    df_raw = pd.read_excel(filepath, header=None)
                    header_row = None
                    for idx, row in df_raw.iterrows():
                        if 'Project Name' in [str(v).strip() for v in row.values]:
                            header_row = idx
                            break
                    if header_row is not None:
                        df = pd.read_excel(filepath, header=header_row)
                    else:
                        df = pd.read_excel(filepath, header=3)
                elif key == 'construction':
                    df_raw = pd.read_excel(filepath, header=None)
                    header_row = None
                    for idx, row in df_raw.iterrows():
                        if 'Tower' in [str(v).strip() for v in row.values]:
                            header_row = idx
                            break
                    if header_row is not None:
                        df = pd.read_excel(filepath, header=header_row)
                    else:
                        df = pd.read_excel(filepath, header=2)
                else:  # aop
                    df = pd.read_excel(filepath, sheet_name=0, header=2)
                
                loaded_data[key] = df
            except Exception as e:
                st.warning(f"Could not load {key}: {str(e)}")
                loaded_data[key] = pd.DataFrame()
        else:
            loaded_data[key] = pd.DataFrame()
    
    return loaded_data

def run_analysis(data):
    """Run analysis on loaded data"""
    results = {}
    
    # Sales Analysis
    if 'sales' in data and not data['sales'].empty:
        sales_df = data['sales']
        results['sales'] = {
            'total_booking': sales_df['Booking Value'].sum(),
            'total_units': len(sales_df),
            'product_mix': sales_df['Product Type'].value_counts().to_dict(),
            'status': sales_df['Status'].value_counts().to_dict()
        }
    
    # Collections Analysis
    if 'collections' in data and not data['collections'].empty:
        coll_df = data['collections']
        results['collections'] = {
            'total_collected': coll_df['Amount Collected'].sum(),
            'total_demand': coll_df['Demand Raised'].sum(),
            'total_outstanding': coll_df['Outstanding'].sum(),
            'overdue_count': len(coll_df[coll_df['Overdue Days'] > 30]),
            'collection_ratio': (coll_df['Amount Collected'].sum() / coll_df['Demand Raised'].sum() * 100) if coll_df['Demand Raised'].sum() > 0 else 0
        }
    
    # Construction Analysis
    if 'construction' in data and not data['construction'].empty:
        const_df = data['construction']
        results['construction'] = {
            'avg_progress': const_df['Actual Progress'].mean(),
            'total_delays': const_df['Delay Days'].sum(),
            'delayed_count': len(const_df[const_df['Delay Days'] > 15]),
            'cost_impact': const_df['Cost Impact'].sum()
        }
    
    return results

# ============================================
# MAIN APP
# ============================================

# Header
st.markdown("<h1 class='main-header'>🏢 Godrej Properties</h1>", unsafe_allow_html=True)
st.markdown("<p class='sub-header'>AI Site Performance & Cash Flow Agent</p>", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://www.godrejproperties.com/images/logo.png", width=200)
    st.markdown("---")
    
    st.markdown("### 📊 Dashboard Controls")
    
    # File upload option
    use_upload = st.checkbox("Upload files manually", help="If checked, upload files instead of using data folder")
    
    if use_upload:
        uploaded_files = st.file_uploader(
            "Upload Excel Files",
            type=['xlsx', 'xls'],
            accept_multiple_files=True
        )
    
    st.markdown("---")
    st.markdown("### 📁 Data Status")
    
    # Check data folder
    data_path = Path('./data')
    if data_path.exists():
        files = list(data_path.glob('*.xlsx'))
        if files:
            st.success(f"✅ {len(files)} files in data/")
            for f in files:
                st.write(f"   📄 {f.name}")
        else:
            st.warning("⚠️ No Excel files found")
    else:
        st.warning("⚠️ Data folder not found")
    
    st.markdown("---")
    st.markdown("### 🔧 Quick Links")
    st.markdown("[📖 Documentation](./README.md)")
    st.markdown("[🏗️ Architecture](./Architecture.md)")
    
    st.markdown("---")
    st.markdown(f"**Version:** 1.0.0")
    st.markdown(f"**Updated:** {datetime.now().strftime('%B %Y')}")

# Main content
col1, col2, col3, col4 = st.columns(4)

# Load data
with st.spinner("Loading data..."):
    data = load_data()

# Check if we have data
has_data = any(not df.empty for df in data.values())

if has_data:
    # Run analysis
    results = run_analysis(data)
    
    # Display metrics
    with col1:
        if 'sales' in results:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">🏠 Total Sales</div>
                <div class="metric-value">₹{results['sales']['total_booking']/1e6:.1f}M</div>
                <div class="metric-label">{results['sales']['total_units']} Units</div>
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        if 'collections' in results:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">💰 Collections</div>
                <div class="metric-value">₹{results['collections']['total_collected']/1e6:.1f}M</div>
                <div class="metric-label">Ratio: {results['collections']['collection_ratio']:.1f}%</div>
            </div>
            """, unsafe_allow_html=True)
    
    with col3:
        if 'construction' in results:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">🏗️ Construction</div>
                <div class="metric-value">{results['construction']['avg_progress']:.1f}%</div>
                <div class="metric-label">Delays: {results['construction']['delayed_count']}</div>
            </div>
            """, unsafe_allow_html=True)
    
    with col4:
        if 'collections' in results and 'construction' in results:
            ncf = results['collections']['total_collected'] - results['construction']['cost_impact']
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">💵 Net Cash Flow</div>
                <div class="metric-value">₹{ncf/1e6:.1f}M</div>
                <div class="metric-label">{'Positive' if ncf > 0 else 'Negative'}</div>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Warnings and Alerts
    st.markdown("### ⚠️ Alerts & Warnings")
    
    alert_col1, alert_col2 = st.columns(2)
    
    with alert_col1:
        if 'collections' in results:
            if results['collections']['collection_ratio'] < 85:
                st.markdown("""
                <div class="critical-box">
                    <strong>🔴 Collections Risk</strong><br>
                    Collections below 85% target. Immediate action required.
                </div>
                """, unsafe_allow_html=True)
            
            if results['collections']['overdue_count'] > 0:
                st.markdown(f"""
                <div class="warning-box">
                    <strong>🟡 Overdue Customers</strong><br>
                    {results['collections']['overdue_count']} customers overdue >30 days.
                </div>
                """, unsafe_allow_html=True)
    
    with alert_col2:
        if 'construction' in results:
            if results['construction']['delayed_count'] > 0:
                st.markdown(f"""
                <div class="warning-box">
                    <strong>🟡 Construction Delays</strong><br>
                    {results['construction']['delayed_count']} milestones delayed >15 days.
                </div>
                """, unsafe_allow_html=True)
    
    # Detailed Reports
    st.markdown("---")
    st.markdown("### 📊 Detailed Reports")
    
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Sales", "💰 Collections", "🏗️ Construction", "📋 Raw Data"])
    
    with tab1:
        if 'sales' in data and not data['sales'].empty:
            st.dataframe(data['sales'].head(10), use_container_width=True)
            st.caption(f"Showing 10 of {len(data['sales'])} rows")
    
    with tab2:
        if 'collections' in data and not data['collections'].empty:
            st.dataframe(data['collections'].head(10), use_container_width=True)
            st.caption(f"Showing 10 of {len(data['collections'])} rows")
    
    with tab3:
        if 'construction' in data and not data['construction'].empty:
            st.dataframe(data['construction'].head(10), use_container_width=True)
            st.caption(f"Showing 10 of {len(data['construction'])} rows")
    
    with tab4:
        # Summary of all data
        summary_data = []
        for key, df in data.items():
            if not df.empty:
                summary_data.append({
                    'Dataset': key.capitalize(),
                    'Rows': len(df),
                    'Columns': len(df.columns),
                    'Null Values': df.isna().sum().sum()
                })
        if summary_data:
            st.dataframe(pd.DataFrame(summary_data), use_container_width=True)
    
    # Download button
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 Generate Full Report", use_container_width=True):
            st.info("Generating report... Please wait.")
            
            # Create a simple report
            with pd.ExcelWriter('output/reports/web_report.xlsx') as writer:
                for key, df in data.items():
                    if not df.empty:
                        df.to_excel(writer, sheet_name=key.capitalize(), index=False)
            
            st.success("✅ Report generated!")
            
            # Download button
            with open('output/reports/web_report.xlsx', 'rb') as f:
                st.download_button(
                    label="📥 Download Report",
                    data=f,
                    file_name=f"Godrej_Report_{datetime.now().strftime('%Y%m%d')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

else:
    # No data message
    st.markdown("""
    <div style="text-align: center; padding: 3rem;">
        <h2>📂 No Data Found</h2>
        <p style="font-size: 1.1rem; color: #5d6d7e;">
            Please place the Excel files in the <strong>data/</strong> folder or upload them using the sidebar.
        </p>
        <br>
        <p style="font-size: 0.9rem; color: #85929e;">
            Expected files:<br>
            • AI_Assignment_Input_1_Sales_SANITIZED.xlsx<br>
            • AI_Assignment_Input_2_Construction_Tracking.xlsx<br>
            • AI_Assignment_Input_3_Collections_Tracker.xlsx<br>
            • AI_Assignment_Input_4_AOP_Targets.xlsx
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Show upload option
    if st.button("📤 Upload Files", use_container_width=True):
        st.info("Use the sidebar to upload files")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #7f8c8d; padding: 1rem;">
    <small>
        Godrej Properties - AI Site Performance & Cash Flow Agent<br>
        Built with ❤️ Tejas Tambe 
    </small>
</div>
""", unsafe_allow_html=True)