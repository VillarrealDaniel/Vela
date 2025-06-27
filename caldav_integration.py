"""
CalDAV Integration Module for Teacher Stress Monitor
Provides cost-free calendar integration using CalDAV protocol for:
- Apple iCloud Calendar
- Google Calendar (via CalDAV)
- Outlook/Exchange Calendar
- Any CalDAV-compliant calendar server
"""

import streamlit as st
import caldav
from caldav import DAVClient
from icalendar import Calendar, Event
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import pytz
from urllib.parse import urlparse
import ssl
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

CALDAV_SETTINGS_FILE = "caldav_settings.json"
CALDAV_CACHE_FILE = "caldav_cache.json"

class CalDAVIntegration:
    def __init__(self):
        self.settings = self.load_settings()
        self.client = None
        self.principal = None
        
    def load_settings(self) -> Dict[str, Any]:
        """Load CalDAV settings from file"""
        if os.path.exists(CALDAV_SETTINGS_FILE):
            try:
                with open(CALDAV_SETTINGS_FILE, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Failed to load CalDAV settings: {e}")
        
        return {
            "connections": {},
            "last_sync": None,
            "sync_frequency": "hourly",
            "enabled": False
        }
    
    def save_settings(self):
        """Save CalDAV settings to file"""
        try:
            with open(CALDAV_SETTINGS_FILE, 'w') as f:
                json.dump(self.settings, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Failed to save CalDAV settings: {e}")
    
    def get_caldav_servers(self) -> Dict[str, Dict[str, str]]:
        """Get predefined CalDAV server configurations"""
        return {
            "iCloud": {
                "name": "Apple iCloud Calendar",
                "url": "https://caldav.icloud.com",
                "description": "Connect to your iCloud calendar using your Apple ID",
                "setup_instructions": [
                    "Use your Apple ID email as username",
                    "Generate an App-Specific Password at appleid.apple.com",
                    "Use the App-Specific Password instead of your regular password"
                ]
            },
            "Google": {
                "name": "Google Calendar (CalDAV)",
                "url": "https://apidata.googleusercontent.com/caldav/v2/{email}/events",
                "description": "Connect to Google Calendar without API fees",
                "setup_instructions": [
                    "Enable 2-factor authentication on your Google account",
                    "Generate an App Password in Google Account settings",
                    "Use your Gmail address as username",
                    "Use the App Password for authentication"
                ]
            },
            "Outlook": {
                "name": "Outlook/Hotmail Calendar",
                "url": "https://outlook.live.com/owa/calendar/{email}/",
                "description": "Connect to Outlook.com or Hotmail calendar",
                "setup_instructions": [
                    "Use your Outlook.com email as username",
                    "Use your regular Outlook.com password",
                    "May require enabling CalDAV access in Outlook settings"
                ]
            },
            "Exchange": {
                "name": "Microsoft Exchange",
                "url": "https://your-exchange-server.com/ews/exchange.asmx",
                "description": "Connect to your organization's Exchange server",
                "setup_instructions": [
                    "Get server URL from your IT department",
                    "Use your domain credentials",
                    "May require VPN or on-network access"
                ]
            },
            "Custom": {
                "name": "Custom CalDAV Server",
                "url": "",
                "description": "Connect to any CalDAV-compliant calendar server",
                "setup_instructions": [
                    "Enter your calendar server's CalDAV URL",
                    "Use credentials provided by your calendar provider",
                    "Test connection before saving"
                ]
            }
        }
    
    def connect_to_server(self, server_type: str, username: str, password: str, 
                         custom_url: str = None) -> tuple[bool, str]:
        """Connect to a CalDAV server"""
        try:
            servers = self.get_caldav_servers()
            server_config = servers.get(server_type)
            
            if not server_config:
                return False, f"Unknown server type: {server_type}"
            
            # Determine URL
            if server_type == "Custom" and custom_url:
                url = custom_url
            elif server_type == "Google":
                # Replace {email} placeholder with actual email
                url = server_config["url"].replace("{email}", username)
            else:
                url = server_config["url"]
            
            # Create DAV client with authentication
            self.client = DAVClient(
                url=url,
                username=username,
                password=password,
                ssl_verify_cert=True
            )
            
            # Test connection by getting principal
            self.principal = self.client.principal()
            
            # Get calendars to verify access
            calendars = self.principal.calendars()
            
            if not calendars:
                return False, "No calendars found. Check permissions or server configuration."
            
            # Save successful connection
            self.settings["connections"][server_type] = {
                "username": username,
                "url": url,
                "connected_at": datetime.now().isoformat(),
                "calendar_count": len(calendars),
                "status": "connected"
            }
            # Don't save password for security
            self.settings["enabled"] = True
            self.save_settings()
            
            return True, f"Successfully connected to {server_config['name']}. Found {len(calendars)} calendars."
            
        except Exception as e:
            error_msg = f"Failed to connect to {server_type}: {str(e)}"
            logger.error(error_msg)
            return False, error_msg
    
    def sync_calendar_events(self, days_ahead: int = 30) -> tuple[bool, str, List[Dict]]:
        """Sync calendar events from connected CalDAV servers"""
        if not self.client or not self.principal:
            return False, "No CalDAV connection established", []
        
        try:
            # Get date range
            start_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            end_date = start_date + timedelta(days=days_ahead)
            
            all_events = []
            calendars = self.principal.calendars()
            
            for calendar in calendars:
                try:
                    # Search for events in date range
                    events = calendar.date_search(start=start_date, end=end_date)
                    
                    for event in events:
                        try:
                            # Parse iCal data
                            ical_data = event.data
                            cal = Calendar.from_ical(ical_data)
                            
                            for component in cal.walk():
                                if component.name == "VEVENT":
                                    # Extract event details
                                    event_data = self.parse_ical_event(component)
                                    if event_data:
                                        event_data['calendar_name'] = calendar.name
                                        all_events.append(event_data)
                                        
                        except Exception as e:
                            logger.warning(f"Failed to parse event: {e}")
                            continue
                            
                except Exception as e:
                    logger.warning(f"Failed to sync calendar '{calendar.name}': {e}")
                    continue
            
            # Cache the events
            cache_data = {
                "events": all_events,
                "last_sync": datetime.now().isoformat(),
                "sync_count": len(all_events)
            }
            
            with open(CALDAV_CACHE_FILE, 'w') as f:
                json.dump(cache_data, f, indent=2, default=str)
            
            # Update settings
            self.settings["last_sync"] = datetime.now().isoformat()
            self.save_settings()
            
            return True, f"Synced {len(all_events)} events from {len(calendars)} calendars", all_events
            
        except Exception as e:
            error_msg = f"Failed to sync calendar events: {str(e)}"
            logger.error(error_msg)
            return False, error_msg, []
    
    def parse_ical_event(self, component) -> Optional[Dict[str, Any]]:
        """Parse iCal event component into dictionary"""
        try:
            # Extract basic event information
            summary = str(component.get('summary', ''))
            description = str(component.get('description', ''))
            location = str(component.get('location', ''))
            
            # Handle start and end times
            dtstart = component.get('dtstart')
            dtend = component.get('dtend')
            
            if not dtstart:
                return None
            
            # Convert to datetime objects
            start_dt = dtstart.dt
            end_dt = dtend.dt if dtend else start_dt + timedelta(hours=1)
            
            # Ensure timezone awareness
            if not hasattr(start_dt, 'tzinfo') or start_dt.tzinfo is None:
                start_dt = pytz.UTC.localize(start_dt) if isinstance(start_dt, datetime) else start_dt
            if not hasattr(end_dt, 'tzinfo') or end_dt.tzinfo is None:
                end_dt = pytz.UTC.localize(end_dt) if isinstance(end_dt, datetime) else end_dt
            
            # Categorize event based on title and description
            category = self.categorize_event(summary, description)
            
            return {
                "title": summary,
                "description": description,
                "location": location,
                "start_time": start_dt.isoformat(),
                "end_time": end_dt.isoformat(),
                "category": category,
                "source": "caldav",
                "uid": str(component.get('uid', '')),
                "created": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.warning(f"Failed to parse iCal event: {e}")
            return None
    
    def categorize_event(self, title: str, description: str) -> str:
        """Categorize calendar event based on title and description"""
        text = f"{title.lower()} {description.lower()}"
        
        # Teaching-related keywords
        teaching_keywords = [
            'class', 'lecture', 'teaching', 'lesson', 'period', 'grade', 
            'math', 'english', 'science', 'history', 'art', 'pe', 'music',
            'algebra', 'geometry', 'biology', 'chemistry', 'physics',
            'student', 'exam', 'test', 'quiz', 'homework'
        ]
        
        # Meeting keywords
        meeting_keywords = [
            'meeting', 'conference', 'staff', 'faculty', 'admin', 'department',
            'team', 'committee', 'parent', 'iep', 'pta', 'professional development'
        ]
        
        # Planning keywords
        planning_keywords = [
            'prep', 'planning', 'grading', 'preparation', 'office hours',
            'curriculum', 'lesson plan', 'grade', 'feedback'
        ]
        
        # Personal/break keywords
        personal_keywords = [
            'lunch', 'break', 'personal', 'free', 'recess', 'duty free'
        ]
        
        # Check categories
        if any(keyword in text for keyword in teaching_keywords):
            return 'teaching'
        elif any(keyword in text for keyword in meeting_keywords):
            return 'meetings'
        elif any(keyword in text for keyword in planning_keywords):
            return 'planning'
        elif any(keyword in text for keyword in personal_keywords):
            return 'personal'
        else:
            return 'other'
    
    def get_cached_events(self) -> List[Dict[str, Any]]:
        """Get cached calendar events"""
        if os.path.exists(CALDAV_CACHE_FILE):
            try:
                with open(CALDAV_CACHE_FILE, 'r') as f:
                    cache_data = json.load(f)
                    return cache_data.get('events', [])
            except Exception as e:
                logger.error(f"Failed to load cached events: {e}")
        return []
    
    def disconnect_server(self, server_type: str):
        """Disconnect from a CalDAV server"""
        if server_type in self.settings["connections"]:
            del self.settings["connections"][server_type]
            
        # If no connections remain, disable CalDAV
        if not self.settings["connections"]:
            self.settings["enabled"] = False
            
        self.save_settings()
        self.client = None
        self.principal = None

def display_caldav_setup():
    """Display CalDAV setup interface"""
    st.subheader("📅 CalDAV Calendar Integration")
    st.markdown("*Connect to any calendar server without API fees using the CalDAV protocol*")
    
    caldav = CalDAVIntegration()
    
    # Display connection status
    if caldav.settings.get("enabled", False) and caldav.settings.get("connections"):
        st.success("✅ CalDAV Integration Active")
        
        # Show connected servers
        for server_type, config in caldav.settings["connections"].items():
            col1, col2, col3 = st.columns([2, 2, 1])
            with col1:
                st.write(f"**{server_type}**: {config['username']}")
            with col2:
                connected_time = datetime.fromisoformat(config['connected_at'])
                st.write(f"Connected: {connected_time.strftime('%Y-%m-%d %H:%M')}")
            with col3:
                if st.button("Disconnect", key=f"disconnect_{server_type}"):
                    caldav.disconnect_server(server_type)
                    st.success(f"Disconnected from {server_type}")
                    st.rerun()
        
        # Sync button
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 Sync All Calendars", type="primary"):
                with st.spinner("Syncing calendar data..."):
                    success, message, events = caldav.sync_calendar_events()
                    if success:
                        st.success(message)
                        st.info(f"Events cached for stress correlation analysis")
                    else:
                        st.error(message)
        
        with col2:
            if st.button("📊 View Cached Events"):
                events = caldav.get_cached_events()
                if events:
                    st.info(f"Found {len(events)} cached events")
                    with st.expander("Recent Events", expanded=False):
                        for event in events[:10]:
                            st.write(f"**{event['title']}** - {event['category']}")
                            st.write(f"📅 {event['start_time'][:10]} at {event['start_time'][11:16]}")
                            if event.get('location'):
                                st.write(f"📍 {event['location']}")
                            st.markdown("---")
                else:
                    st.warning("No cached events. Try syncing first.")
    
    else:
        st.info("No CalDAV connections configured")
        
        # Server selection
        st.subheader("🔧 Add Calendar Connection")
        
        servers = caldav.get_caldav_servers()
        server_options = list(servers.keys())
        
        selected_server = st.selectbox(
            "Choose your calendar provider:",
            server_options,
            format_func=lambda x: servers[x]["name"]
        )
        
        if selected_server:
            server_config = servers[selected_server]
            
            st.markdown(f"### {server_config['name']}")
            st.write(server_config["description"])
            
            # Setup instructions
            with st.expander("📋 Setup Instructions", expanded=True):
                for step_num, instruction in enumerate(server_config["setup_instructions"], 1):
                    st.write(f"{step_num}. {instruction}")
            
            # Connection form
            with st.form(f"caldav_setup_{selected_server}"):
                st.markdown("**Connection Details:**")
                
                username = st.text_input(
                    "Username/Email:",
                    placeholder="your-email@example.com"
                )
                
                password = st.text_input(
                    "Password/App Password:",
                    type="password",
                    help="Use App-Specific Password for iCloud, App Password for Google"
                )
                
                custom_url = None
                if selected_server == "Custom":
                    custom_url = st.text_input(
                        "CalDAV Server URL:",
                        placeholder="https://your-server.com/caldav/"
                    )
                
                submitted = st.form_submit_button("Connect Calendar")
                
                if submitted:
                    if username and password:
                        with st.spinner(f"Connecting to {server_config['name']}..."):
                            success, message = caldav.connect_to_server(
                                selected_server, username, password, custom_url
                            )
                            
                            if success:
                                st.success(message)
                                st.info("Connection saved! You can now sync calendar events.")
                                st.rerun()
                            else:
                                st.error(message)
                                st.info("Double-check your credentials and server settings.")
                    else:
                        st.warning("Please enter both username and password.")

def get_caldav_events_for_correlation() -> List[Dict[str, Any]]:
    """Get CalDAV events for stress correlation analysis"""
    caldav = CalDAVIntegration()
    return caldav.get_cached_events()