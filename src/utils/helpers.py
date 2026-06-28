"""
Helper Functions Module
Purpose: Common utility functions used across the application
Author: AI Automation Engineer
Date: 2024
"""

import re
from datetime import datetime, timedelta
from typing import Any, Optional, Union
import pandas as pd
import numpy as np


def validate_date(date_str: Any) -> Optional[datetime]:
    """
    Validate and convert date string to datetime object
    
    Args:
        date_str: Date string or any value
        
    Returns:
        datetime object or None if invalid
    """
    if pd.isna(date_str) or date_str is None:
        return None
    
    if isinstance(date_str, datetime):
        return date_str
    
    if isinstance(date_str, pd.Timestamp):
        return date_str.to_pydatetime()
    
    try:
        # Try multiple date formats
        for fmt in ['%Y-%m-%d', '%d-%m-%Y', '%m/%d/%Y', '%d/%m/%Y', '%Y%m%d']:
            try:
                return datetime.strptime(str(date_str), fmt)
            except ValueError:
                continue
        
        # Try pandas to_datetime as fallback
        return pd.to_datetime(date_str).to_pydatetime()
    except:
        return None


def calculate_percentage(value: float, total: float) -> float:
    """
    Calculate percentage safely
    
    Args:
        value: The value
        total: The total
        
    Returns:
        Percentage value or 0 if total is 0
    """
    if total == 0:
        return 0.0
    return (value / total) * 100


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """
    Perform division safely
    
    Args:
        numerator: The numerator
        denominator: The denominator
        default: Default value if division by zero
        
    Returns:
        Division result or default value
    """
    if denominator == 0:
        return default
    return numerator / denominator


def clean_text(text: Any) -> str:
    """
    Clean and normalize text
    
    Args:
        text: Input text
        
    Returns:
        Cleaned text
    """
    if pd.isna(text) or text is None:
        return ''
    
    text = str(text)
    # Remove extra spaces
    text = ' '.join(text.split())
    # Remove special characters (keep alphanumeric, spaces, and basic punctuation)
    text = re.sub(r'[^\w\s\-\.]', '', text)
    return text.strip()


def format_currency(amount: float, currency: str = '₹') -> str:
    """
    Format currency amount
    
    Args:
        amount: The amount
        currency: Currency symbol
        
    Returns:
        Formatted currency string
    """
    if pd.isna(amount) or amount is None:
        return f"{currency}0"
    
    try:
        amount = float(amount)
        if amount >= 1e7:  # Crores
            return f"{currency}{amount/1e7:.2f} Cr"
        elif amount >= 1e5:  # Lakhs
            return f"{currency}{amount/1e5:.2f} L"
        else:
            return f"{currency}{amount:,.0f}"
    except:
        return f"{currency}0"


def get_month_year(date_value: Any) -> str:
    """
    Get month-year string from date
    
    Args:
        date_value: Date input
        
    Returns:
        Month-Year string (e.g., "Jan 2024")
    """
    dt = validate_date(date_value)
    if dt:
        return dt.strftime("%b %Y")
    return "Unknown"


def days_between(date1: Any, date2: Any) -> int:
    """
    Calculate days between two dates
    
    Args:
        date1: First date
        date2: Second date
        
    Returns:
        Number of days difference
    """
    dt1 = validate_date(date1)
    dt2 = validate_date(date2)
    
    if dt1 and dt2:
        return abs((dt2 - dt1).days)
    return 0


def is_overdue(date_value: Any, days_threshold: int = 30) -> bool:
    """
    Check if a date is overdue beyond threshold
    
    Args:
        date_value: Date to check
        days_threshold: Number of days threshold
        
    Returns:
        True if overdue, False otherwise
    """
    dt = validate_date(date_value)
    if not dt:
        return False
    
    days_past_due = (datetime.now() - dt).days
    return days_past_due > days_threshold


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and normalize dataframe
    
    Args:
        df: Input dataframe
        
    Returns:
        Cleaned dataframe
    """
    df = df.copy()
    
    # Remove duplicate rows
    df = df.drop_duplicates()
    
    # Reset index
    df = df.reset_index(drop=True)
    
    # Clean column names
    df.columns = [clean_text(col) for col in df.columns]
    
    # Clean string columns
    for col in df.select_dtypes(include=['object']).columns:
        df[col] = df[col].apply(clean_text)
    
    return df


def merge_dataframes(df1: pd.DataFrame, df2: pd.DataFrame, 
                     on: Union[str, list], how: str = 'inner') -> pd.DataFrame:
    """
    Merge two dataframes with error handling
    
    Args:
        df1: First dataframe
        df2: Second dataframe
        on: Column(s) to merge on
        how: Merge type ('inner', 'left', 'right', 'outer')
        
    Returns:
        Merged dataframe
    """
    try:
        # Ensure merge columns exist
        if isinstance(on, str):
            on = [on]
        
        for col in on:
            if col not in df1.columns:
                raise ValueError(f"Column '{col}' not found in first dataframe")
            if col not in df2.columns:
                raise ValueError(f"Column '{col}' not found in second dataframe")
        
        # Perform merge
        merged = pd.merge(df1, df2, on=on, how=how)
        return merged
    
    except Exception as e:
        raise Exception(f"Failed to merge dataframes: {str(e)}")


def aggregate_by_group(df: pd.DataFrame, group_by: Union[str, list], 
                       agg_dict: dict) -> pd.DataFrame:
    """
    Aggregate dataframe by group
    
    Args:
        df: Input dataframe
        group_by: Column(s) to group by
        agg_dict: Aggregation dictionary
        
    Returns:
        Aggregated dataframe
    """
    return df.groupby(group_by).agg(agg_dict).reset_index()


def detect_outliers(df: pd.DataFrame, column: str, 
                   method: str = 'iqr', threshold: float = 1.5) -> pd.Series:
    """
    Detect outliers in a column
    
    Args:
        df: Input dataframe
        column: Column name
        method: Detection method ('iqr' or 'zscore')
        threshold: Threshold for detection
        
    Returns:
        Boolean series indicating outliers
    """
    if method == 'iqr':
        Q1 = df[column].quantile(0.25)
        Q3 = df[column].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - threshold * IQR
        upper_bound = Q3 + threshold * IQR
        return (df[column] < lower_bound) | (df[column] > upper_bound)
    
    elif method == 'zscore':
        from scipy import stats
        z_scores = np.abs(stats.zscore(df[column].dropna()))
        return pd.Series(z_scores > threshold, index=df.index)
    
    else:
        raise ValueError(f"Unknown method: {method}")


def create_summary_statistics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create summary statistics for dataframe
    
    Args:
        df: Input dataframe
        
    Returns:
        Summary statistics dataframe
    """
    summary = pd.DataFrame()
    
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            summary.loc[col, 'Type'] = 'Numeric'
            summary.loc[col, 'Count'] = df[col].count()
            summary.loc[col, 'Mean'] = df[col].mean()
            summary.loc[col, 'Std'] = df[col].std()
            summary.loc[col, 'Min'] = df[col].min()
            summary.loc[col, 'Max'] = df[col].max()
            summary.loc[col, 'Nulls'] = df[col].isna().sum()
        else:
            summary.loc[col, 'Type'] = 'Categorical'
            summary.loc[col, 'Count'] = df[col].count()
            summary.loc[col, 'Unique'] = df[col].nunique()
            summary.loc[col, 'Nulls'] = df[col].isna().sum()
            summary.loc[col, 'Most Common'] = df[col].mode().iloc[0] if not df[col].mode().empty else 'N/A'
    
    return summary