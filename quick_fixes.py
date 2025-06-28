"""
Quick fixes for Journal and Insights sections to resolve immediate functional issues
"""

import streamlit as st
import pandas as pd
from datetime import datetime

def safe_pandas_operations():
    """Apply safe pandas operations to avoid type errors"""
    
    # Fix for dashboard pandas to_dict issue
    def safe_to_dict(df):
        try:
            return df.to_dict('records')
        except:
            return df.to_dict(orient='records')
    
    return safe_to_dict

def safe_timestamp_display(timestamp):
    """Safely display timestamps regardless of pandas type issues"""
    try:
        if isinstance(timestamp, str):
            return pd.to_datetime(timestamp).strftime('%Y-%m-%d %H:%M')
        elif hasattr(timestamp, 'strftime'):
            return timestamp.strftime('%Y-%m-%d %H:%M')
        else:
            return str(timestamp)
    except:
        return str(timestamp)

def safe_series_check(series_value):
    """Safely check series values without pandas boolean errors"""
    try:
        if hasattr(series_value, '__len__'):
            return len(series_value) > 0
        elif series_value is None:
            return False
        else:
            return bool(series_value)
    except:
        return False