"""
Centralized timezone utilities for the Teacher Stress Monitor application.
This module standardizes all timezone handling across the application.
"""

import datetime
import pytz
from typing import Union, Optional

# Define the user's timezone (can be made configurable later)
USER_TIMEZONE = pytz.timezone('America/Los_Angeles')  # Pacific Time
UTC_TIMEZONE = pytz.UTC

def get_user_timezone():
    """Get the user's configured timezone."""
    return USER_TIMEZONE

def get_current_time_user_tz() -> datetime.datetime:
    """Get current time in user's timezone."""
    return datetime.datetime.now(USER_TIMEZONE)

def get_current_time_utc() -> datetime.datetime:
    """Get current time in UTC."""
    return datetime.datetime.now(UTC_TIMEZONE)

def localize_naive_datetime(dt: datetime.datetime, timezone=None) -> datetime.datetime:
    """
    Convert a timezone-naive datetime to timezone-aware in the specified timezone.
    
    Args:
        dt: Timezone-naive datetime object
        timezone: Target timezone (defaults to user timezone)
    
    Returns:
        Timezone-aware datetime object
    """
    if timezone is None:
        timezone = USER_TIMEZONE
    
    if dt.tzinfo is not None:
        return dt  # Already timezone-aware
    
    return timezone.localize(dt)

def convert_to_user_timezone(dt: datetime.datetime) -> datetime.datetime:
    """
    Convert any datetime to user's timezone.
    
    Args:
        dt: Datetime object (timezone-aware or naive)
    
    Returns:
        Datetime in user's timezone
    """
    if dt.tzinfo is None:
        # Assume naive datetime is in UTC
        dt = UTC_TIMEZONE.localize(dt)
    
    return dt.astimezone(USER_TIMEZONE)

def convert_to_utc(dt: datetime.datetime) -> datetime.datetime:
    """
    Convert any datetime to UTC.
    
    Args:
        dt: Datetime object (timezone-aware or naive)
    
    Returns:
        Datetime in UTC
    """
    if dt.tzinfo is None:
        # Assume naive datetime is in user's timezone
        dt = USER_TIMEZONE.localize(dt)
    
    return dt.astimezone(UTC_TIMEZONE)

def format_datetime_us(dt: datetime.datetime, include_time: bool = True) -> str:
    """
    Format datetime in US format (MM/DD/YYYY).
    
    Args:
        dt: Datetime object
        include_time: Whether to include time in the format
    
    Returns:
        Formatted string in US format
    """
    # Convert to user timezone for display
    user_dt = convert_to_user_timezone(dt)
    
    if include_time:
        return user_dt.strftime("%m/%d/%Y %I:%M %p")
    else:
        return user_dt.strftime("%m/%d/%Y")

def format_date_us(date_obj: Union[datetime.date, datetime.datetime]) -> str:
    """
    Format date in US format (MM/DD/YYYY).
    
    Args:
        date_obj: Date or datetime object
    
    Returns:
        Formatted string in US format
    """
    if isinstance(date_obj, datetime.datetime):
        date_obj = date_obj.date()
    
    return date_obj.strftime("%m/%d/%Y")

def format_time_us(time_obj: Union[datetime.time, datetime.datetime]) -> str:
    """
    Format time in US format (HH:MM AM/PM).
    
    Args:
        time_obj: Time or datetime object
    
    Returns:
        Formatted string in US 12-hour format
    """
    if isinstance(time_obj, datetime.datetime):
        time_obj = time_obj.time()
    
    # Convert to datetime to use strftime
    dt = datetime.datetime.combine(datetime.date.today(), time_obj)
    return dt.strftime("%I:%M %p")

def parse_user_datetime_input(date_input: datetime.date, time_input: datetime.time) -> datetime.datetime:
    """
    Parse user datetime input from Streamlit widgets into a proper datetime object.
    
    Args:
        date_input: Date from st.date_input()
        time_input: Time from st.time_input()
    
    Returns:
        Timezone-aware datetime in user's timezone
    """
    # Combine date and time
    naive_dt = datetime.datetime.combine(date_input, time_input)
    
    # Localize to user's timezone
    return localize_naive_datetime(naive_dt)

def datetime_to_iso_string(dt: datetime.datetime) -> str:
    """
    Convert datetime to ISO string format for storage.
    
    Args:
        dt: Datetime object
    
    Returns:
        ISO format string
    """
    return dt.isoformat()

def iso_string_to_datetime(iso_string: Union[str, datetime.datetime]) -> datetime.datetime:
    """
    Convert ISO string or datetime object to timezone-aware datetime object.
    
    Args:
        iso_string: ISO format datetime string or datetime object
    
    Returns:
        Timezone-aware datetime object
    """
    if isinstance(iso_string, datetime.datetime):
        dt = iso_string
    else:
        dt = datetime.datetime.fromisoformat(str(iso_string))
    
    # If no timezone info, assume UTC
    if dt.tzinfo is None:
        dt = UTC_TIMEZONE.localize(dt)
    
    return dt

def get_date_range_for_period(period: str) -> tuple[datetime.datetime, datetime.datetime]:
    """
    Get start and end datetime for a given period.
    
    Args:
        period: One of 'daily', 'weekly', 'monthly', 'yearly'
    
    Returns:
        Tuple of (start_datetime, end_datetime) in user timezone
    """
    now = get_current_time_user_tz()
    
    if period.lower() == 'daily':
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end = now.replace(hour=23, minute=59, second=59, microsecond=999999)
    elif period.lower() == 'weekly':
        # Start from 7 days ago
        start = (now - datetime.timedelta(days=7)).replace(hour=0, minute=0, second=0, microsecond=0)
        end = now
    elif period.lower() == 'monthly':
        # Start from 30 days ago
        start = (now - datetime.timedelta(days=30)).replace(hour=0, minute=0, second=0, microsecond=0)
        end = now
    elif period.lower() == 'yearly':
        # Start from 365 days ago
        start = (now - datetime.timedelta(days=365)).replace(hour=0, minute=0, second=0, microsecond=0)
        end = now
    else:
        # Default to weekly
        start = (now - datetime.timedelta(days=7)).replace(hour=0, minute=0, second=0, microsecond=0)
        end = now
    
    return start, end