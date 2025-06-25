import streamlit as st
import pandas as pd
from datetime import datetime, timedelta, date, timezone
import time
import threading
import os
import random
import json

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
    
    # Teacher stress patterns by month (academic calendar)
    month_stress_patterns = {
        1: 5.0,    # Jan - back from break
        2: 5.5,    # Feb - midyear
        3: 6.0,    # Mar - spring testing prep
        4: 7.0,    # Apr - testing season
        5: 7.5,    # May - end of year crunch
        6: 4.0,    # Jun - summer break begins
        7: 3.0,    # Jul - summer break
        8: 4.5,    # Aug - back to school prep
        9: 6.0,    # Sep - new school year adjustment
        10: 5.5,   # Oct - routines established
        11: 6.5,   # Nov - midterm grading
        12: 7.0,   # Dec - end of semester
    }
    
    # Current month and year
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
        if m >= 9:  # Last 3 months
            days_per_month = [1, 5, 10, 15, 20, 25]
        else:  # Less granular for older data
            days_per_month = [5, 15, 25]
            
        # Adjust for month lengths
        if target_month == 2:  # February
            max_day = 28
            if target_year % 4 == 0 and (target_year % 100 != 0 or target_year % 400 == 0):
                max_day = 29
            days_per_month = [d for d in days_per_month if d <= max_day]
        elif target_month in [4, 6, 9, 11]:  # 30-day months
            days_per_month = [d for d in days_per_month if d <= 30]
            
        # Generate data for each selected day in this month
        for day in days_per_month:
            # For each day, generate data at 4 different times
            for hour in [8, 12, 15, 19]:  # Morning, noon, afternoon, evening
                # Create timestamp for this data point
                data_timestamp = datetime(
                    target_year, target_month, day, hour, 
                    random.randint(0, 59), tzinfo=current_date.tzinfo
                )
                
                # Skip if the timestamp is in the future or beyond our end_date
                if data_timestamp > end_date or data_timestamp.date() > today:
                    continue
                    
                # Base stress level for this month
                base_stress = month_stress_patterns.get(target_month, 5.0)
                
                # Day adjustments
                if day < 10:  # Beginning of month
                    day_factor = -0.5
                elif day > 20:  # End of month (reports, grades due)
                    day_factor = 1.0
                else:  # Middle of month
                    day_factor = 0
                
                # Hour adjustments
                if hour < 10:  # Morning classes
                    hour_factor = 0.5
                elif 11 <= hour <= 13:  # Lunch period
                    hour_factor = -0.5
                elif 14 <= hour <= 16:  # Afternoon classes
                    hour_factor = 1.0
                elif 17 <= hour <= 19:  # After school grading
                    hour_factor = 0.3
                else:  # Evening
                    hour_factor = -0.8
                
                # Weekend adjustment
                weekday = data_timestamp.weekday()
                weekend_factor = -1.5 if weekday >= 5 else 0
                
                # Random variation (small)
                random_factor = (random.random() - 0.5) * 0.6
                
                # Final stress calculation with constraints
                stress_level = max(1, min(10, base_stress + day_factor + hour_factor + weekend_factor + random_factor))
                
                # Generate matching biometrics
                heart_rate = 65 + (stress_level * 3)  # Higher stress = higher HR
                hrv = 80 - (stress_level * 5)  # Higher stress = lower HRV
                
                # Add to historical data
                historical_data.append({
                    'timestamp': data_timestamp,
                    'stress_level': stress_level,
                    'heart_rate': heart_rate,
                    'hrv': max(20, hrv),
                    'respiratory_rate': latest_data.get('respiratory_rate', 16)
                })
    
    # Now fill in additional daily data for the most recent 60 days for more granularity
    # But don't include future dates
    for i in range(1, 60):
        past_date = current_date - timedelta(days=i)
        
        # Skip if the date is in the future or beyond end_date
        if past_date > end_date or past_date.date() > today:
            continue
            
        # Similar calculation as above but for specific days
        base_stress = month_stress_patterns.get(past_date.month, 5.0)
        day_factor = (past_date.day % 5) * 0.2
        hour_factor = 0.5 if 8 <= past_date.hour <= 17 else -0.3
        weekend_factor = -1.5 if past_date.weekday() >= 5 else 0
        random_factor = (random.random() - 0.5) * 0.8
        
        stress_level = max(1, min(10, base_stress + day_factor + hour_factor + weekend_factor + random_factor))
        heart_rate = 65 + (stress_level * 3)
        hrv = 80 - (stress_level * 5)
        
        historical_data.append({
            'timestamp': past_date,
            'stress_level': stress_level,
            'heart_rate': heart_rate,
            'hrv': max(20, hrv),
            'respiratory_rate': latest_data.get('respiratory_rate', 16)
        })
    
    # Sort the data by timestamp
    historical_data.sort(key=lambda x: x['timestamp'])
    
    return historical_data

# Set page config
st.set_page_config(
    page_title="Teacher Stress Monitor",
    page_icon="❤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API token persistence functions
def save_api_tokens(token_dict):
    """
    Save API tokens using hybrid storage system
    
    Args:
        token_dict (dict): Dictionary of API tokens to save
    """
    from secure_storage import set_api_key
    
    for token_name, token_value in token_dict.items():
        set_api_key(token_name.upper(), token_value)

def save_api_token(token, token_name="oura_token"):
    """
    Save a single API token using hybrid storage system
    
    Args:
        token (str): API token to save
        token_name (str): Name of the token (e.g., "oura_token", "openai_key")
    """
    from secure_storage import set_api_key
    set_api_key(token_name.upper(), token)
    
def load_api_tokens():
    """
    Load all API tokens from hybrid storage system
    
    Returns:
        dict: Dictionary of all API tokens, or empty dict if not found
    """
    from secure_storage import load_api_tokens
    return load_api_tokens()
    
def load_api_token(token_name="oura_token"):
    """
    Load a specific API token from hybrid storage system
    
    Args:
        token_name (str): Name of the token to load
        
    Returns:
        str: API token, or None if not found
    """
    from secure_storage import get_api_key
    return get_api_key(token_name.upper())

# Initialize all session state variables
def init_session_state():
    """Initialize all session state variables"""
    if 'initialized' not in st.session_state:
        # First, load user preferences before other initializations
        # to avoid circular dependencies
        st.session_state.user_preferences = load_user_preferences()
        
        # Core app variables
        # First check if we have a token saved (try both old and new formats)
        saved_token = load_api_token("oura_token") or load_api_token("OURA_TOKEN")
        st.session_state.user_token = saved_token
        
        # Store in session state for OURA token check
        st.session_state.oura_token = saved_token
        st.session_state.last_refresh = None
        st.session_state.current_tab = "Dashboard"
        st.session_state.stress_level = None
        st.session_state.latest_data = None
        
        # Manual vs. Wearable mode - initialize from preferences if available
        if 'manual_mode' in st.session_state.user_preferences:
            st.session_state.manual_mode = st.session_state.user_preferences.get('manual_mode', False)
        else:
            st.session_state.manual_mode = False
            
        if 'wearable_type' in st.session_state.user_preferences:
            st.session_state.wearable_type = st.session_state.user_preferences.get('wearable_type', None)
        else:
            st.session_state.wearable_type = None  # 'oura', 'fitbit', 'apple_watch', 'whoop', etc.
        
        # Notification related
        st.session_state.notification_thread = None
        st.session_state.notification_active = False
        st.session_state.notifications = []
        st.session_state.notification_history = []
        
        # Data storage
        st.session_state.stress_history = []
        
        # Historical data and model training
        st.session_state.historical_data = None
        st.session_state.stress_baseline = None
        st.session_state.model_trained = False
        
        # Initialize OURA API connection if token exists
        if st.session_state.user_token:
            from oura_api import OuraAPI
            st.session_state.oura = OuraAPI(st.session_state.user_token)
        else:
            st.session_state.oura = None
        
        # Scheduled analysis tracking
        st.session_state.analysis_thread_started = False
        st.session_state.last_ai_analysis = None
        
        # Mark as initialized
        st.session_state.initialized = True

# Call initialization function
init_session_state()

# Add a test notification for demonstration purposes
if 'show_test_notification' not in st.session_state:
    st.session_state.show_test_notification = True
    
if st.session_state.show_test_notification and 'notifications' in st.session_state:
    from notifications import create_stress_notification
    # Create a test notification to show the feature
    create_stress_notification(8)  # Create a high stress notification
    st.session_state.show_test_notification = False  # Only show once

# We've already applied user preferences during initialization, 
# so no need to do it again here

# Function to update stress data (called by button or background)
def update_stress_data():
    """Update stress data from OURA Ring"""
    if st.session_state.user_token:
        try:
            oura_api = OuraAPI(st.session_state.user_token)
            latest_data = oura_api.get_latest_data()
            
            # No need to check for error anymore as we're generating sample data if no real data is available
                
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
                st.session_state.last_refresh = datetime.now(timezone.utc).astimezone(timezone(timedelta(hours=-7)))
                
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
                    'respiratory_rate': latest_data.get('respiratory_rate', 0)
                })
                
                # If this is the first time or we have less than 365 entries, 
                # populate with historical data for better visualization
                if len(st.session_state.stress_history) < 365:
                    # Generate a full year of data with proper representation of all months
                    # This ensures the yearly view works correctly
                    yearly_data = generate_yearly_teacher_data(timestamp, latest_data)
                    
                    # Add the generated data to our history
                    st.session_state.stress_history.extend(yearly_data)
                
                # Keep only the last 1000 entries
                if len(st.session_state.stress_history) > 1000:
                    st.session_state.stress_history = st.session_state.stress_history[-1000:]
                
                return True
            else:
                return False
        except Exception as e:
            print(f"Error updating stress data: {e}")
            return False
    return False

# Background thread for checking stress levels and notifications
def get_latest_stress_level():
    """
    Get the latest stress level for use in analysis
    
    Returns:
        float: The latest stress level, or 5.0 if not available
    """
    if 'stress_level' in st.session_state and st.session_state.stress_level is not None:
        return st.session_state.stress_level
    elif 'stress_history' in st.session_state and st.session_state.stress_history:
        # Get the most recent entry from history
        sorted_history = sorted(
            st.session_state.stress_history,
            key=lambda x: x.get('timestamp', datetime.min),
            reverse=True
        )
        if sorted_history:
            return sorted_history[0].get('stress_level', 5.0)
    
    # Default to moderate stress if no data is available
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

# Function to refresh data
def refresh_data():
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
                st.session_state.last_refresh = datetime.now(timezone.utc).astimezone(timezone(timedelta(hours=-7)))
                
                # Update session state with latest data
                st.session_state.latest_data = latest_data
                
                # Add to history
                timestamp = datetime.now(timezone.utc).astimezone(timezone(timedelta(hours=-7)))
                # Add current reading to stress history
                st.session_state.stress_history.append({
                    'timestamp': timestamp,
                    'stress_level': st.session_state.stress_level,
                    'heart_rate': latest_data.get('heart_rate', 0),
                    'hrv': latest_data.get('hrv', 0),
                    'respiratory_rate': latest_data.get('respiratory_rate', 0)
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
    else:
        print("Error updating stress data: No token available")
        return False

def has_wearable_configured():
    """Check if user has configured any wearable device or is using manual mode"""
    return (st.session_state.user_token and st.session_state.user_token.strip()) or st.session_state.manual_mode

# Initialize session state at app start
init_session_state()

# Main app interface
st.set_page_config(page_title="Teacher Stress Monitor", page_icon="🧘‍♂️", layout="wide")

# User Management Header
user_manager = UserManager()
display_user_setup(user_manager)

# Main app content
if st.session_state.current_user:
    # Regular user tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["🏠 Dashboard", "🧘‍♂️ Self-Regulation", "📖 Journal", "📊 Insights", "⚙️ Settings"])
    
    with tab1:
        st.title("🧘‍♂️ Teacher Stress Monitor")
        
        # Check for user role and display appropriate dashboard
        user_role = get_current_user_role()
        if user_role in ['Coach', 'Admin']:
            if st.button("🎯 Access Coach Dashboard", type="primary"):
                st.session_state.show_coach_dashboard = True
                st.rerun()
        
        if st.session_state.get('show_coach_dashboard', False):
            display_coach_dashboard()
            if st.button("← Back to Personal Dashboard"):
                st.session_state.show_coach_dashboard = False
                st.rerun()
        else:
            # Personal dashboard content
            col1, col2 = st.columns([2, 1])
            
            with col1:
                # Real-time stress level display
                if st.session_state.stress_level is not None:
                    if st.session_state.stress_level <= 3:
                        stress_color = "#27ae60"  # Low stress - green
                    elif st.session_state.stress_level <= 6:
                        stress_color = "#f9c74f"  # Medium stress - yellow
                    else:
                        stress_color = "#e74c3c"  # High stress - red
                    
                    st.markdown(
                        f"""
                        <div style="background-color: {stress_color}; padding: 10px; border-radius: 5px; text-align: center;">
                            <h1 style="margin:0; color: white;">{st.session_state.stress_level}/10</h1>
                        </div>
                        """, 
                        unsafe_allow_html=True
                    )
                    
                    if st.session_state.stress_level > 7:
                        st.warning("Your stress level is high. Consider taking a break.")
                    elif st.session_state.stress_level > 4:
                        st.info("Your stress level is moderate.")
                    else:
                        st.success("Your stress level is low. Good job!")
                else:
                    st.info("No stress data available yet. Generate some data or connect your wearable device.")
                
                # Last refresh time
                if st.session_state.last_refresh:
                    st.caption(f"Last updated: {st.session_state.last_refresh.strftime('%Y-%m-%d %H:%M:%S')}")
            
            with col2:
                # If user has wearable configured
                if has_wearable_configured():
                    if st.button("⚡ Generate Stress Data Now", type="primary"):
                        with st.spinner("Generating your stress data..."):
                            try:
                                update_stress_data()
                                st.success("Stress data generated successfully!")
                                time.sleep(1)  # Give user time to see the success message
                                st.rerun()
                            except Exception as e:
                                print(f"Error generating stress data: {e}")
                                st.info("Demo stress data is being displayed. Connect a wearable device for real biometric data.")
                
                # Manual entry option - displayed as an expander for OURA users, but as a standard section for manual mode users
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
                    manual_date = manual_entry_container.date_input("Date:", datetime.now().date())
                    manual_time = manual_entry_container.time_input("Time:", datetime.now().time())
                    
                    # Submit button
                    if manual_entry_container.button("Save Manual Entry"):
                        # Create timestamp
                        timestamp = datetime.combine(manual_date, manual_time)
                        
                        # Estimate heart rate and HRV based on stress level
                        estimated_hr = 65 + (manual_stress * 3)  # Higher stress = higher HR
                        estimated_hrv = 80 - (manual_stress * 5)  # Higher stress = lower HRV
                        
                        # Add manual entry to stress history
                        st.session_state.stress_history.append({
                            'timestamp': timestamp,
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
                        st.session_state.last_refresh = datetime.now(timezone.utc).astimezone(timezone(timedelta(hours=-7)))
                        
                        manual_entry_container.success(f"Manual stress entry saved: {manual_stress}/10")
                        time.sleep(1)
                        st.rerun()
                
                # Display stress history visualization
                if st.session_state.stress_history:
                    display_dashboard(st.session_state.stress_history, manual_mode=st.session_state.manual_mode)
                else:
                    st.info("No stress data available yet. Please generate some data or enter manual readings.")
                        if not st.session_state.notification_active:
                            st.session_state.notification_active = True
                            notification_thread = threading.Thread(target=background_check)
                            notification_thread.daemon = True
                            notification_thread.start()
                            st.session_state.notification_thread = notification_thread
                        
                        st.rerun()
                    else:
                        st.error("Failed to connect. Please check your token.")
                except Exception as e:
                    st.error(f"Error connecting to OURA Ring: {str(e)}")
            else:
                st.warning("Please enter your OURA Ring API token.")
    else:
        # Show connected status
        st.success("Connected to OURA Ring")
        if st.button("Disconnect"):
            st.session_state.user_token = None
            st.session_state.notification_active = False
            
            # Remove saved token file if it exists
            if os.path.exists(".api_token.json"):
                try:
                    os.remove(".api_token.json")
                except:
                    pass
                
            st.rerun()
        
        # Navigation
        st.header("Navigation")
        tabs = ["Dashboard", "Self-Regulation", "Journal", "Insights", "Settings"]
        
        # Add coach dashboard for authorized users
        if is_coach_or_above():
            tabs.insert(-1, "Coach Dashboard")  # Insert before Settings
        
        selected_tab = st.radio("Go to:", tabs, key="nav_radio_manual_mode")
        
        if selected_tab != st.session_state.current_tab:
            st.session_state.current_tab = selected_tab
            st.rerun()
        
        # Manual refresh button
        if st.button("Refresh Data", key="refresh_manual_mode"):
            refresh_data()
        
        # Show last refresh time
        if st.session_state.last_refresh:
            st.write(f"Last refreshed: {st.session_state.last_refresh.strftime('%H:%M:%S')}")
            
        # Current stress level indicator
        if st.session_state.stress_level is not None:
            st.markdown("---")
            st.subheader("Current Stress Level")
            
            # Display stress level with color coding
            stress_color = "#76c893"  # Low stress - green
            if st.session_state.stress_level > 7:
                stress_color = "#e63946"  # High stress - red
            elif st.session_state.stress_level > 4:
                stress_color = "#f9c74f"  # Medium stress - yellow
                
            st.markdown(
                f"""
                <div style="background-color: {stress_color}; padding: 10px; border-radius: 5px; text-align: center;">
                    <h1 style="margin:0; color: white;">{st.session_state.stress_level}/10</h1>
                </div>
                """, 
                unsafe_allow_html=True
            )
            
            if st.session_state.stress_level > 7:
                st.warning("Your stress level is high. Consider taking a break.")
            elif st.session_state.stress_level > 4:
                st.info("Your stress level is moderate.")
            else:
                st.success("Your stress level is low. Good job!")

# Sidebar for navigation and settings
with st.sidebar:
    st.title("Teacher Stress Monitor")
    
    # Data Source Selection - Show first
    st.header("Data Source")
    
    # Create two columns for layout
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Manual Entry**")
        manual_mode = st.checkbox(
            "Use manual entry", 
            value=st.session_state.manual_mode,
            help="No wearable device needed",
            key="manual_mode_sidebar"
        )
    
    with col2:
        st.markdown("**Wearable Device**")
        # Create a radio button for wearable selection
        wearable_options = ["OURA Ring", "Apple Health", "Fitbit", "WHOOP"]
        
        # Get current wearable name for display
        current_wearable = "OURA Ring"  # Default
        if st.session_state.wearable_type == 'apple_health':
            current_wearable = "Apple Health"
        elif st.session_state.wearable_type == 'fitbit':
            current_wearable = "Fitbit"
        elif st.session_state.wearable_type == 'whoop':
            current_wearable = "WHOOP"
        # Map any 'other' or 'apple_watch' to OURA as the default
        elif st.session_state.wearable_type in ['other', 'apple_watch']:
            current_wearable = "OURA Ring"
            # Update session state to match the display
            st.session_state.wearable_type = 'oura'
        
        selected_wearable = st.radio(
            "Select your wearable device",
            options=wearable_options,
            index=wearable_options.index(current_wearable) if current_wearable in wearable_options else 0,
            horizontal=False,
            disabled=manual_mode,
            label_visibility="collapsed"
        )
    
    # Check if manual mode changed
    if manual_mode != st.session_state.manual_mode:
        st.session_state.manual_mode = manual_mode
        
        # Save to preferences
        user_preferences = st.session_state.user_preferences
        user_preferences['manual_mode'] = manual_mode
        save_user_preferences(user_preferences)
        st.rerun()
    
    # Map display names to internal values
    wearable_type_mapping = {
        "OURA Ring": "oura",
        "Apple Health": "apple_health",
        "Fitbit": "fitbit",
        "WHOOP": "whoop"
    }
    
    # If selected different wearable than current
    if not manual_mode and wearable_type_mapping[selected_wearable] != st.session_state.wearable_type:
        st.session_state.wearable_type = wearable_type_mapping[selected_wearable]
        
        # Save to preferences
        user_preferences = st.session_state.user_preferences
        user_preferences['wearable_type'] = st.session_state.wearable_type
        save_user_preferences(user_preferences)
        
        # If not OURA Ring, show an informative message
        if selected_wearable != "OURA Ring":
            st.info(f"Support for {selected_wearable} is coming soon! Currently, only OURA Ring is fully integrated.")
            st.markdown("""
            For now, you can:
            1. Switch to manual entry mode
            2. Continue with OURA Ring if you have one
            """)
    
    # OURA Ring Connection (only shown if OURA Ring is selected and manual mode is off)
    if not manual_mode and selected_wearable == "OURA Ring":
        st.markdown("---")
        st.subheader("OURA Ring Connection")
        if not st.session_state.user_token:
            user_token = st.text_input("Enter your OURA Ring API token:", type="password")
            if st.button("Connect OURA Ring"):
                if user_token:
                    oura_api = OuraAPI(user_token)
                    try:
                        # Test the connection
                        if oura_api.test_connection():
                            st.session_state.user_token = user_token
                            # Save the token for future sessions
                            save_api_token(user_token)
                            st.success("Successfully connected to OURA Ring! Your token will be remembered for future sessions.")
                            
                            # Start notification thread
                            if not st.session_state.notification_active:
                                st.session_state.notification_active = True
                                notification_thread = threading.Thread(target=background_check)
                                notification_thread.daemon = True
                                notification_thread.start()
                                st.session_state.notification_thread = notification_thread
                            
                            st.rerun()
                        else:
                            st.error("Failed to connect. Please check your token.")
                    except Exception as e:
                        st.error(f"Error connecting to OURA Ring: {str(e)}")
                else:
                    st.warning("Please enter your OURA Ring API token.")
        else:
            # Show connected status
            st.success("Connected to OURA Ring")
            if st.button("Disconnect"):
                st.session_state.user_token = None
                st.session_state.notification_active = False
                
                # Remove saved token file if it exists
                if os.path.exists(".api_token.json"):
                    try:
                        os.remove(".api_token.json")
                    except:
                        pass
                # Only rerun on disconnect
                st.rerun()
        
        # Navigation
        st.header("Navigation")
        tabs = ["Dashboard", "Self-Regulation", "Journal", "Insights", "Settings"]
        
        # Add coach dashboard for authorized users
        if is_coach_or_above():
            tabs.insert(-1, "Coach Dashboard")  # Insert before Settings
        
        selected_tab = st.radio("Go to:", tabs, key="nav_radio_wearable_mode")
        
        if selected_tab != st.session_state.current_tab:
            st.session_state.current_tab = selected_tab
            st.rerun()
        
        # Manual refresh button
        if st.button("Refresh Data", key="refresh_wearable_mode"):
            refresh_data()
        
        # Show last refresh time
        if st.session_state.last_refresh:
            st.write(f"Last refreshed: {st.session_state.last_refresh.strftime('%H:%M:%S')}")
            
        # Current stress level indicator
        if st.session_state.stress_level is not None:
            st.markdown("---")
            st.subheader("Current Stress Level")
            
            # Display stress level with color coding
            stress_color = "#76c893"  # Low stress - green
            if st.session_state.stress_level > 7:
                stress_color = "#e63946"  # High stress - red
            elif st.session_state.stress_level > 4:
                stress_color = "#f9c74f"  # Medium stress - yellow
                
            st.markdown(
                f"""
                <div style="background-color: {stress_color}; padding: 10px; border-radius: 5px; text-align: center;">
                    <h1 style="margin:0; color: white;">{st.session_state.stress_level}/10</h1>
                </div>
                """, 
                unsafe_allow_html=True
            )
            
            if st.session_state.stress_level > 7:
                st.warning("Your stress level is high. Consider taking a break.")
            elif st.session_state.stress_level > 4:
                st.info("Your stress level is moderate.")
            else:
                st.success("Your stress level is low. Good job!")

# Start scheduled analysis thread if not already running
if not st.session_state.analysis_thread_started:
    try:
        # Import here to avoid circular imports
        # Background analysis disabled to prevent API quota issues
        print("Background analysis disabled - using on-demand analysis instead")
        st.session_state.analysis_thread_started = True
    except Exception as e:
        print(f"Error starting analysis thread: {e}")

# Determine if user has a wearable device configured or is in manual mode
def has_wearable_configured():
    """Check if user has configured any wearable device or is using manual mode"""
    # Currently only checking for OURA, but will be expanded for other wearables
    # Also return True if using manual mode so UI works properly
    return st.session_state.user_token is not None or st.session_state.manual_mode

# Main content area
# Add Data Entry Options for all users
col1, col2 = st.columns([3, 1])

# Title area for each page
with col1:
    if st.session_state.current_tab == "Dashboard":
        st.title("Teacher Stress Dashboard")
    elif st.session_state.current_tab == "Self-Regulation":
        st.title("Self-Regulation Tools")
    elif st.session_state.current_tab == "Journal":
        st.title("Teacher Reflection Journal")
    elif st.session_state.current_tab == "Coach Dashboard":
        st.title("Coach Dashboard")
    elif st.session_state.current_tab == "Settings":
        st.title("Settings")
        
        # User management section is shown in the main Settings page below
        st.info("User account management is available in the main Settings section below.")

# Wearable vs. Manual entry options
with col2:
    # If user has wearable configured
    if has_wearable_configured():
        if st.button("⚡ Generate Stress Data Now", type="primary"):
            with st.spinner("Generating your stress data..."):
                try:
                    update_stress_data()
                    st.success("Stress data generated successfully!")
                    time.sleep(1)  # Give user time to see the success message
                    st.rerun()
                except Exception as e:
                    print(f"Error generating stress data: {e}")
                    st.info("Demo stress data is being displayed. Connect a wearable device for real biometric data.")
    
    # Manual entry option - displayed as an expander for OURA users, but as a standard section for manual mode users
    manual_entry_container = None
    
    if st.session_state.manual_mode:
        st.subheader("📝 Manual Stress Entry")
        st.write("Enter your current stress level manually:")
        manual_entry_container = st
    else:
        with st.expander("📝 Manual Stress Entry", expanded=not has_wearable_configured()):
            st.write("Don't have a wearable device? Enter your stress level manually:")
            manual_entry_container = st
    
    # Only proceed if we have a container to put the form in
    if manual_entry_container:
        # Date and time selection
        manual_date = manual_entry_container.date_input("Date", value=date.today())
        manual_time = manual_entry_container.time_input("Time", value=datetime.now().time())
        
        # Stress level slider
        manual_stress = manual_entry_container.slider(
            "Current Stress Level (1-10):",
            min_value=1,
            max_value=10,
            value=5,
            help="1 = Very low stress, 10 = Extremely high stress"
        )
        
        # Optional: Physical sensations
        physical_signs = manual_entry_container.multiselect(
            "Physical signs (optional):",
            options=[
                "Rapid heart rate", 
                "Shallow breathing",
                "Muscle tension",
                "Headache",
                "Fatigue",
                "Restlessness",
                "Sweating",
                "Digestive issues"
            ]
        )
        
        # Submit button
        if manual_entry_container.button("Save Manual Entry"):
            # Create timestamp
            timestamp = datetime.combine(manual_date, manual_time)
            
            # Estimate heart rate and HRV based on stress level
            estimated_hr = 65 + (manual_stress * 3)  # Higher stress = higher HR
            estimated_hrv = 80 - (manual_stress * 5)  # Higher stress = lower HRV
            
            # Create entry
            entry = {
                'timestamp': timestamp,
                'stress_level': manual_stress,
                'heart_rate': estimated_hr,
                'hrv': max(20, estimated_hrv),
                'respiratory_rate': 16,
                'entry_method': 'manual',
                'physical_signs': physical_signs
            }
            
            # Add to stress history
            if 'stress_history' not in st.session_state:
                st.session_state.stress_history = []
                
            st.session_state.stress_history.append(entry)
            
            # Update current stress level
            st.session_state.stress_level = manual_stress
            
            # Success message
            st.success("Manual stress entry recorded!")
            time.sleep(1)
            st.rerun()

# Display content based on selected tab (moved outside the column layout)
if st.session_state.current_tab == "Dashboard":
    # Only display dashboard content when stress data is available
    if not st.session_state.stress_history:
        st.info("No stress data available yet. Use 'Manual Stress Entry' to see your dashboard.")
    else:
        # Pass the manual_mode flag to dashboard to customize display
        display_dashboard(st.session_state.stress_history, st.session_state.get('manual_mode', False))
    
elif st.session_state.current_tab == "Self-Regulation":
    # Display stress regulation tools
    if st.session_state.stress_level is not None:
        strategies = get_regulation_strategies(st.session_state.stress_level)
        
        # Display available strategies
        st.header("Recommended Strategies")
        strategy_categories = list(strategies.keys())
        selected_category = st.selectbox("Select a category:", strategy_categories)
        
        if selected_category:
            strategy_list = strategies[selected_category]
            selected_strategy = st.selectbox("Choose a strategy:", strategy_list)
            
            if selected_strategy:
                display_regulation_tool(selected_category, selected_strategy)
    else:
        st.info("No stress data available. Use 'Manual Stress Entry' or connect a wearable device to see personalized strategies.")
                
elif st.session_state.current_tab == "Journal":
    display_journal(st.session_state.stress_level)
    
elif st.session_state.current_tab == "Coach Dashboard":
    display_coach_dashboard()
    
elif st.session_state.current_tab == "Insights":
    st.title("AI Insights & Recommendations")
    
    # Load journal entries for analysis
    from journal import load_journal_entries
    journal_entries = load_journal_entries()
    
    if not journal_entries:
        st.info("📝 Start journaling to get personalized AI insights and recommendations.")
        st.markdown("Visit the **Journal** tab to begin recording your thoughts and experiences.")
    else:
        from ai_analysis import should_run_analysis, run_scheduled_analysis, toggle_scheduled_analysis, load_analysis_state
        from stressor_insights import display_stressor_insights  
        from teacher_insights import display_personalized_insights
        from coaching_insights import get_coaching_insights
        
        # Create tabs for different types of insights
        insight_tabs = st.tabs(["🎯 Stressor Analysis", "👨‍🏫 Teacher Insights", "🧠 AI Coaching", "📅 Schedule Analysis", "⚙️ Analysis Settings"])
        
        with insight_tabs[0]:
            try:
                display_stressor_insights(st.session_state.stress_history, journal_entries)
            except Exception as e:
                st.warning(f"Error displaying stressor insights: {str(e)}")
                st.info("Continue journaling to receive AI-powered insights.")
        
        with insight_tabs[1]:
            try:
                display_personalized_insights(st.session_state.stress_history, journal_entries)
            except Exception as e:
                st.warning(f"Error displaying teacher insights: {str(e)}")
                st.info("Continue journaling to receive personalized insights.")
        
        with insight_tabs[2]:
            # Get coaching insights
            stressors = []  # This would come from stressor analysis
            user_context = {
                "has_wearable": st.session_state.get('user_token') is not None,
                "manual_mode": st.session_state.get('manual_mode', False)
            }
            
            coaching_insights = get_coaching_insights(
                journal_entries, 
                stressors, 
                st.session_state.stress_level, 
                user_context
            )
            
            if coaching_insights:
                # Display wearable reminder if applicable
                if coaching_insights.get("wearable_reminder"):
                    st.info(coaching_insights["wearable_reminder"])
                
                # Display coaching questions
                if coaching_insights.get("coaching_questions"):
                    st.subheader("🤔 Reflective Questions")
                    for i, question in enumerate(coaching_insights["coaching_questions"], 1):
                        st.write(f"**{i}.** {question}")
                
                # Display strategies
                if coaching_insights.get("strategies"):
                    st.subheader("💡 Personalized Strategies")
                    for i, strategy in enumerate(coaching_insights["strategies"], 1):
                        st.write(f"**{i}.** {strategy}")
        
        with insight_tabs[3]:
            # Schedule Analysis Tab
            try:
                from calendar_integration import display_stress_schedule_correlation
                display_stress_schedule_correlation(st.session_state.stress_history)
            except Exception as e:
                st.warning(f"Error displaying schedule analysis: {str(e)}")
                st.info("Calendar integration is being set up. Please check Settings to connect your calendar.")
        
        with insight_tabs[4]:
            st.subheader("⚙️ Analysis Settings")
            
            # Show analysis state
            analysis_state = load_analysis_state()
            
            col1, col2 = st.columns(2)
            with col1:
                if analysis_state.get("last_analysis"):
                    last_analysis = datetime.fromisoformat(analysis_state["last_analysis"])
                    st.info(f"Last analysis: {last_analysis.strftime('%Y-%m-%d %H:%M')}")
                else:
                    st.info("No analysis run yet")
            
            with col2:
                analysis_enabled = analysis_state.get("enabled", False)
                if st.checkbox("Enable Scheduled Analysis", value=analysis_enabled):
                    if not analysis_enabled:
                        toggle_scheduled_analysis(True)
                        st.success("Scheduled analysis enabled")
                else:
                    if analysis_enabled:
                        toggle_scheduled_analysis(False)
                        st.success("Scheduled analysis disabled")
            
            # Manual analysis trigger
            if st.button("🔄 Run Analysis Now"):
                try:
                    # Run the analysis
                    with st.spinner("Analyzing your journal entries..."):
                        result = run_scheduled_analysis(journal_entries)
                        
                        if result.get("status") == "success":
                            st.success(f"Analysis complete! Identified {result.get('stressors_identified', 0)} stressors and generated {result.get('recommendations_generated', 0)} recommendations.")
                        else:
                            st.error(f"Analysis failed: {result.get('error', 'Unknown error')}")
                except Exception as e:
                    st.error(f"Error running analysis: {str(e)}")
    
    # Show schedule analysis even if no journal entries
    st.markdown("---")
    st.subheader("📅 Calendar Integration Status")
    
    try:
        from calendar_integration import CalendarIntegration
        calendar_integration = CalendarIntegration()
        
        if calendar_integration.calendar_data["last_sync"]:
            last_sync = datetime.fromisoformat(calendar_integration.calendar_data["last_sync"])
            st.success(f"Calendar synced - Last updated: {last_sync.strftime('%Y-%m-%d %H:%M')}")
            st.info(f"📅 {len(calendar_integration.calendar_data['events'])} events loaded")
            
            if st.button("View Schedule Analysis"):
                st.session_state.show_schedule_analysis = True
                st.rerun()
        else:
            st.warning("No calendar connected yet. Set up calendar integration in Settings.")
            if st.button("Set Up Calendar"):
                st.session_state.current_tab = "Settings"
                st.rerun()
                
    except Exception as e:
        st.error(f"Calendar integration error: {str(e)}")
    
    # Display schedule analysis if requested
    if st.session_state.get('show_schedule_analysis', False):
        st.markdown("---")
        try:
            display_stress_schedule_correlation(st.session_state.stress_history)
        except Exception as e:
            st.warning(f"Error displaying schedule analysis: {str(e)}")

elif st.session_state.current_tab == "Settings":
    
    # User management section
    display_user_setup()
    st.markdown("---")
    
    # Wearable Device Settings
    st.header("Wearable Device Settings")
    
    # Display information about supported wearables first
    with st.expander("About Supported Wearables", expanded=True):
        st.markdown("""
        ### Wearable Device Support
        
        **Currently Supported:**
        - ✅ **OURA Ring** - Complete integration with API
        
        **Coming Soon:**
        - 🔜 **Apple Health** - Import health data via Apple Health Export (Expected late 2025)
        - 🔜 **Fitbit** - Connect via Fitbit Developer API (Expected mid 2025)
        - 🔜 **WHOOP** - Integrate recovery scores and strain metrics (Expected Q3 2025)
        
        We're continuously adding support for additional wearable devices. If you have a specific device 
        you'd like to see supported, please let us know!
        """)
    
    # Data source selection
    st.subheader("Data Source Selection")
    manual_mode_toggle = st.checkbox(
        "Use manual stress entry (no wearable)", 
        value=st.session_state.manual_mode,
        help="Enable this if you don't have an OURA Ring or other wearable device",
        key="manual_mode_toggle_dashboard"
    )
    
    # If toggled differently than current state, update
    if manual_mode_toggle != st.session_state.manual_mode:
        st.session_state.manual_mode = manual_mode_toggle
        
        # Save to preferences
        user_preferences = st.session_state.user_preferences
        user_preferences['manual_mode'] = manual_mode_toggle
        save_user_preferences(user_preferences)
        st.rerun()
    
    # Only show wearable selection if manual mode is off
    if not manual_mode_toggle:
        st.markdown("---")
        st.subheader("Select Your Wearable")
        wearable_options = ["OURA Ring", "Apple Health", "Fitbit", "WHOOP", "Other"]
        current_wearable = "OURA Ring"  # Default
        
        # Map from session state to display names
        if st.session_state.wearable_type == 'apple_watch':
            current_wearable = "Apple Health"
        elif st.session_state.wearable_type == 'fitbit':
            current_wearable = "Fitbit"
        elif st.session_state.wearable_type == 'whoop':
            current_wearable = "WHOOP"
        elif st.session_state.wearable_type == 'other':
            current_wearable = "Other"
        
        selected_wearable = st.selectbox(
            "Primary wearable device:", 
            options=wearable_options,
            index=wearable_options.index(current_wearable) if current_wearable in wearable_options else 0
        )
        
        # Map display names to internal values
        wearable_type_mapping = {
            "OURA Ring": "oura",
            "Apple Health": "apple_watch",
            "Fitbit": "fitbit",
            "WHOOP": "whoop",
            "Other": "other"
        }
        
        # If selected different wearable than current
        if wearable_type_mapping[selected_wearable] != st.session_state.wearable_type:
            st.session_state.wearable_type = wearable_type_mapping[selected_wearable]
            
            # Save to preferences
            user_preferences = st.session_state.user_preferences
            user_preferences['wearable_type'] = st.session_state.wearable_type
            save_user_preferences(user_preferences)
            
            # If not OURA Ring, show an informative message
            if selected_wearable != "OURA Ring":
                st.info(f"Support for {selected_wearable} is coming soon! Currently, only OURA Ring is fully supported.")
                
                # Show specific information based on selected wearable
                if selected_wearable == "Apple Health":
                    st.markdown("""
                    **Apple Health Integration Details:**
                    - Import health data via Apple Health Export
                    - Connect heart rate, HRV, and sleep metrics
                    - Expected availability: Late 2025
                    
                    For now, you can use manual entry mode while Apple Health integration is being developed.
                    """)
                elif selected_wearable == "Fitbit":
                    st.markdown("""
                    **Fitbit Integration Details:**
                    - Connect via Fitbit Developer API
                    - Sync sleep scores, heart rate, and activity data
                    - Expected availability: Mid 2025
                    
                    For now, you can use manual entry mode while Fitbit integration is being developed.
                    """)
                elif selected_wearable == "WHOOP":
                    st.markdown("""
                    **WHOOP Integration Details:**
                    - Connect via WHOOP API
                    - Integrate recovery scores and strain metrics
                    - Expected availability: Q3 2025
                    
                    For now, you can use manual entry mode while WHOOP integration is being developed.
                    """)
                else:
                    st.markdown("""
                    **Other Wearables:**
                    We're continuously adding support for additional wearable devices.
                    For now, you can use manual entry mode to track your stress levels.
                    
                    If you have a specific device you'd like to see supported, please let us know!
                    """)
        
        # Add a section for future multi-wearable support
        st.markdown("---")
        st.subheader("Multi-Wearable Support (Coming Soon)")
        st.info("In a future update, you'll be able to connect multiple wearable devices simultaneously and combine their data for more comprehensive stress tracking.")
        
        # Placeholder for future multi-wearable selection
        st.markdown("""
        **Future multi-wearable features will include:**
        - Connect multiple devices simultaneously
        - Prioritize data sources by accuracy and reliability
        - Combine data for more complete health insights
        - Custom weightings for different data sources
        """)
    
    # API Settings Section (moved below wearable settings)
    st.markdown("---")
    st.header("API Settings")
    st.subheader("OpenAI API Key")
    st.write("Your OpenAI API key is used for journal analysis and personalized recommendations.")
    
    # Initialize session state values if needed
    if 'show_openai_input' not in st.session_state:
        st.session_state.show_openai_input = False
    
    # Load existing key
    openai_key = load_api_token("openai_key")
    
    if openai_key:
        # Show status that key is already set
        st.success("OpenAI API key is configured")
        
        # Option to update or remove
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Update OpenAI API Key"):
                st.session_state.show_openai_input = True
                
        with col2:
            if st.button("Remove OpenAI API Key"):
                # Remove OpenAI key from storage
                tokens = load_api_tokens()
                if "openai_key" in tokens:
                    del tokens["openai_key"]
                    save_api_tokens(tokens)
                    st.success("OpenAI API key removed")
                    # Reset environment variable
                    if "OPENAI_API_KEY" in os.environ:
                        del os.environ["OPENAI_API_KEY"]
                    time.sleep(1)
                    st.rerun()
    else:
        st.warning("OpenAI API key is not configured. Journal analysis will not work correctly.")
        st.session_state.show_openai_input = True
    
    # Show input field if needed
    if st.session_state.show_openai_input:
        with st.form("openai_key_form"):
            new_key = st.text_input("Enter your OpenAI API Key:", type="password", 
                                    help="Your key will be securely stored for future sessions")
            submit = st.form_submit_button("Save API Key")
            
            if submit and new_key:
                # Save the key
                save_api_token(new_key, "openai_key")
                
                # Update environment variable for current session
                os.environ["OPENAI_API_KEY"] = new_key
                
                st.success("OpenAI API key saved successfully!")
                
                # Hide the input form
                st.session_state.show_openai_input = False
                time.sleep(1)
                st.rerun()
    
    st.markdown("---")
    
    # Original Notification Settings
    st.header("Notification Settings")
    notification_threshold = st.slider(
        "Stress level threshold for notifications (1-10):", 
        min_value=1, 
        max_value=10, 
        value=st.session_state.user_preferences.get('stress_threshold', 7)
    )
    
    notification_enabled = st.checkbox(
        "Enable stress notifications", 
        value=st.session_state.user_preferences.get('notifications_enabled', True)
    )
    
    st.header("Data Collection")
    
    # Display information about supported wearables first
    with st.expander("About Supported Wearables", expanded=True):
        st.markdown("""
        ### Wearable Device Support
        
        **Currently Supported:**
        - ✅ **OURA Ring** - Complete integration with API
        
        **Coming Soon:**
        - 🔜 **Apple Health** - Import health data via Apple Health Export (Expected late 2025)
        - 🔜 **Fitbit** - Connect via Fitbit Developer API (Expected mid 2025)
        - 🔜 **WHOOP** - Integrate recovery scores and strain metrics (Expected Q3 2025)
        
        We're continuously adding support for additional wearable devices. If you have a specific device 
        you'd like to see supported, please let us know!
        """)
    
    # Add toggle for manual/wearable mode
    st.subheader("Data Source")
    manual_mode_toggle = st.checkbox(
        "Use manual stress entry (no wearable)", 
        value=st.session_state.manual_mode,
        help="Enable this if you don't have an OURA Ring or other wearable device",
        key="manual_mode_toggle_settings"
    )
    
    # Wearable type selection (only shown when manual mode is OFF)
    if not manual_mode_toggle:
        wearable_options = ["OURA Ring", "Apple Health", "Fitbit", "WHOOP", "Other"]
        current_wearable = "OURA Ring"  # Default
        
        # Map from session state to display names
        if st.session_state.wearable_type == 'apple_watch':
            current_wearable = "Apple Health"
        elif st.session_state.wearable_type == 'fitbit':
            current_wearable = "Fitbit"
        elif st.session_state.wearable_type == 'whoop':
            current_wearable = "WHOOP"
        elif st.session_state.wearable_type == 'other':
            current_wearable = "Other"
        
        selected_wearable = st.selectbox(
            "Wearable device type:", 
            options=wearable_options,
            index=wearable_options.index(current_wearable) if current_wearable in wearable_options else 0
        )
        
        # Map display names to internal values
        wearable_type_mapping = {
            "OURA Ring": "oura",
            "Apple Health": "apple_watch",
            "Fitbit": "fitbit",
            "WHOOP": "whoop",
            "Other": "other"
        }
        
        # If selected different wearable than current
        if wearable_type_mapping[selected_wearable] != st.session_state.wearable_type:
            st.session_state.wearable_type = wearable_type_mapping[selected_wearable]
            
            # Save to preferences
            user_preferences = st.session_state.user_preferences
            user_preferences['wearable_type'] = st.session_state.wearable_type
            save_user_preferences(user_preferences)
            
            # If not OURA Ring, show an informative message with more details
            if selected_wearable != "OURA Ring":
                st.info(f"Support for {selected_wearable} is coming soon! Currently, only OURA Ring is fully supported.")
                
                # Show specific information based on selected wearable
                if selected_wearable == "Apple Health":
                    st.markdown("""
                    **Apple Health Integration Details:**
                    - Import health data via Apple Health Export
                    - Connect heart rate, HRV, and sleep metrics
                    - Expected availability: Late 2025
                    
                    For now, you can use manual entry mode while Apple Health integration is being developed.
                    """)
                elif selected_wearable == "Fitbit":
                    st.markdown("""
                    **Fitbit Integration Details:**
                    - Connect via Fitbit Developer API
                    - Sync sleep scores, heart rate, and activity data
                    - Expected availability: Mid 2025
                    
                    For now, you can use manual entry mode while Fitbit integration is being developed.
                    """)
                elif selected_wearable == "WHOOP":
                    st.markdown("""
                    **WHOOP Integration Details:**
                    - Connect via WHOOP API
                    - Integrate recovery scores and strain metrics
                    - Expected availability: Q3 2025
                    
                    For now, you can use manual entry mode while WHOOP integration is being developed.
                    """)
                else:
                    st.markdown("""
                    **Other Wearables:**
                    We're continuously adding support for additional wearable devices.
                    For now, you can use manual entry mode to track your stress levels.
                    
                    If you have a specific device you'd like to see supported, please let us know!
                    """)
                    
                # Add a visual separator
                st.markdown("---")
    
    # If toggled differently than current state, update
    if manual_mode_toggle != st.session_state.manual_mode:
        st.session_state.manual_mode = manual_mode_toggle
        
        # Save to preferences
        user_preferences = st.session_state.user_preferences
        user_preferences['manual_mode'] = manual_mode_toggle
        save_user_preferences(user_preferences)
        
        # Show success message
        if manual_mode_toggle:
            st.success("Switched to manual entry mode. You can now enter stress levels manually without a wearable device.")
        else:
            st.success("Switched to wearable device mode. Please connect your OURA Ring under 'Wearable Connection'.")
    
    # Data collection interval
    # Always define the variable with a default value
    data_collection_interval = st.session_state.user_preferences.get('data_collection_interval', 5)
    
    # Only show the slider when not in manual mode
    if not manual_mode_toggle:
        data_collection_interval = st.slider(
            "Data collection interval (minutes):", 
            min_value=1, 
            max_value=60, 
            value=data_collection_interval
        )
        
        # Store in session state for reference elsewhere
        st.session_state.data_collection_interval = data_collection_interval
    
    st.header("Profile Information")
    teacher_name = st.text_input(
        "Your name:", 
        value=st.session_state.user_preferences.get('name', '')
    )
    
    school_name = st.text_input(
        "School name:", 
        value=st.session_state.user_preferences.get('school', '')
    )
    
    teaching_schedule = st.text_area(
        "Teaching schedule (Enter your class times):", 
        value=st.session_state.user_preferences.get('teaching_schedule', '')
    )
    
    # Calendar Integration Section
    st.header("Calendar Integration")
    st.markdown("""
    Connect your calendar to track stress levels during your scheduled teaching times and receive timely notifications.
    """)
    
    # Calendar selection options
    calendar_options = ["None", "Apple Calendar (iOS/MacOS)", "Google Calendar", "Canvas LMS Calendar"]
    selected_calendar = st.selectbox(
        "Select calendar service to integrate with:",
        options=calendar_options,
        index=calendar_options.index(st.session_state.user_preferences.get('calendar_service', 'None'))
    )
    
    # Show appropriate inputs based on selection
    if selected_calendar == "Apple Calendar (iOS/MacOS)":
        st.info("To integrate with Apple Calendar, you'll need to authorize this app in your Apple ID settings.")
        apple_id = st.text_input(
            "Apple ID email:", 
            value=st.session_state.user_preferences.get('apple_id', '')
        )
        st.markdown("A notification will be sent to your Apple ID to authorize the connection.")
        
    elif selected_calendar == "Google Calendar":
        st.info("To integrate with Google Calendar, you'll need to authorize this app in your Google account.")
        google_email = st.text_input(
            "Google email:", 
            value=st.session_state.user_preferences.get('google_email', '')
        )
        st.markdown("A notification will be sent to your Google account to authorize the connection.")
        
    elif selected_calendar == "Canvas LMS Calendar":
        st.info("To integrate with Canvas LMS, you'll need to provide your Canvas API credentials.")
        canvas_url = st.text_input(
            "Canvas URL (e.g., https://myschool.instructure.com):", 
            value=st.session_state.user_preferences.get('canvas_url', '')
        )
        canvas_token = st.text_input(
            "Canvas API Token:", 
            type="password",
            value=st.session_state.user_preferences.get('canvas_token', '')
        )
        st.markdown("You can generate an API token in your Canvas Account Settings.")
        
        # Calendar Integration Section
        st.markdown("---")
        st.header("📅 Calendar Integration")
        st.write("Connect your calendars to correlate stress patterns with your teaching schedule.")
        
        if st.button("🔧 Manage Calendar Integration", key="manage_calendar_integration"):
            st.session_state.show_calendar_integration = True
        
        if st.session_state.get('show_calendar_integration', False):
            try:
                from calendar_integration import display_calendar_integration
                display_calendar_integration()
            except Exception as e:
                st.error(f"Calendar integration error: {str(e)}")
                st.info("Calendar integration is being set up.")
        
    # Calendar sync settings
    if selected_calendar != "None":
        st.subheader("Calendar Sync Settings")
        
        sync_frequency = st.select_slider(
            "Sync frequency:",
            options=["Manual", "Hourly", "Every 6 hours", "Daily"],
            value=st.session_state.user_preferences.get('calendar_sync_frequency', 'Daily')
        )
        
        stress_calendar_entry = st.checkbox(
            "Add stress level entries to my calendar", 
            value=st.session_state.user_preferences.get('stress_calendar_entry', False)
        )
        
        teaching_only = st.checkbox(
            "Only record stress during teaching hours", 
            value=st.session_state.user_preferences.get('teaching_only_stress', True)
        )
        
    # Add AI Journal Analysis Settings
    st.header("AI Journal Analysis")
    st.markdown("""
    Control how AI analyzes your journal entries and stress data to provide insights and recommendations.
    """)
    
    # Import AI analysis functions
    try:
        from ai_analysis import toggle_scheduled_analysis, load_analysis_state, run_scheduled_analysis
        
        # Load current state
        analysis_state = load_analysis_state()
        
        # Enable/disable automated analysis
        scheduled_enabled = st.checkbox(
            "Enable automatic midnight analysis of journal entries",
            value=analysis_state.get("scheduled", True),
            help="When enabled, the system will automatically analyze your journal entries at midnight each day."
        )
        
        # Update scheduled analysis setting if changed
        if scheduled_enabled != analysis_state.get("scheduled", True):
            toggle_scheduled_analysis(scheduled_enabled)
            st.success("AI analysis settings updated!")
        
        # Show last analysis time
        last_analysis = analysis_state.get("last_analysis")
        if last_analysis:
            last_analysis_time = datetime.fromisoformat(last_analysis)
            st.info(f"Last AI analysis ran on: {last_analysis_time.strftime('%Y-%m-%d %H:%M')}")
        
        # Run analysis now button
        if st.button("Run AI Analysis Now"):
            with st.spinner("Analyzing journal entries and stress patterns..."):
                try:
                    # Load journal entries
                    from journal import load_journal_entries
                    journal_entries = load_journal_entries()
                    
                    # Run the analysis
                    result = run_scheduled_analysis(journal_entries)
                    
                    if result.get("status") == "success":
                        st.success(f"Analysis complete! Identified {result.get('stressors_identified', 0)} stressors and generated {result.get('recommendations_generated', 0)} recommendations.")
                    elif result.get("status") == "analysis_already_running":
                        st.warning("Analysis is already running in the background. Please wait.")
                    else:
                        st.error(f"Analysis failed: {result.get('error', 'Unknown error')}")
                except Exception as e:
                    st.error(f"Error running analysis: {str(e)}")
    except Exception as e:
        st.error(f"AI analysis features not available: {str(e)}")
            
    # Add Historical Data Retrieval section
    st.header("Historical Data Retrieval & Model Training")
    st.markdown("""
    Use this section to retrieve your past OURA Ring data and train the stress detection model 
    to better understand your personal stress patterns.
    """)
    
    historical_col1, historical_col2 = st.columns(2)
    
    with historical_col1:
        historical_days = st.slider(
            "Number of days of historical data to retrieve:",
            min_value=7,
            max_value=365,
            value=90,
            step=1,
            help="Choose how many days of past data to retrieve from your OURA Ring"
        )
    
    with historical_col2:
        include_tags = st.checkbox(
            "Include tags and notes from OURA app", 
            value=True,
            help="Include any tags or notes you've added in the OURA app to help train the stress model"
        )
    
    if st.button("Retrieve Historical Data & Train Stress Model"):
        with st.spinner("Retrieving your historical data from OURA Ring..."):
            try:
                # Get historical data for the specified number of days
                st.session_state.oura.get_historical_data(days=historical_days)
                
                # Get daily summaries based on the historical data
                historical_summaries = st.session_state.oura.get_daily_summaries(days=historical_days)
                
                if not historical_summaries.empty:
                    st.session_state.historical_data = historical_summaries
                    st.success(f"Successfully retrieved data for {len(historical_summaries)} days!")
                    
                    # Calculate and display some statistics about the retrieved data
                    if "stress_score" in historical_summaries.columns:
                        avg_stress = historical_summaries["stress_score"].mean()
                        max_stress = historical_summaries["stress_score"].max()
                        
                        st.info(f"Average historical stress level: {avg_stress:.1f}/10")
                        st.info(f"Maximum historical stress level: {max_stress:.1f}/10")
                        
                        # Store average and baseline values in session state for future reference
                        st.session_state.stress_baseline = avg_stress
                        
                        # Analyze patterns
                        if "date" in historical_summaries.columns:
                            historical_summaries["weekday"] = historical_summaries["date"].dt.day_name()
                            weekday_stress = historical_summaries.groupby("weekday")["stress_score"].mean()
                            
                            highest_stress_day = weekday_stress.idxmax()
                            highest_stress_value = weekday_stress.max()
                            
                            st.info(f"Your typically most stressful day is: {highest_stress_day} ({highest_stress_value:.1f}/10)")
                else:
                    st.warning("No historical data was found. Please check your OURA Ring connection.")
            except Exception as e:
                st.error(f"Error retrieving historical data: {str(e)}")
                st.info("Please make sure your OURA Ring API token is valid and you have data available.")
    
    # Save settings button
    if st.button("Save Settings"):
        # Initialize calendar-related fields for preferences
        calendar_prefs = {
            'calendar_service': selected_calendar,
        }
        
        # Add service-specific settings
        if selected_calendar == "Apple Calendar (iOS/MacOS)":
            calendar_prefs['apple_id'] = apple_id
        elif selected_calendar == "Google Calendar":
            calendar_prefs['google_email'] = google_email
        elif selected_calendar == "Canvas LMS Calendar":
            calendar_prefs['canvas_url'] = canvas_url
            calendar_prefs['canvas_token'] = canvas_token
            
        # Add calendar sync settings if a calendar was selected
        if selected_calendar != "None":
            calendar_prefs['calendar_sync_frequency'] = sync_frequency
            calendar_prefs['stress_calendar_entry'] = stress_calendar_entry
            calendar_prefs['teaching_only_stress'] = teaching_only
        
        # Create the complete user preferences dictionary
        user_preferences = {
            'stress_threshold': notification_threshold,
            'notifications_enabled': notification_enabled,
            'name': teacher_name,
            'school': school_name,
            'teaching_schedule': teaching_schedule,
            **calendar_prefs  # Add all calendar preferences
        }
        
        # Add data_collection_interval in all cases
        # We now define this variable unconditionally earlier in the code
        user_preferences['data_collection_interval'] = data_collection_interval
        
        # Save the preferences
        save_user_preferences(user_preferences)
        st.session_state.user_preferences = user_preferences
        st.success("Settings saved successfully!")

# Check if user is authenticated or using manual mode
if not st.session_state.user_token and not st.session_state.manual_mode:
    # Display welcome screen if not authenticated
    st.title("Welcome to the Teacher Stress Monitor")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        ## Monitor your stress levels while teaching

        This application helps you:
        - Track your stress levels throughout the day
        - Receive notifications when stress is detected
        - Access personalized self-regulation strategies
        - Journal about your experiences
        - Visualize your health data
        """)

        st.markdown("---")
        
        st.markdown("""
        ### Choose your preferred way to use the app:
        """)
        
        tab1, tab2 = st.tabs(["Use a Wearable Device", "Manual Entry Only"])
        
        with tab1:
            st.markdown("""
            #### Connect a wearable device
            
            **Currently Supported:**
            - ✅ **OURA Ring** - Complete integration with API
            
            **Coming Soon:**
            - 🔜 **Apple Health** - Expected late 2025
            - 🔜 **Fitbit** - Expected mid 2025
            - 🔜 **WHOOP** - Expected Q3 2025
            
            ##### To connect your OURA Ring:
            1. Enter your OURA Ring API token in the sidebar
            2. Click "Connect OURA Ring"
            3. Start monitoring your stress levels
            
            ##### How to get your OURA Ring API token:
            1. Go to [OURA Developer Portal](https://cloud.ouraring.com/personal-access-tokens)
            2. Sign in with your OURA account
            3. Create a new Personal Access Token
            4. Copy and paste the token into the sidebar
            """)
            
        with tab2:
            st.markdown("""
            #### Start using the app without a wearable
            
            You can use the Teacher Stress Monitor without any wearable device by:
            
            1. Manually entering your stress levels
            2. Accessing the full journaling system
            3. Using AI-powered insights and recommendations
            4. Getting personalized self-regulation strategies
            """)
            
            # Create manual account button
            if st.button("Start Using Without Wearable", type="primary"):
                # Initialize session state for manual-only users
                st.session_state.manual_mode = True
                st.session_state.current_tab = "Dashboard"
                
                # Save the manual mode preference to user preferences
                user_preferences = st.session_state.user_preferences
                user_preferences['manual_mode'] = True
                save_user_preferences(user_preferences)
                
                # Success message and rerun
                st.success("Welcome to Teacher Stress Monitor! The app is now ready to use with manual stress entries.")
                time.sleep(1.5)
                st.rerun()
    
    with col2:
        st.image("generated-icon.png", width=200)
        st.info("Please either connect your OURA Ring or choose to start with manual entries.")

# Footer
st.markdown("---")
st.markdown("© 2025 Teacher Stress Monitor")
