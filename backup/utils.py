import json
import os
import datetime

# Paths for data storage
USER_PREFERENCES_PATH = "user_preferences.json"

def load_user_preferences():
    """
    Load user preferences from JSON file
    
    Returns:
        dict: User preferences
    """
    if os.path.exists(USER_PREFERENCES_PATH):
        try:
            with open(USER_PREFERENCES_PATH, 'r') as f:
                return json.load(f)
        except:
            # Return default preferences if file exists but can't be loaded
            return get_default_preferences()
    else:
        # Return default preferences if file doesn't exist
        return get_default_preferences()

def save_user_preferences(preferences):
    """
    Save user preferences to JSON file
    
    Args:
        preferences (dict): User preferences to save
    """
    with open(USER_PREFERENCES_PATH, 'w') as f:
        json.dump(preferences, f, indent=4)

def get_default_preferences():
    """
    Get default user preferences
    
    Returns:
        dict: Default preferences
    """
    return {
        'stress_threshold': 7,
        'notifications_enabled': True,
        'data_collection_interval': 5,
        'name': '',
        'school': '',
        'teaching_schedule': ''
    }

def format_timestamp(timestamp, format_str="%I:%M %p %b %d, %Y"):
    """
    Format timestamp string to readable format
    
    Args:
        timestamp (str): Timestamp string in ISO format
        format_str (str): Format string for output
        
    Returns:
        str: Formatted timestamp
    """
    if isinstance(timestamp, str):
        try:
            dt = datetime.datetime.fromisoformat(timestamp)
            return dt.strftime(format_str)
        except:
            return timestamp
    elif isinstance(timestamp, datetime.datetime):
        return timestamp.strftime(format_str)
    else:
        return str(timestamp)

def get_weekday_name(date):
    """
    Get day of week name from date
    
    Args:
        date (datetime.date or str): Date to get weekday name for
        
    Returns:
        str: Weekday name
    """
    if isinstance(date, str):
        try:
            date = datetime.datetime.fromisoformat(date).date()
        except:
            return ""
    
    weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    return weekdays[date.weekday()]

def time_of_day_category(hour):
    """
    Categorize hour into time of day
    
    Args:
        hour (int): Hour of day (0-23)
        
    Returns:
        str: Time of day category
    """
    if 5 <= hour < 12:
        return "Morning"
    elif 12 <= hour < 17:
        return "Afternoon"
    elif 17 <= hour < 21:
        return "Evening"
    else:
        return "Night"
