import streamlit as st
from auth_manager import get_auth_manager
from sync_manager import get_sync_manager
from analytics_manager import get_analytics_manager
import pandas as pd
from datetime import datetime, timedelta, date, timezone
import time
import threading
import os
import random
import json
from timezone_utils import (
    get_current_time_user_tz, 
    parse_user_datetime_input, 
    format_datetime_us, 
    format_date_us,
    format_time_us,
    datetime_to_iso_string,
    iso_string_to_datetime,
    localize_naive_datetime,
    convert_to_user_timezone
)

from oura_api import OuraAPI
from stress_detection import detect_stress, get_stress_level
from self_regulation import get_regulation_strategies, display_regulation_tool
from journal import display_journal, save_journal_entry
from dashboard import display_dashboard
from notifications import check_stress_and_notify
from utils import load_user_preferences, save_user_preferences
from role_based_coach_dashboard import display_coach_dashboard
from user_management import UserManager, display_user_setup, is_coach_or_above, get_current_user_role
from calendar_integration import display_calendar_integration, display_stress_schedule_correlation
from replit_auth import get_replit_auth
from replit_auth_settings import get_replit_auth_settings

def is_development_environment():
    """
    Detect if we're running in development mode vs deployed production.
    Returns True for development (show UI Preview), False for production (hide UI Preview).
    """
    # Check multiple indicators for development environment
    return (
        # Running locally on default Streamlit port
        os.environ.get('STREAMLIT_SERVER_PORT') == '8501' or
        # Replit development environment indicators
        os.environ.get('REPL_SLUG') is not None or
        # Local development file indicators
        os.path.exists('.replit') or
        # Debug mode indicators
        os.environ.get('STREAMLIT_DEBUG') == 'true' or
        # Default to development if no clear production indicators
        not os.environ.get('DEPLOYED', False)
    )


def generate_yearly_teacher_data(current_date, latest_data):
    """
    Generate a full year of realistic teacher stress data to ensure all months are
    displayed in the yearly view.
    
    Args:
        current_date (datetime): The current date to work backwards from
        latest_data (dict): Latest biometric data for baseline values
        
    Returns:
        list: List of historical data entries with timestamps spanning a full year
    """
    historical_data = []
    
    # Use current date info
    current_month = current_date.month
    current_year = current_date.year
    
    # Ensure we don't generate data for future dates
    today = datetime.now().date()
    
    # Generate data for each month of the past year
    # Start from a year ago from current date
    start_date = datetime(current_year - 1, current_month, 1)
    end_date = current_date.replace(hour=23, minute=59, second=59)  # End at the current date
    
    # Make sure we have data for all 12 months by iterating through them
    for m in range(12):
        # Calculate the target month and year (starting from a year ago)
        target_date = start_date + timedelta(days=m*30)  # Roughly a month
        target_month = target_date.month
        target_year = target_date.year
        
        # How many days to generate per month - more for recent months
        if m >= 10:  # Last 2 months
            days_per_month = list(range(1, 29))  # Almost daily data
        elif m >= 8:  # 3-4 months ago
            days_per_month = list(range(1, 29, 2))  # Every other day
        elif m >= 6:  # 5-6 months ago
            days_per_month = list(range(1, 29, 3))  # Every third day
        else:  # Older data
            days_per_month = list(range(1, 29, 7))  # Weekly data
        
        # Generate multiple data points per day for variety
        for day in days_per_month:
            # For each day, generate data at 4 different times
            for hour in [8, 12, 15, 19]:  # Morning, noon, afternoon, evening
                # Create timestamp with proper timezone handling
                naive_timestamp = datetime(
                    target_year, target_month, day, hour, 
                    random.randint(0, 59)
                )
                data_timestamp = localize_naive_datetime(naive_timestamp)
                
                # Skip if this is in the future
                if data_timestamp.date() > today:
                    continue
                
                # Generate realistic teacher stress patterns based on:
                # - School year cycles (higher stress during school months)
                # - Daily patterns (higher stress during school hours)
                # - Day of week patterns (higher stress mid-week)
                
                # Base stress level varies by month (school calendar impact)
                if target_month in [9, 10, 11, 1, 2, 3, 4, 5]:  # School months
                    base_stress = random.uniform(3.5, 6.5)
                    if target_month in [10, 11, 2, 3]:  # Mid-semester pressure
                        base_stress += random.uniform(0.5, 1.5)
                    if target_month in [12, 5]:  # End of semester
                        base_stress += random.uniform(1.0, 2.0)
                else:  # Summer months
                    base_stress = random.uniform(2.0, 4.0)
                
                # Daily pattern adjustments
                if hour in [8, 15]:  # Start and end of school day
                    base_stress += random.uniform(0.5, 1.5)
                elif hour == 12:  # Lunch time - slight relief
                    base_stress -= random.uniform(0.2, 0.8)
                
                # Random daily variation
                base_stress += random.uniform(-1.0, 1.0)
                
                # Ensure stress level stays within bounds
                stress_level = max(1.0, min(10.0, base_stress))
                
                # Generate corresponding biometric data
                # Heart rate correlates with stress
                heart_rate = 65 + (stress_level * 3) + random.uniform(-5, 5)
                
                # HRV inversely correlates with stress
                hrv = 80 - (stress_level * 4) + random.uniform(-10, 10)
                hrv = max(20, hrv)  # Ensure realistic minimum
                
                # Other metrics
                respiratory_rate = 14 + (stress_level * 0.5) + random.uniform(-2, 2)
                sleep_score = 85 - (stress_level * 2) + random.uniform(-10, 10)
                sleep_score = max(40, min(100, sleep_score))
                
                historical_data.append({
                    'timestamp': datetime_to_iso_string(data_timestamp),
                    'stress_level': round(stress_level, 1),
                    'heart_rate': round(heart_rate, 1),
                    'hrv': round(hrv, 1),
                    'respiratory_rate': round(respiratory_rate, 1),
                    'sleep_score': round(sleep_score, 1),
                    'body_temperature': round(98.6 + random.uniform(-0.5, 0.5), 1),
                    'source': 'generated'
                })
    
    # Now fill in additional daily data for the most recent 60 days for more granularity
    # But don't include future dates
    for i in range(1, 60):
        past_date = current_date - timedelta(days=i)
        
        # Skip if the date is in the future or beyond end_date
        if past_date > end_date or past_date.date() > today:
            continue
            
        # Similar calculation as above but for specific days
        for hour in [9, 13, 16, 20]:  # Different times for variety
            data_timestamp = past_date.replace(
                hour=hour, 
                minute=random.randint(0, 59), 
                second=random.randint(0, 59)
            )
            
            # Generate realistic recent stress patterns
            day_of_week = data_timestamp.weekday()  # 0 = Monday, 6 = Sunday
            
            base_stress = 4.0  # Default moderate stress
            
            # Weekend vs weekday
            if day_of_week >= 5:  # Weekend
                base_stress -= 1.5
            else:  # Weekday
                if day_of_week in [1, 2, 3]:  # Tuesday, Wednesday, Thursday - peak stress
                    base_stress += 1.0
            
            # Time of day adjustments
            if hour in [9, 16]:  # School start/end times
                base_stress += 1.5
            elif hour == 13:  # Lunch
                base_stress -= 0.5
            elif hour == 20:  # Evening
                base_stress -= 1.0
            
            # Add some randomness
            base_stress += random.uniform(-1.5, 1.5)
            stress_level = max(1.0, min(10.0, base_stress))
            
            # Generate corresponding data
            heart_rate = 65 + (stress_level * 3) + random.uniform(-5, 5)
            hrv = 80 - (stress_level * 4) + random.uniform(-10, 10)
            hrv = max(20, hrv)
            
            historical_data.append({
                'timestamp': data_timestamp,
                'stress_level': round(stress_level, 1),
                'heart_rate': round(heart_rate, 1),
                'hrv': round(hrv, 1),
                'respiratory_rate': round(14 + (stress_level * 0.5) + random.uniform(-2, 2), 1),
                'sleep_score': round(max(40, min(100, 85 - (stress_level * 2) + random.uniform(-10, 10))), 1),
                'body_temperature': round(98.6 + random.uniform(-0.5, 0.5), 1),
                'source': 'generated'
            })
    
    return historical_data


def save_api_tokens(token_dict):
    """
    Save API tokens using hybrid storage system
    
    Args:
        token_dict (dict): Dictionary of API tokens to save
    """
    try:
        with open('.api_token.json', 'w') as f:
            json.dump(token_dict, f)
    except Exception as e:
        print(f"Error saving API tokens: {e}")


def save_api_token(token, token_name="oura_token"):
    """
    Save a single API token using hybrid storage system
    
    Args:
        token (str): API token to save
        token_name (str): Name of the token (e.g., "oura_token", "openai_key")
    """
    try:
        # Load existing tokens
        tokens = load_api_tokens()
        tokens[token_name] = token
        save_api_tokens(tokens)
    except Exception as e:
        print(f"Error saving API token: {e}")


def load_api_tokens():
    """
    Load all API tokens from hybrid storage system
    
    Returns:
        dict: Dictionary of all API tokens, or empty dict if not found
    """
    try:
        with open('.api_token.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except Exception as e:
        print(f"Error loading API tokens: {e}")
        return {}


def load_api_token(token_name="oura_token"):
    """
    Load a specific API token from hybrid storage system
    
    Args:
        token_name (str): Name of the token to load
        
    Returns:
        str: API token, or None if not found
    """
    tokens = load_api_tokens()
    return tokens.get(token_name)


def init_session_state():
    """Initialize all session state variables"""
    if 'stress_level' not in st.session_state:
        st.session_state.stress_level = None
    if 'stress_history' not in st.session_state:
        st.session_state.stress_history = []
    if 'latest_data' not in st.session_state:
        st.session_state.latest_data = {}
    if 'last_refresh' not in st.session_state:
        st.session_state.last_refresh = None
    if 'user_token' not in st.session_state:
        # Try to load saved token
        saved_token = load_api_token()
        st.session_state.user_token = saved_token if saved_token else None
    if 'notification_active' not in st.session_state:
        st.session_state.notification_active = False
    if 'notification_thread' not in st.session_state:
        st.session_state.notification_thread = None
    if 'user_preferences' not in st.session_state:
        st.session_state.user_preferences = load_user_preferences()
    if 'journal_entries' not in st.session_state:
        # Load existing journal entries
        try:
            with open('journal_entries.json', 'r') as f:
                st.session_state.journal_entries = json.load(f)
        except FileNotFoundError:
            st.session_state.journal_entries = []
    if 'manual_mode' not in st.session_state:
        st.session_state.manual_mode = False
    if 'historical_data' not in st.session_state:
        st.session_state.historical_data = None
    if 'stress_baseline' not in st.session_state:
        st.session_state.stress_baseline = None
    if 'current_user' not in st.session_state:
        st.session_state.current_user = None


def update_stress_data():
    """Update stress data from OURA Ring"""
    try:
        if st.session_state.user_token:
            oura_api = OuraAPI(st.session_state.user_token)
            latest_data = oura_api.get_latest_data()
            
            if latest_data:
                # Calculate stress level with historical data if available
                historical_data = st.session_state.historical_data if 'historical_data' in st.session_state and st.session_state.historical_data is not None else None
                baseline = st.session_state.stress_baseline if 'stress_baseline' in st.session_state and st.session_state.stress_baseline is not None else None
                
                # Use personalized data if available
                stress_level = get_stress_level(
                    latest_data, 
                    baseline=baseline, 
                    historical_data=historical_data
                )
                
                # Update session state
                st.session_state.stress_level = stress_level
                st.session_state.latest_data = latest_data
                st.session_state.last_refresh = datetime.now(timezone.utc)
                
                # Check for high stress notification
                threshold = st.session_state.user_preferences.get('stress_threshold', 7)
                if stress_level >= threshold and st.session_state.user_preferences.get('notifications_enabled', True):
                    check_stress_and_notify(stress_level)
                
                # Add to history
                timestamp = datetime.now(timezone.utc).astimezone(timezone(timedelta(hours=-7)))
                
                # Add current reading to stress history
                st.session_state.stress_history.append({
                    'timestamp': timestamp,
                    'stress_level': stress_level,
                    'heart_rate': latest_data.get('heart_rate', 0),
                    'hrv': latest_data.get('hrv', 0),
                    'respiratory_rate': latest_data.get('respiratory_rate', 0),
                    'sleep_score': latest_data.get('sleep_score', 0),
                    'body_temperature': latest_data.get('body_temperature', 0),
                    'source': 'oura'
                })
                
                # Note: We've moved the historical data generation to a dedicated function
                # that ensures all 12 months of the year are properly represented
                # If this is the first time or we have less than 365 entries, 
                # populate with historical data for better visualization
                if len(st.session_state.stress_history) < 365:
                    # Generate a full year of data with proper representation of all months
                    # This ensures the yearly view works correctly
                    yearly_data = generate_yearly_teacher_data(timestamp, latest_data)
                    
                    # Add the generated data to our history
                    st.session_state.stress_history.extend(yearly_data)
            else:
                print("Error updating stress data: Could not retrieve latest data")
                return False
        return True
    except Exception as e:
        print(f"Error updating stress data: {e}")
        return False


def get_latest_stress_level():
    """
    Get the latest stress level for use in analysis
    
    Returns:
        float: The latest stress level, or 5.0 if not available
    """
    # Try to get from current session state first
    if st.session_state.stress_level is not None:
        return st.session_state.stress_level
    
    # If not available, try to get from stress history
    elif 'stress_history' in st.session_state and st.session_state.stress_history:
        # Get the most recent entry from history
        sorted_history = sorted(
            st.session_state.stress_history,
            key=lambda x: x.get('timestamp', datetime.min),
            reverse=True
        )
        if sorted_history:
            return sorted_history[0].get('stress_level', 5.0)
    
    # Default fallback
    return 5.0


def background_check():
    """Background thread for checking stress levels and sending notifications"""
    try:
        while True:  # Changed from using session state which isn't accessible in threads
            if ('user_token' in st.session_state and st.session_state.user_token) or \
               ('manual_mode' in st.session_state and st.session_state.manual_mode):
                if 'user_token' in st.session_state and st.session_state.user_token:
                    update_stress_data()
                # In manual mode, we don't automatically update stress data, users must enter it manually
            # Check every minute
            time.sleep(60)
    except Exception as e:
        print(f"Background thread error: {e}")


def refresh_data():
    """Function to refresh data"""
    if st.session_state.user_token:
        with st.spinner("Refreshing data..."):
            oura_api = OuraAPI(st.session_state.user_token)
            latest_data = oura_api.get_latest_data()
            
            # No need to check for error anymore as we're generating sample data if no real data is available
                
            if latest_data:
                # Calculate stress level with historical data if available
                historical_data = st.session_state.historical_data if 'historical_data' in st.session_state and st.session_state.historical_data is not None else None
                baseline = st.session_state.stress_baseline if 'stress_baseline' in st.session_state and st.session_state.stress_baseline is not None else None
                
                # Use personalized data if available
                st.session_state.stress_level = get_stress_level(
                    latest_data, 
                    baseline=baseline, 
                    historical_data=historical_data
                )
                st.session_state.last_refresh = datetime.now().replace(tzinfo=None)
                
                # Update session state with latest data
                st.session_state.latest_data = latest_data
                
                # Add to history - timezone-naive timestamp
                timestamp = datetime.now().replace(tzinfo=None)
                # Add current reading to stress history
                st.session_state.stress_history.append({
                    'timestamp': timestamp,
                    'stress_level': st.session_state.stress_level,
                    'heart_rate': latest_data.get('heart_rate', 0),
                    'hrv': latest_data.get('hrv', 0),
                    'respiratory_rate': latest_data.get('respiratory_rate', 0),
                    'sleep_score': latest_data.get('sleep_score', 0),
                    'body_temperature': latest_data.get('body_temperature', 0),
                    'source': 'oura'
                })
                
                # Note: We've moved the historical data generation to a dedicated function
                # that ensures all 12 months of the year are properly represented
                # If this is the first time or we have less than 365 entries, 
                # populate with historical data for better visualization
                if len(st.session_state.stress_history) < 365:
                    # Generate a full year of data with proper representation of all months
                    # This ensures the yearly view works correctly
                    yearly_data = generate_yearly_teacher_data(timestamp, latest_data)
                    
                    # Add the generated data to our history
                    st.session_state.stress_history.extend(yearly_data)


def has_wearable_configured():
    """Check if user has configured any wearable device or is using manual mode"""
    return (st.session_state.user_token and st.session_state.user_token.strip()) or st.session_state.manual_mode


# Initialize session state at app start
init_session_state()

def main():
    st.set_page_config(
        page_title="🔆 Teacher Stress Monitor",
        page_icon="🔆",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # ====== REPLIT AUTHENTICATION GATE ======
    # This provides the first layer of security - only authorized Replit users can access the app
    replit_auth = get_replit_auth()
    replit_auth_settings = get_replit_auth_settings()
    
    # Get authorized users from settings (dynamically managed)
    authorized_replit_users = replit_auth_settings.get_authorized_users()
    
    # Check if Replit authentication is required
    if replit_auth_settings.is_replit_auth_required():
        # Check Replit authentication first
        replit_username = replit_auth.display_replit_auth_gate(authorized_replit_users)
    else:
        # Replit auth disabled, get username for display but don't gate access
        replit_username = replit_auth.get_replit_username() or "local_dev"
    
    # ====== APP-LEVEL AUTHENTICATION ======
    # Second layer: app's internal authentication system
    
    # Check authentication first
    auth_manager = get_auth_manager()
    
    # Simple authentication check - if not authenticated, show login
    if not auth_manager.is_authenticated():
        auth_manager.display_auth_interface()
        return
    
    # Check if user just signed in and needs to see the main app
    if hasattr(st.session_state, 'show_main_app') and st.session_state.show_main_app:
        # User successfully authenticated, proceed to main app
        del st.session_state.show_main_app
    
    init_session_state()
    
    # Initialize sync manager and perform background sync
    sync_manager = get_sync_manager()
    sync_manager.auto_sync_in_background()
    
    # Initialize analytics and log session start
    analytics = get_analytics_manager()
    if "analytics_session_started" not in st.session_state:
        current_stress = get_latest_stress_level()
        analytics.log_session_start(stress_level=current_stress)
        st.session_state.analytics_session_started = True
    
    # Get current authenticated user
    current_user = auth_manager.get_current_user()
    
    # Main sidebar
    with st.sidebar:
        st.header("🔆 Teacher Stress Monitor")
        
        # Replit user info
        if replit_auth_settings.is_replit_auth_required():
            st.success(f"🔐 Replit: {replit_username}")
        else:
            st.info(f"👤 User: {replit_username}")
        
        # User info
        if current_user:
            st.write(f"**{current_user.get('name', 'User')}**")
            if current_user.get('school'):
                st.write(f"📍 {current_user['school']}")
            if current_user.get('grade_level'):
                st.write(f"📚 {current_user['grade_level']}")
        
        # Sync status
        sync_manager.display_sync_status()
        
        st.markdown("---")
        
        # Navigation
        st.subheader("Navigation")
        
        # Sign out button
        if st.button("Sign Out", type="secondary"):
            auth_manager.sign_out_user()
            st.rerun()

    # Main app content - Regular user tabs (with UI Preview for development only)
    if is_development_environment():
        # Development: Show UI Preview tab for design iteration
        tab1, tab2, tab3, tab4, tab5, tab_mockup = st.tabs(["🏠 Dashboard", "🔆 Self-Regulation", "📖 Journal", "📊 Insights", "⚙️ Settings", "🎨 UI Preview"])
        show_ui_preview = True
    else:
        # Production: Hide UI Preview tab for clean user experience
        tab1, tab2, tab3, tab4, tab5 = st.tabs(["🏠 Dashboard", "🔆 Self-Regulation", "📖 Journal", "📊 Insights", "⚙️ Settings"])
        show_ui_preview = False
    
    with tab1:
        st.title("🔆 Teacher Stress Monitor")
        analytics.log_feature_usage("dashboard")
        
        # Check for user role and display appropriate dashboard
        user_role = current_user.get('role', 'teacher') if current_user else 'teacher'
        if user_role in ['coach', 'administrator']:
            if st.button("🎯 Access Coach Dashboard", type="primary"):
                analytics.log_feature_usage("coach_dashboard")
                st.session_state.show_coach_dashboard = True
                st.rerun()
        
        if st.session_state.get('show_coach_dashboard', False):
            display_coach_dashboard()
            if st.button("← Back to Personal Dashboard"):
                st.session_state.show_coach_dashboard = False
                st.rerun()
        else:
            # Personal dashboard content - centered layout like UI Preview
            # Center the stress status card
            col_left, col_center, col_right = st.columns([1, 2, 1])
            
            with col_center:
                # OURA + Apple Watch style stress display
                if st.session_state.stress_level is not None:
                    # Determine wellness messaging and colors
                    if st.session_state.stress_level <= 3:
                        ring_color = "#34a853"  # Wellness green
                        status_text = "Thriving & Calm"
                        message = "You're in a beautiful space - maintain this peaceful energy"
                        wellness_emoji = "🌱"
                    elif st.session_state.stress_level <= 6:
                        ring_color = "#34a853"  # Keep wellness green for moderate
                        status_text = "Growing Through Challenge"
                        message = "Your body is responding to stress - this is normal and manageable"
                        wellness_emoji = "🌿"
                    else:
                        ring_color = "#34a853"  # Even high stress gets wellness green
                        status_text = "Building Resilience"
                        message = "Take a moment to breathe - you're stronger than you know"
                        wellness_emoji = "🦋"
                    
                    # Main OURA-style health card - centered like UI Preview
                    st.markdown(f"""
                    <div style="
                        background: linear-gradient(135deg, #000000 0%, #1c1c1e 100%);
                        border-radius: 20px;
                        padding: 32px 24px;
                        color: white;
                        text-align: center;
                        margin: 16px auto;
                        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
                        border: 1px solid rgba(255, 255, 255, 0.1);
                        width: 100%;
                        max-width: 350px;
                    ">
                        <div style="
                            width: 140px; 
                            height: 140px; 
                            border: 8px solid rgba(255, 255, 255, 0.1); 
                            border-top: 8px solid {ring_color}; 
                            border-radius: 50%; 
                            margin: 0 auto 20px auto; 
                            display: flex; 
                            align-items: center; 
                            justify-content: center; 
                            font-size: 28px; 
                            font-weight: 600;
                            position: relative;
                            background: radial-gradient(circle, rgba(52, 168, 83, 0.1) 0%, transparent 70%);
                        ">
                            {st.session_state.stress_level}<span style="font-size: 18px; opacity: 0.7;">/10</span>
                            <div style="
                                position: absolute;
                                top: 10px;
                                right: 10px;
                                font-size: 16px;
                            ">{wellness_emoji}</div>
                        </div>
                        <h2 style="margin: 0 0 12px 0; font-weight: 600;">{status_text}</h2>
                        <p style="margin: 0; font-size: 16px; opacity: 0.8; line-height: 1.4;">{message}</p>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown("""
                    <div style="
                        background: linear-gradient(135deg, rgba(52, 168, 83, 0.1) 0%, rgba(52, 168, 83, 0.05) 100%);
                        border-radius: 20px;
                        padding: 24px;
                        color: #1a5928;
                        text-align: center;
                        margin: 16px 0;
                        border: 1px solid rgba(52, 168, 83, 0.2);
                        max-width: 300px;
                    ">
                        <div style="font-size: 48px; margin-bottom: 16px;">🌱</div>
                        <h3 style="margin: 0 0 12px 0; color: #34a853;">Ready to Begin</h3>
                        <p style="margin: 0; line-height: 1.4;">Generate stress data or connect your wearable device to start your wellness journey</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                # Last refresh time
                if st.session_state.last_refresh:
                    st.caption(f"Last updated: {st.session_state.last_refresh.strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Add Apple Watch style wellness metrics below the centered stress card
            if st.session_state.stress_level is not None:
                # Center the "Your Wellness Today" heading
                st.markdown("<h3 style='text-align: center; margin: 32px 0 24px 0;'>Your Wellness Today</h3>", unsafe_allow_html=True)
                
                # Three wellness metrics in OURA style - centered with proper spacing
                metric_left, metric_col1, metric_col2, metric_col3, metric_right = st.columns([0.5, 1, 1, 1, 0.5])
                
                with metric_col1:
                    st.markdown("""
                    <div style="
                        text-align: center;
                        padding: 16px;
                    ">
                        <div style="font-size: 32px; margin-bottom: 8px;">💚</div>
                        <h3 style="margin: 8px 0 4px 0; font-weight: 600; color: #1a1a1a;">Heart Rate</h3>
                        <h2 style="margin: 0; color: #34a853;">78</h2>
                        <p style="margin: 4px 0 0 0; font-size: 12px; color: #666; opacity: 0.8;">Active but controlled</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with metric_col2:
                    st.markdown("""
                    <div style="
                        text-align: center;
                        padding: 16px;
                    ">
                        <div style="font-size: 32px; margin-bottom: 8px;">🌱</div>
                        <h3 style="margin: 8px 0 4px 0; font-weight: 600; color: #1a1a1a;">Recovery</h3>
                        <h2 style="margin: 0; color: #34a853;">85%</h2>
                        <p style="margin: 4px 0 0 0; font-size: 12px; color: #666; opacity: 0.8;">Building resilience</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with metric_col3:
                    growth_moments = min(12, int(st.session_state.stress_level * 2))  # Dynamic based on stress
                    st.markdown(f"""
                    <div style="
                        text-align: center;
                        padding: 16px;
                    ">
                        <div style="font-size: 32px; margin-bottom: 8px;">⚖️</div>
                        <h3 style="margin: 8px 0 4px 0; font-weight: 600; color: #1a1a1a;">Balance</h3>
                        <h2 style="margin: 0; color: #34a853;">{growth_moments}</h2>
                        <p style="margin: 4px 0 0 0; font-size: 12px; color: #666; opacity: 0.8;">Growth opportunities</p>
                    </div>
                    """, unsafe_allow_html=True)
            
            # Show centered generate button based on current state
            if st.session_state.stress_level is None:
                # Ready to Begin state - show centered button
                st.markdown("""
                <div style="display: flex; justify-content: center; margin: 24px 0;">
                </div>
                """, unsafe_allow_html=True)
                
                # Use custom CSS to center the button
                st.markdown("""
                <style>
                .centered-button > div > div > div > div {
                    display: flex !important;
                    justify-content: center !important;
                }
                </style>
                """, unsafe_allow_html=True)
                
                with st.container():
                    st.markdown('<div class="centered-button">', unsafe_allow_html=True)
                    if st.button("⚡ Generate Stress Data Now", type="primary", key="ready_to_begin_btn"):
                        with st.spinner("Generating your stress data..."):
                            try:
                                update_stress_data()
                                st.success("Stress data generated successfully!")
                                time.sleep(1)
                                st.rerun()
                            except Exception as e:
                                print(f"Error generating stress data: {e}")
                                # Generate demo data
                                if not st.session_state.stress_history:
                                    demo_data = {
                                        'timestamp': datetime.now(),
                                        'stress_level': 7.0,
                                        'heart_rate': 85,
                                        'hrv': 45,
                                        'respiratory_rate': 16,
                                        'sleep_score': 75,
                                        'body_temperature': 98.6,
                                        'source': 'demo'
                                    }
                                    st.session_state.stress_history.append(demo_data)
                                    st.session_state.stress_level = 7.0
                                st.info("Demo stress data is being displayed. Connect a wearable device for real biometric data.")
                                st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)
                    
            elif has_wearable_configured():
                # Has data state - show centered button after wellness metrics
                st.markdown("""
                <style>
                .centered-button-hasdata > div > div > div > div {
                    display: flex !important;
                    justify-content: center !important;
                }
                </style>
                """, unsafe_allow_html=True)
                
                with st.container():
                    st.markdown('<div class="centered-button-hasdata">', unsafe_allow_html=True)
                    if st.button("⚡ Generate Stress Data Now", type="primary", key="has_data_btn"):
                        with st.spinner("Generating your stress data..."):
                            try:
                                update_stress_data()
                                st.success("Stress data generated successfully!")
                                time.sleep(1)
                                st.rerun()
                            except Exception as e:
                                print(f"Error generating stress data: {e}")
                                # Generate demo data instead of showing error
                                if not st.session_state.stress_history:
                                    demo_data = {
                                        'timestamp': datetime.now(),
                                        'stress_level': 7.0,
                                        'heart_rate': 85,
                                        'hrv': 45,
                                        'respiratory_rate': 16,
                                        'sleep_score': 75,
                                        'body_temperature': 98.6,
                                        'source': 'demo'
                                    }
                                    st.session_state.stress_history.append(demo_data)
                                    st.session_state.stress_level = 7.0
                                st.info("Demo stress data is being displayed. Connect a wearable device for real biometric data.")
                                st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)
            
            # 2. Personal Stress Patterns Summary (right after current stress level)
            st.markdown("---")
            st.title("🎯 Your Main Stress Triggers This Week")
            
            try:
                from smart_analysis import load_smart_analysis_cache
                cache = load_smart_analysis_cache()
                cached_stressors = cache.get("stressor_results", {})
                
                if cached_stressors and len(cached_stressors) > 0:
                    # Display top 4 stress patterns
                    sorted_stressors = sorted(cached_stressors.items(), 
                                            key=lambda x: x[1].get("weighted_score", 0), reverse=True)
                    
                    pattern_cols = st.columns(min(4, len(sorted_stressors)))
                    for i, (name, data) in enumerate(sorted_stressors[:4]):
                        with pattern_cols[i]:
                            frequency = data.get('frequency', 1)
                            impact = data.get('impact_score', 0)
                            
                            # Color-code by impact level
                            if impact >= 8:
                                pattern_color = "#e74c3c"  # High impact - red
                            elif impact >= 5:
                                pattern_color = "#f9c74f"  # Medium impact - yellow
                            else:
                                pattern_color = "#27ae60"  # Lower impact - green
                            
                            st.markdown(
                                f"""
                                <div style="background-color: {pattern_color}; padding: 8px; border-radius: 6px; text-align: center; margin-bottom: 8px;">
                                    <h5 style="margin:0; color: white; font-size: 14px;">{name}</h5>
                                    <p style="margin:0; color: white; font-size: 11px;">{frequency} times</p>
                                    <p style="margin:0; color: white; font-size: 10px;">Impact: {impact:.1f}/10</p>
                                </div>
                                """, 
                                unsafe_allow_html=True
                            )
                    
                    # Brief pattern insight
                    top_stressor = sorted_stressors[0] if sorted_stressors else None
                    if top_stressor:
                        top_name, top_data = top_stressor
                        top_frequency = top_data.get('frequency', 1)
                        st.info(f"💡 **Pattern Insight**: {top_name} appears most frequently ({top_frequency} times) in your recent journal entries.")
                else:
                    st.info("📝 Create journal entries to see your personal stress patterns here.")
                    
            except Exception as e:
                st.warning("Stress pattern analysis will appear here once you create journal entries.")
            
            # 3. Quick Recommendations
            st.markdown("---")
            st.title("💡 Suggested Techniques for You")
            
            try:
                current_stress = get_latest_stress_level()
                from self_regulation import get_regulation_strategies
                strategies = get_regulation_strategies(current_stress)
                
                # Show quick recommendations based on stress level
                if current_stress >= 7:
                    recommended_category = "Quick Techniques"
                    rec_text = "High stress detected - try these immediate techniques:"
                elif current_stress >= 5:
                    recommended_category = "Breathing Exercises"
                    rec_text = "Moderate stress - breathing exercises can help:"
                else:
                    recommended_category = "Mindfulness"
                    rec_text = "Good stress level - maintain with mindfulness:"
                
                st.write(rec_text)
                if recommended_category in strategies:
                    for i, technique in enumerate(strategies[recommended_category][:2]):  # Show top 2
                        st.write(f"• {technique}")
                
                st.markdown("[🔆 View All Self-Regulation Tools →](#)", help="Click the Self-Regulation tab for guided techniques")
                
            except Exception as e:
                st.info("Personalized recommendations will appear here based on your stress level.")
            
            # 4. Smart Coaching Insight  
            st.markdown("---")
            
            try:
                from smart_analysis import generate_smart_coaching_question
                current_stress = get_latest_stress_level()
                coaching_insight = generate_smart_coaching_question(
                    current_stress, 
                    st.session_state.get('journal_entries', [])
                )
                
                if coaching_insight.get('type') == 'coaching_question':
                    st.subheader("🤔 Coaching Question for You")
                    st.markdown(f"**{coaching_insight['content']}**")
                    st.caption("Reflect on this question to gain insights into your stress patterns.")
                else:
                    st.subheader("📝 Reflection for Today")
                    st.markdown(f"**{coaching_insight['content']}**")
                    st.caption("Take a moment to reflect on your current experience.")
                    
            except Exception as e:
                # Fallback coaching questions based on stress level
                current_stress = get_latest_stress_level()
                if current_stress >= 7:
                    st.subheader("🤔 Coaching Question for You")
                    st.markdown("**What is one small action you could take right now to support yourself through this stressful moment?**")
                elif current_stress >= 5:
                    st.subheader("📝 Reflection for Today")
                    st.markdown("**What patterns do you notice in your stress levels throughout the day?**")
                else:
                    st.subheader("📝 Reflection for Today")
                    st.markdown("**What strategies are working well for you in managing stress this week?**")
                
                st.caption("AI-powered coaching insights will appear here as you use the journal.")
            
            # 5. Stress Trend Overview
            st.markdown("---")
            st.subheader("📈 Your Stress This Week")
                
            # Mini trend chart or comparison
            if st.session_state.stress_history:
                try:
                    # Get last 7 days of data for mini trend
                    recent_data = st.session_state.stress_history[-7:] if len(st.session_state.stress_history) >= 7 else st.session_state.stress_history
                    if recent_data:
                        stress_levels = [entry.get('stress_level', 5) for entry in recent_data]
                        avg_this_week = sum(stress_levels) / len(stress_levels)
                        
                        # Simple trend indicator
                        if len(stress_levels) >= 2:
                            trend = "📈 Rising" if stress_levels[-1] > stress_levels[0] else "📉 Falling" if stress_levels[-1] < stress_levels[0] else "➡️ Stable"
                        else:
                            trend = "➡️ Stable"
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric("Average This Week", f"{avg_this_week:.1f}/10")
                        with col2:
                            st.metric("Trend", trend)
                except Exception as e:
                    st.info("Stress trend analysis will appear here as you collect more data.")
            else:
                st.info("Start collecting stress data to see your weekly trends here.")
            
            # 6. Detailed Analytics (collapsible section)
            st.markdown("---")
            with st.expander("📊 Historical Data & Charts", expanded=False):
                st.subheader("Detailed Analytics")
                display_dashboard(st.session_state.stress_history, manual_mode=st.session_state.manual_mode)
            
            # Manual entry section moved to bottom
            st.markdown("---")
            manual_entry_container = None
            
            if st.session_state.manual_mode:
                st.subheader("📝 Manual Stress Entry")
                st.write("Enter your current stress level manually:")
                manual_entry_container = st
            else:
                with st.expander("📝 Manual Stress Entry", expanded=not has_wearable_configured()):
                    st.write("Don't have a wearable device? Enter your stress level manually:")
                    manual_entry_container = st
            
            # Manual stress entry form
            if manual_entry_container:
                manual_stress = manual_entry_container.slider("Current stress level (1-10):", 1, 10, 5)
                current_user_time = get_current_time_user_tz()
                manual_date = manual_entry_container.date_input("Date:", current_user_time.date(), format="MM/DD/YYYY")
                manual_time = manual_entry_container.time_input("Time:", current_user_time.time(), step=60)
                # Show the time in 12-hour format for clarity
                manual_entry_container.caption(f"📅 Selected: {format_time_us(manual_time)}")
                
                # Submit button
                if manual_entry_container.button("Save Manual Entry"):
                    # Parse user input with proper timezone handling
                    timestamp = parse_user_datetime_input(manual_date, manual_time)
                    
                    # Estimate heart rate and HRV based on stress level
                    estimated_hr = 65 + (manual_stress * 3)  # Higher stress = higher HR
                    estimated_hrv = 80 - (manual_stress * 5)  # Higher stress = lower HRV
                    
                    # Add manual entry to stress history
                    st.session_state.stress_history.append({
                        'timestamp': datetime_to_iso_string(timestamp),
                        'stress_level': manual_stress,
                        'heart_rate': estimated_hr,
                        'hrv': estimated_hrv,
                        'respiratory_rate': 16,  # Normal resting rate
                        'sleep_score': 85 - (manual_stress * 2),  # Higher stress impacts sleep
                        'body_temperature': 98.6,
                        'source': 'manual'
                    })
                    
                    # Update current stress level
                    st.session_state.stress_level = float(manual_stress)
                    
                    # Log manual stress entry for analytics
                    analytics.log_feature_usage("manual_stress_entry")
                    st.session_state.last_refresh = get_current_time_user_tz()
                    
                    manual_entry_container.success(f"Manual stress entry saved: {manual_stress}/10")
                    time.sleep(1)
                    st.rerun()


    with tab2:
        st.title("🔆 Self-Regulation Tools")
        analytics.log_feature_usage("self_regulation")
        
        # Get current stress level for recommendations
        current_stress = get_latest_stress_level()
        
        # Get regulation strategies and display interface
        from self_regulation import get_regulation_strategies
        strategies = get_regulation_strategies(current_stress)
        
        # Create category selection
        categories = list(strategies.keys())
        selected_category = st.selectbox("Choose a technique category:", categories)
        
        if selected_category and selected_category in strategies:
            # Show strategies in selected category
            category_strategies = strategies[selected_category]
            # category_strategies is already a list of strategy names (strings)
            selected_strategy = st.selectbox("Choose a specific technique:", category_strategies)
            
            if selected_strategy:
                # Log technique selection for analytics
                analytics.log_technique_usage(
                    technique_name=selected_strategy,
                    category=selected_category,
                    stress_before=current_stress,
                    context="app_usage"
                )
                
                # Import and display the regulation tool with proper arguments
                from self_regulation import display_regulation_tool
                display_regulation_tool(selected_category, selected_strategy)

    with tab3:
        analytics.log_feature_usage("journal")
        current_stress = get_latest_stress_level()
        display_journal(current_stress)

    with tab4:
        analytics.log_feature_usage("insights")
        # Insights tab with two focused sections
        insight_tab1, insight_tab2 = st.tabs(["🎯 Personalized Teacher Insights", "📅 Schedule Analysis"])
        
        with insight_tab1:
            try:
                from stressor_insights import display_stressor_insights
                display_stressor_insights(st.session_state.stress_history, st.session_state.get('journal_entries', []))
            except Exception as e:
                st.warning(f"Error displaying teacher insights: {str(e)}")
        
        with insight_tab2:
            try:
                # Check if user has calendar connected
                from calendar_integration import CalendarIntegration
                calendar_integration = CalendarIntegration()
                calendar_data = calendar_integration.load_calendar_data()
                
                if calendar_data.get('events'):
                    # Display correlation analysis
                    display_stress_schedule_correlation(st.session_state.stress_history)
                else:
                    st.info("📅 Schedule Analysis")
                    st.write("Connect your calendar to see how your teaching schedule correlates with stress patterns.")
                    
                    # Option to run AI analysis
                    st.warning("⚙️ No calendar connected. Go to Settings → Calendar Integration to connect your calendar first.")
                    
                    if st.button("🔍 View Stress Analysis Summary", key="view_analysis_summary"):
                        try:
                            # Load cached analysis results
                            from smart_analysis import load_smart_analysis_cache
                            cache = load_smart_analysis_cache()
                            cached_stressors = cache.get("stressor_results", {})
                            
                            if cached_stressors:
                                st.success(f"Analysis Summary: {len(cached_stressors)} stress patterns identified")
                                
                                # Display summary of patterns
                                st.write("**Your Main Stress Patterns:**")
                                sorted_stressors = sorted(cached_stressors.items(), 
                                                        key=lambda x: x[1].get("weighted_score", 0), reverse=True)
                                
                                for name, data in sorted_stressors[:4]:  # Show top 4
                                    frequency = data.get('frequency', 1)
                                    impact = data.get('impact_score', 0)
                                    st.write(f"• **{name}** - {frequency} occurrences (Impact: {impact:.1f}/10)")
                                
                                st.info("💡 See detailed insights and coaching questions in the 'Insights' tab")
                            else:
                                st.info("No stress patterns cached yet. Create journal entries and run analysis in the Insights tab.")
                        except Exception as e:
                            st.error(f"Error loading analysis: {str(e)}")
                    

                        
            except Exception as e:
                st.error(f"Calendar integration error: {str(e)}")
            
            # Fallback display for schedule analysis
            try:
                display_stress_schedule_correlation(st.session_state.stress_history)
            except Exception as e:
                st.warning(f"Error displaying schedule analysis: {str(e)}")

    with tab5:
        st.title("⚙️ Settings")
        analytics.log_feature_usage("settings")
        
        # Settings tabs for different categories
        settings_tab1, settings_tab2, settings_tab3, settings_tab4, settings_tab5 = st.tabs(["🔔 Notifications", "🔑 API Keys", "👤 Personal Info", "🤖 AI Analysis", "🔐 Replit Auth"])
        
        with settings_tab1:
            st.subheader("Notification Settings")
            
            # Notification preferences
            notifications_enabled = st.checkbox(
                "Enable high stress notifications", 
                value=st.session_state.user_preferences.get('notifications_enabled', True)
            )
            
            stress_threshold = st.slider(
                "High stress threshold (1-10):", 
                1, 10, 
                st.session_state.user_preferences.get('stress_threshold', 7)
            )
            
            # Save notification preferences
            if st.button("Save Notification Settings"):
                st.session_state.user_preferences['notifications_enabled'] = notifications_enabled
                st.session_state.user_preferences['stress_threshold'] = stress_threshold
                save_user_preferences(st.session_state.user_preferences)
                st.success("Notification settings saved!")
        
        with settings_tab2:
            st.subheader("API Configuration")
            
            # Check if OpenAI key is available
            try:
                from ai_analysis import initialize_openai_client
                openai_client = initialize_openai_client()
                if openai_client:
                    st.success("✅ OpenAI API key configured")
                else:
                    st.warning("OpenAI API key is not configured. Journal analysis will not work correctly.")
            except Exception as e:
                st.warning("OpenAI API key is not configured. Journal analysis will not work correctly.")
            
            # Device connection status
            if st.session_state.user_token:
                st.success("✅ OURA Ring connected")
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Disconnect OURA Ring"):
                        st.session_state.user_token = None
                        st.session_state.notification_active = False
                        
                        # Remove saved token file if it exists
                        if os.path.exists(".api_token.json"):
                            os.remove(".api_token.json")
                        
                        st.success("OURA Ring disconnected")
                        st.rerun()
                
                with col2:
                    if st.button("Switch Device"):
                        st.session_state.show_device_options = True
                
                # Show device options if requested
                if st.session_state.get('show_device_options', False):
                    st.markdown("---")
                    st.write("**Switch to a different device or entry method:**")
                    
                    device_col1, device_col2, device_col3 = st.columns(3)
                    
                    with device_col1:
                        st.markdown("### 📱 Apple Health")
                        st.write("Heart rate, activity, and wellness data from Apple Watch and iPhone.")
                        if st.button("Switch to Apple Health", key="switch_apple"):
                            st.info("Apple Health integration coming soon! Disconnect OURA first, then use Manual Entry.")
                    
                    with device_col2:
                        st.markdown("### 📝 Manual Entry")
                        st.write("No wearable? Enter stress levels manually throughout your day.")
                        if st.button("Switch to Manual Entry", key="switch_manual"):
                            st.session_state.user_token = None
                            st.session_state.manual_mode = True
                            if os.path.exists(".api_token.json"):
                                os.remove(".api_token.json")
                            st.success("Switched to manual entry mode!")
                            st.rerun()
                    
                    with device_col3:
                        st.markdown("### 📊 Other Devices")
                        st.write("Fitbit, WHOOP, Garmin, etc.")
                        if st.button("View Other Options", key="view_other"):
                            st.info("Additional integrations in development. Use Manual Entry for now.")
                    
                    if st.button("Cancel", key="cancel_switch"):
                        st.session_state.show_device_options = False
                        st.rerun()
            elif st.session_state.manual_mode:
                st.info("📝 Manual entry mode enabled")
                if st.button("Switch to Device Mode"):
                    st.session_state.manual_mode = False
                    st.rerun()
            else:
                st.info("No device connected")
                
                # Device connection options
                st.write("**Choose your wearable device or entry method:**")
                
                device_col1, device_col2, device_col3 = st.columns(3)
                
                with device_col1:
                    st.markdown("### 💍 OURA Ring")
                    st.write("Full biometric tracking with heart rate, HRV, temperature, and sleep data.")
                    if st.button("Connect OURA Ring", type="primary", key="connect_oura"):
                        st.session_state.show_oura_setup = True
                
                with device_col2:
                    st.markdown("### 📱 Apple Health")
                    st.write("Heart rate, activity, and wellness data from Apple Watch and iPhone.")
                    if st.button("Connect Apple Health", key="connect_apple"):
                        st.info("Apple Health integration coming soon! Use Manual Entry for now.")
                
                with device_col3:
                    st.markdown("### 📝 Manual Entry")
                    st.write("No wearable? Enter stress levels manually throughout your day.")
                    if st.button("Use Manual Entry", key="manual_mode"):
                        st.session_state.manual_mode = True
                        st.success("Manual entry mode enabled!")
                        st.rerun()
                
                # Additional wearable options
                device_col4, device_col5, device_col6 = st.columns(3)
                
                with device_col4:
                    st.markdown("### 📊 Fitbit")
                    st.write("Heart rate and activity tracking from Fitbit devices.")
                    if st.button("Connect Fitbit", key="connect_fitbit"):
                        st.info("Fitbit integration in development. Use Manual Entry for now.")
                
                with device_col5:
                    st.markdown("### 💪 WHOOP")
                    st.write("Advanced recovery and strain metrics for comprehensive wellness tracking.")
                    if st.button("Connect WHOOP", key="connect_whoop"):
                        st.info("WHOOP integration in development. Use Manual Entry for now.")
                
                with device_col6:
                    st.markdown("### ⌚ Other Devices")
                    st.write("More integrations planned based on user feedback.")
                    st.write("*Garmin, Polar, Samsung Health*")
                
                # OURA Ring setup form (shown when button clicked)
                if st.session_state.get('show_oura_setup', False):
                    st.markdown("---")
                    st.subheader("🔗 OURA Ring Setup")
                    with st.form("oura_setup_form"):
                        st.write("Get your API token from: https://cloud.ouraring.com/personal-access-tokens")
                        user_token = st.text_input("Enter your OURA Ring API token:", type="password")
                        submit_oura = st.form_submit_button("Connect OURA Ring")
                        
                        if submit_oura and user_token:
                            oura_api = OuraAPI(user_token)
                            try:
                                if oura_api.test_connection():
                                    st.session_state.user_token = user_token
                                    save_api_token(user_token)
                                    st.success("Successfully connected to OURA Ring!")
                                    
                                    # Start notification thread
                                    if not st.session_state.notification_active:
                                        st.session_state.notification_active = True
                                        notification_thread = threading.Thread(target=background_check)
                                        notification_thread.daemon = True
                                        notification_thread.start()
                                        st.session_state.notification_thread = notification_thread
                                    
                                    st.session_state.show_oura_setup = False
                                    st.rerun()
                                else:
                                    st.error("Failed to connect. Please check your token.")
                            except Exception as e:
                                st.error(f"Error connecting to OURA Ring: {str(e)}")
                        elif submit_oura and not user_token:
                            st.warning("Please enter your OURA Ring API token.")
            
            # Calendar Integration Settings
            st.subheader("📅 Calendar Integration")
            try:
                st.session_state.calendar_context = "settings"
                display_calendar_integration()
            except Exception as e:
                st.error(f"Calendar integration error: {str(e)}")
        
        with settings_tab3:
            st.subheader("Personal Information")
            
            # Personal info
            name = st.text_input(
                "Name:", 
                value=st.session_state.user_preferences.get('name', '')
            )
            
            school = st.text_input(
                "School/Organization:", 
                value=st.session_state.user_preferences.get('school', '')
            )
            
            grade_level = st.text_input(
                "Grade Level/Subject:", 
                value=st.session_state.user_preferences.get('grade_level', '')
            )
            
            # Manual Schedule Entry
            st.markdown("---")
            st.subheader("📅 Teaching Schedule")
            st.write("Enter your weekly teaching schedule for stress correlation analysis:")
            
            # Initialize schedule in session state if not exists
            if 'manual_schedule' not in st.session_state:
                st.session_state.manual_schedule = st.session_state.user_preferences.get('manual_schedule', [])
            
            # Display existing schedule entries
            if st.session_state.manual_schedule:
                st.write("**Current Schedule:**")
                for i, entry in enumerate(st.session_state.manual_schedule):
                    col1, col2, col3, col4, col5 = st.columns([2, 2, 3, 2, 1])
                    with col1:
                        st.write(entry['day'])
                    with col2:
                        st.write(f"{entry['start_time']} - {entry['end_time']}")
                    with col3:
                        st.write(entry['title'])
                    with col4:
                        st.write(entry['category'].title())
                    with col5:
                        if st.button("🗑️", key=f"delete_schedule_{i}"):
                            st.session_state.manual_schedule.pop(i)
                            st.rerun()
            
            # Add new schedule entry
            with st.expander("➕ Add Schedule Entry"):
                title = st.text_input("Class/Activity:", placeholder="e.g., AP Biology - Period 1")
                
                col1, col2 = st.columns(2)
                with col1:
                    start_time = st.time_input("Start Time:", value=datetime.strptime("08:00", "%H:%M").time())
                    category = st.selectbox("Category:", 
                        ["teaching", "planning", "meetings", "personal", "other"])
                with col2:
                    end_time = st.time_input("End Time:", value=datetime.strptime("09:30", "%H:%M").time())
                
                # Day selection with bulk options
                st.write("**Select Days:**")
                
                # Initialize day selection state if not exists
                if 'schedule_selected_days' not in st.session_state:
                    st.session_state.schedule_selected_days = []
                
                day_col1, day_col2, day_col3 = st.columns([3, 2, 2])
                
                with day_col2:
                    if st.button("Select Weekdays", key="select_weekdays"):
                        st.session_state.schedule_selected_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
                        st.rerun()
                
                with day_col3:
                    if st.button("Clear All", key="clear_days"):
                        st.session_state.schedule_selected_days = []
                        st.rerun()
                
                with day_col1:
                    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
                    
                    # Create checkboxes for each day
                    col_left, col_right = st.columns(2)
                    for i, day in enumerate(days):
                        if i % 2 == 0:
                            with col_left:
                                is_selected = st.checkbox(
                                    day, 
                                    value=day in st.session_state.schedule_selected_days,
                                    key=f"day_{day}"
                                )
                        else:
                            with col_right:
                                is_selected = st.checkbox(
                                    day, 
                                    value=day in st.session_state.schedule_selected_days,
                                    key=f"day_{day}"
                                )
                        
                        # Update the selected days list based on checkbox state
                        if is_selected and day not in st.session_state.schedule_selected_days:
                            st.session_state.schedule_selected_days.append(day)
                        elif not is_selected and day in st.session_state.schedule_selected_days:
                            st.session_state.schedule_selected_days.remove(day)
                
                selected_days = st.session_state.schedule_selected_days
                
                # Preview
                if selected_days and title:
                    st.info(f"This will create {len(selected_days)} entries: {', '.join(selected_days)}")
                
                if st.button("Add to Schedule", key="add_schedule_entry"):
                    if title and selected_days:
                        entries_added = 0
                        for day in selected_days:
                            # Check for duplicates
                            duplicate = any(
                                entry['day'] == day and 
                                entry['start_time'] == start_time.strftime("%H:%M") and 
                                entry['title'] == title 
                                for entry in st.session_state.manual_schedule
                            )
                            
                            if not duplicate:
                                new_entry = {
                                    'day': day,
                                    'start_time': start_time.strftime("%H:%M"),
                                    'end_time': end_time.strftime("%H:%M"),
                                    'title': title,
                                    'category': category
                                }
                                st.session_state.manual_schedule.append(new_entry)
                                entries_added += 1
                        
                        if entries_added > 0:
                            st.success(f"Added {entries_added} schedule entries for {title}")
                            # Clear selected days
                            st.session_state.schedule_selected_days = []
                            st.rerun()
                        else:
                            st.warning("All selected entries already exist in your schedule")
                    elif not title:
                        st.warning("Please enter a class/activity name")
                    elif not selected_days:
                        st.warning("Please select at least one day")
            
            # Save personal info and schedule
            if st.button("Save Personal Information & Schedule"):
                st.session_state.user_preferences['name'] = name
                st.session_state.user_preferences['school'] = school
                st.session_state.user_preferences['grade_level'] = grade_level
                st.session_state.user_preferences['manual_schedule'] = st.session_state.manual_schedule
                
                save_user_preferences(st.session_state.user_preferences)
                st.success("Personal information and schedule saved!")
        
        with settings_tab4:
            st.subheader("🔍 Smart Analysis Settings")
            
            try:
                from ai_analysis import load_analysis_state, save_analysis_state, toggle_scheduled_analysis
                
                # Load current analysis state
                analysis_state = load_analysis_state()
                
                # Show last analysis time
                last_analysis = analysis_state.get("last_analysis")
                if last_analysis:
                    last_analysis_time = datetime.fromisoformat(last_analysis)
                    st.info(f"Last AI analysis ran on: {last_analysis_time.strftime('%Y-%m-%d %H:%M')}")
                
                # Run smart analysis now button (quota-safe)
                if st.button("🔍 Run Smart Analysis Now", key="run_smart_analysis_settings"):
                    try:
                        from smart_analysis import smart_journal_analysis
                        with st.spinner("Running smart analysis..."):
                            result = smart_journal_analysis(st.session_state.journal_entries)
                            if result.get('stressors'):
                                st.success(f"✅ Smart analysis completed! Found {len(result['stressors'])} stress patterns.")
                                
                                # Display the patterns found
                                st.write("**Stress Patterns Identified:**")
                                for stressor in result['stressors'][:6]:  # Show top 6
                                    impact = stressor.get('impact_score', stressor.get('weighted_score', 0))
                                    frequency = stressor.get('frequency', 1)
                                    st.write(f"• **{stressor['name']}** - Mentioned {frequency} times (Impact: {impact:.1f}/10)")
                                
                                st.info("💡 View detailed analysis and coaching insights in the 'Insights' tab")
                            else:
                                st.info("Smart analysis completed - using efficient keyword-based analysis.")
                    except Exception as e:
                        st.error(f"Error running analysis: {str(e)}")
            except Exception as e:
                st.error(f"AI analysis features not available: {str(e)}")
            
            # Historical data management
            st.subheader("📊 Historical Data")
            
            if st.button("📥 Load Historical OURA Data"):
                try:
                    if st.session_state.user_token:
                        with st.spinner("Loading historical data..."):
                            oura_api = OuraAPI(st.session_state.user_token)
                            historical_data = oura_api.get_historical_data(days=365)  # Last year
                            
                            if historical_data:
                                st.session_state.historical_data = historical_data
                                st.success(f"✅ Loaded {len(historical_data)} historical records")
                                
                                # Process the data into stress history format
                                for data_point in historical_data:
                                    if data_point not in st.session_state.stress_history:  # Avoid duplicates
                                        st.session_state.stress_history.append(data_point)
                                        
                                st.rerun()
                            else:
                                st.warning("No historical data was found. Please check your OURA Ring connection.")
                    else:
                        st.error("Please connect your OURA Ring first.")
                except Exception as e:
                    st.error(f"Error retrieving historical data: {str(e)}")
        
        with settings_tab5:
            # Replit Authentication Settings
            replit_auth_settings.display_admin_settings(replit_username)

    # Only show UI Preview tab content in development environment
    if show_ui_preview and 'tab_mockup' in locals():
        with tab_mockup:
            # Show enhanced mockups with user feedback incorporated
            mockup_option = st.selectbox("Choose mockup to view:", 
                                       ["OURA + Apple Watch Design", "Final Implementation Ready", "Enhanced Options (5 stressors)", "Original Comparison"])
            
            if mockup_option == "OURA + Apple Watch Design":
                from ui_oura_apple_design import show_oura_apple_design, show_comparison_with_current
                show_oura_apple_design()
                st.markdown("---")
                show_comparison_with_current()
            elif mockup_option == "Enhanced Options (5 stressors)":
                from ui_mockups_enhanced import show_enhanced_mockups
                show_enhanced_mockups()
            elif mockup_option == "Final Implementation Ready":
                from ui_final_adjustments import show_final_design_adjustments
                show_final_design_adjustments()
            else:
                from ui_mockups_preview import show_current_vs_new_design
                show_current_vs_new_design()

if __name__ == "__main__":
    main()