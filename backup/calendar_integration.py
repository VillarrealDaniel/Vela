"""
Calendar Integration Module for Teacher Stress Monitor
Supports Apple Calendar, Google Calendar, and Canvas LMS integration
to correlate stress patterns with teaching schedules and events
"""

import streamlit as st
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import requests
import pandas as pd

CALENDAR_DATA_FILE = "calendar_data.json"
CALENDAR_SETTINGS_FILE = "calendar_settings.json"

class CalendarIntegration:
    def __init__(self):
        self.settings = self.load_calendar_settings()
        self.calendar_data = self.load_calendar_data()
    
    def load_calendar_settings(self) -> Dict:
        """Load calendar integration settings"""
        if os.path.exists(CALENDAR_SETTINGS_FILE):
            try:
                with open(CALENDAR_SETTINGS_FILE, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        
        return {
            "enabled_calendars": [],
            "sync_frequency": "daily",
            "event_categories": {
                "teaching": ["class", "lecture", "teaching", "lesson"],
                "meetings": ["meeting", "conference", "admin", "staff"],
                "personal": ["break", "lunch", "personal", "free"],
                "planning": ["prep", "planning", "grading", "preparation"]
            },
            "stress_correlation_enabled": True,
            "created_at": datetime.now().isoformat()
        }
    
    def save_calendar_settings(self):
        """Save calendar integration settings"""
        try:
            with open(CALENDAR_SETTINGS_FILE, 'w') as f:
                json.dump(self.settings, f, indent=2)
        except Exception as e:
            st.error(f"Failed to save calendar settings: {str(e)}")
    
    def load_calendar_data(self) -> Dict:
        """Load cached calendar data"""
        if os.path.exists(CALENDAR_DATA_FILE):
            try:
                with open(CALENDAR_DATA_FILE, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        
        return {
            "events": [],
            "last_sync": None,
            "sync_status": "never_synced"
        }
    
    def save_calendar_data(self):
        """Save calendar data to cache"""
        try:
            with open(CALENDAR_DATA_FILE, 'w') as f:
                json.dump(self.calendar_data, f, indent=2)
        except Exception as e:
            st.error(f"Failed to save calendar data: {str(e)}")
    
    def sync_apple_calendar(self) -> Dict:
        """
        Sync with Apple Calendar using EventKit (requires macOS)
        For web deployment, this would use Apple's CalDAV API
        """
        try:
            # For demo purposes, simulate Apple Calendar events
            # In production, this would use EventKit or CalDAV API
            demo_events = self.generate_demo_teacher_schedule()
            
            self.calendar_data["events"] = demo_events
            self.calendar_data["last_sync"] = datetime.now().isoformat()
            self.calendar_data["sync_status"] = "success"
            self.save_calendar_data()
            
            return {
                "status": "success",
                "events_synced": len(demo_events),
                "message": "Apple Calendar synced successfully"
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Apple Calendar sync failed: {str(e)}"
            }
    
    def sync_google_calendar(self, credentials: Dict) -> Dict:
        """
        Sync with Google Calendar using Google Calendar API
        """
        try:
            # This would use Google Calendar API
            # For now, return demo data
            return {
                "status": "demo",
                "message": "Google Calendar integration coming soon"
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Google Calendar sync failed: {str(e)}"
            }
    
    def sync_canvas_lms(self, api_token: str, canvas_url: str) -> Dict:
        """
        Sync with Canvas LMS to get course schedules
        """
        try:
            headers = {
                "Authorization": f"Bearer {api_token}",
                "Content-Type": "application/json"
            }
            
            # Get courses
            courses_url = f"{canvas_url}/api/v1/courses"
            response = requests.get(courses_url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                courses = response.json()
                events = []
                
                for course in courses:
                    # Get course calendar events
                    calendar_url = f"{canvas_url}/api/v1/calendar_events"
                    params = {"context_codes[]": f"course_{course['id']}"}
                    
                    cal_response = requests.get(calendar_url, headers=headers, params=params, timeout=10)
                    if cal_response.status_code == 200:
                        course_events = cal_response.json()
                        for event in course_events:
                            events.append({
                                "id": event.get("id"),
                                "title": event.get("title"),
                                "start_time": event.get("start_at"),
                                "end_time": event.get("end_at"),
                                "category": "teaching",
                                "source": "canvas",
                                "course_name": course.get("name"),
                                "description": event.get("description", "")
                            })
                
                self.calendar_data["events"] = events
                self.calendar_data["last_sync"] = datetime.now().isoformat()
                self.calendar_data["sync_status"] = "success"
                self.save_calendar_data()
                
                return {
                    "status": "success",
                    "events_synced": len(events),
                    "message": "Canvas LMS synced successfully"
                }
            else:
                return {
                    "status": "error",
                    "message": f"Canvas API error: {response.status_code}"
                }
                
        except Exception as e:
            return {
                "status": "error",
                "message": f"Canvas LMS sync failed: {str(e)}"
            }
    
    def generate_demo_teacher_schedule(self) -> List[Dict]:
        """Generate realistic demo teaching schedule for testing"""
        events = []
        base_date = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)
        
        # Weekly schedule for a teacher
        weekly_schedule = [
            # Monday
            {"title": "AP Biology - Period 1", "start": "08:00", "end": "09:30", "category": "teaching"},
            {"title": "Biology Prep", "start": "09:30", "end": "10:00", "category": "planning"},
            {"title": "Biology - Period 3", "start": "10:30", "end": "12:00", "category": "teaching"},
            {"title": "Lunch Break", "start": "12:00", "end": "13:00", "category": "personal"},
            {"title": "AP Biology - Period 5", "start": "13:00", "end": "14:30", "category": "teaching"},
            {"title": "Department Meeting", "start": "15:00", "end": "16:00", "category": "meetings"},
            
            # Tuesday
            {"title": "Biology - Period 2", "start": "08:00", "end": "09:30", "category": "teaching"},
            {"title": "AP Biology - Period 3", "start": "10:00", "end": "11:30", "category": "teaching"},
            {"title": "Lunch Break", "start": "12:00", "end": "13:00", "category": "personal"},
            {"title": "Lab Prep", "start": "13:00", "end": "14:00", "category": "planning"},
            {"title": "Biology Lab - Period 6", "start": "14:00", "end": "15:30", "category": "teaching"},
            
            # Wednesday
            {"title": "AP Biology - Period 1", "start": "08:00", "end": "09:30", "category": "teaching"},
            {"title": "Grading Period", "start": "09:30", "end": "10:30", "category": "planning"},
            {"title": "Biology - Period 4", "start": "11:00", "end": "12:30", "category": "teaching"},
            {"title": "Faculty Meeting", "start": "15:00", "end": "16:30", "category": "meetings"},
            
            # Thursday
            {"title": "Biology - Period 2", "start": "08:00", "end": "09:30", "category": "teaching"},
            {"title": "Parent Conference", "start": "10:00", "end": "10:30", "category": "meetings"},
            {"title": "AP Biology - Period 4", "start": "11:00", "end": "12:30", "category": "teaching"},
            {"title": "Lunch Break", "start": "12:30", "end": "13:30", "category": "personal"},
            {"title": "Biology Lab - Period 7", "start": "13:30", "end": "15:00", "category": "teaching"},
            
            # Friday
            {"title": "AP Biology - Period 1", "start": "08:00", "end": "09:30", "category": "teaching"},
            {"title": "Biology - Period 3", "start": "10:00", "end": "11:30", "category": "teaching"},
            {"title": "Lunch Break", "start": "12:00", "end": "13:00", "category": "personal"},
            {"title": "Office Hours", "start": "13:00", "end": "14:00", "category": "meetings"},
            {"title": "Week Planning", "start": "14:00", "end": "15:00", "category": "planning"}
        ]
        
        # Generate events for the current week and next week
        for week_offset in range(2):
            for day_offset in range(5):  # Monday to Friday
                current_date = base_date + timedelta(weeks=week_offset, days=day_offset)
                
                for schedule_item in weekly_schedule[day_offset*6:(day_offset+1)*6]:
                    if not schedule_item:
                        continue
                    
                    start_time = datetime.strptime(schedule_item["start"], "%H:%M").time()
                    end_time = datetime.strptime(schedule_item["end"], "%H:%M").time()
                    
                    start_datetime = datetime.combine(current_date.date(), start_time)
                    end_datetime = datetime.combine(current_date.date(), end_time)
                    
                    events.append({
                        "id": f"demo_{len(events)}",
                        "title": schedule_item["title"],
                        "start_time": start_datetime.isoformat(),
                        "end_time": end_datetime.isoformat(),
                        "category": schedule_item["category"],
                        "source": "apple_calendar",
                        "description": f"Regular {schedule_item['category']} activity"
                    })
        
        return events
    
    def categorize_event(self, event_title: str, event_description: str = "") -> str:
        """Categorize an event based on title and description"""
        text = f"{event_title} {event_description}".lower()
        
        for category, keywords in self.settings["event_categories"].items():
            if any(keyword in text for keyword in keywords):
                return category
        
        return "other"
    
    def get_events_for_timeframe(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Get calendar events within a specific timeframe"""
        events = []
        
        for event in self.calendar_data["events"]:
            event_start = datetime.fromisoformat(event["start_time"].replace('Z', '+00:00'))
            if start_date <= event_start <= end_date:
                events.append(event)
        
        return sorted(events, key=lambda x: x["start_time"])
    
    def correlate_stress_with_events(self, stress_history: List[Dict]) -> Dict:
        """Correlate stress patterns with calendar events"""
        correlations = {
            "high_stress_events": [],
            "category_stress_averages": {},
            "time_based_patterns": {},
            "recommendations": []
        }
        
        if not stress_history or not self.calendar_data["events"]:
            return correlations
        
        # Convert stress history to DataFrame for easier analysis
        stress_df = pd.DataFrame(stress_history)
        if 'timestamp' in stress_df.columns:
            stress_df['timestamp'] = pd.to_datetime(stress_df['timestamp'])
        
        category_stress = {}
        
        for event in self.calendar_data["events"]:
            event_start = datetime.fromisoformat(event["start_time"].replace('Z', '+00:00'))
            event_end = datetime.fromisoformat(event["end_time"].replace('Z', '+00:00'))
            
            # Find stress readings during this event
            event_stress = []
            for stress_entry in stress_history:
                stress_time = datetime.fromisoformat(stress_entry["timestamp"].replace('Z', '+00:00'))
                if event_start <= stress_time <= event_end:
                    event_stress.append(stress_entry["stress_level"])
            
            if event_stress:
                avg_stress = sum(event_stress) / len(event_stress)
                event["average_stress"] = avg_stress
                
                # Track high stress events
                if avg_stress >= 7:
                    correlations["high_stress_events"].append({
                        "event": event,
                        "stress_level": avg_stress,
                        "stress_readings": len(event_stress)
                    })
                
                # Track stress by category
                category = event.get("category", "other")
                if category not in category_stress:
                    category_stress[category] = []
                category_stress[category].extend(event_stress)
        
        # Calculate average stress by category
        for category, stress_levels in category_stress.items():
            if stress_levels:
                correlations["category_stress_averages"][category] = {
                    "average": sum(stress_levels) / len(stress_levels),
                    "count": len(stress_levels),
                    "max": max(stress_levels),
                    "min": min(stress_levels)
                }
        
        # Generate recommendations based on patterns
        correlations["recommendations"] = self.generate_schedule_recommendations(correlations)
        
        return correlations
    
    def generate_schedule_recommendations(self, correlations: Dict) -> List[str]:
        """Generate recommendations based on stress-schedule correlations"""
        recommendations = []
        
        # High stress events
        if correlations["high_stress_events"]:
            high_stress_categories = set()
            for event_data in correlations["high_stress_events"]:
                category = event_data["event"].get("category", "other")
                high_stress_categories.add(category)
            
            if "teaching" in high_stress_categories:
                recommendations.append("Consider implementing brief mindfulness breaks between classes to reset your stress levels.")
            
            if "meetings" in high_stress_categories:
                recommendations.append("Try scheduling buffer time before important meetings for mental preparation.")
        
        # Category-based recommendations
        category_averages = correlations["category_stress_averages"]
        if category_averages:
            highest_stress_category = max(category_averages.keys(), 
                                        key=lambda k: category_averages[k]["average"])
            
            if category_averages[highest_stress_category]["average"] >= 6:
                if highest_stress_category == "teaching":
                    recommendations.append("Your stress levels are highest during teaching periods. Consider incorporating quick stress-relief techniques between classes.")
                elif highest_stress_category == "meetings":
                    recommendations.append("Meetings appear to be your primary stress trigger. Try deep breathing exercises before entering meetings.")
                elif highest_stress_category == "planning":
                    recommendations.append("Planning periods show elevated stress. Consider breaking large tasks into smaller, manageable chunks.")
        
        return recommendations
    
    def load_manual_schedule(self) -> List[Dict]:
        """Load manual schedule from user preferences"""
        try:
            with open('user_preferences.json', 'r') as f:
                preferences = json.load(f)
                return preferences.get('manual_schedule', [])
        except FileNotFoundError:
            return []
    
    def convert_manual_to_events(self, manual_schedule: List[Dict]) -> List[Dict]:
        """Convert manual schedule entries to calendar event format"""
        events = []
        base_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Get the start of current week (Monday)
        days_since_monday = base_date.weekday()
        week_start = base_date - timedelta(days=days_since_monday)
        
        for entry in manual_schedule:
            # Map day names to numbers (Monday = 0)
            day_mapping = {
                'Monday': 0, 'Tuesday': 1, 'Wednesday': 2, 'Thursday': 3,
                'Friday': 4, 'Saturday': 5, 'Sunday': 6
            }
            
            day_offset = day_mapping.get(entry['day'], 0)
            event_date = week_start + timedelta(days=day_offset)
            
            # Parse times
            start_time = datetime.strptime(entry['start_time'], "%H:%M").time()
            end_time = datetime.strptime(entry['end_time'], "%H:%M").time()
            
            # Create event start and end datetimes in UTC
            event_start = datetime.combine(event_date.date(), start_time)
            event_end = datetime.combine(event_date.date(), end_time)
            
            # Convert to UTC for consistency (assuming user local time input)
            try:
                # Assume Pacific timezone for now - could be enhanced with user preference
                user_tz = timezone(timedelta(hours=-8))  # PST
                event_start = event_start.replace(tzinfo=user_tz).astimezone(timezone.utc)
                event_end = event_end.replace(tzinfo=user_tz).astimezone(timezone.utc)
            except:
                # Fallback to UTC if timezone conversion fails
                event_start = event_start.replace(tzinfo=timezone.utc)
                event_end = event_end.replace(tzinfo=timezone.utc)
            
            # Create event in standard format
            event = {
                'title': entry['title'],
                'start_time': event_start.isoformat(),
                'end_time': event_end.isoformat(),
                'category': entry['category'],
                'source': 'manual'
            }
            events.append(event)
        
        return events

def display_calendar_integration():
    """Display calendar integration interface"""
    # Get context to create unique button keys
    context = st.session_state.get('calendar_context', 'settings')
    
    st.header("Calendar Integration")
    
    calendar_integration = CalendarIntegration()
    
    # Calendar connection status
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Connected Calendars")
        
        if calendar_integration.calendar_data["last_sync"]:
            last_sync = datetime.fromisoformat(calendar_integration.calendar_data["last_sync"])
            source = calendar_integration.calendar_data.get('source', 'external')
            if source == 'manual':
                st.success(f"✅ Manual schedule loaded - Last updated: {last_sync.strftime('%Y-%m-%d %H:%M')}")
                st.info(f"📅 {len(calendar_integration.calendar_data['events'])} manual entries")
            else:
                st.success(f"✅ Calendar synced - Last updated: {last_sync.strftime('%Y-%m-%d %H:%M')}")
                st.info(f"📅 {len(calendar_integration.calendar_data['events'])} events loaded")
        else:
            st.warning("📅 No calendar or schedule configured yet")
    
    with col2:
        if st.button("🔄 Sync Now", type="primary", key="sync_now_settings"):
            with st.spinner("Syncing calendar..."):
                result = calendar_integration.sync_apple_calendar()
                if result["status"] == "success":
                    st.success(f"✅ {result['message']}")
                    st.rerun()
                else:
                    st.error(f"❌ {result['message']}")
    
    # Calendar setup
    st.subheader("Calendar Setup")
    
    tab1, tab2, tab3 = st.tabs(["📱 Apple Calendar", "📧 Google Calendar", "🎓 Canvas LMS"])
    
    with tab1:
        st.markdown("""
        ### Apple iCloud Calendar (CalDAV)
        
        **Cost-Free Integration using CalDAV Protocol**
        
        No API fees or developer accounts required. Connect directly to your iCloud calendar.
        """)
        
        try:
            from caldav_integration import display_caldav_setup
            display_caldav_setup()
        except ImportError:
            st.error("CalDAV integration not available. Please check dependencies.")
        except Exception as e:
            st.warning(f"CalDAV setup temporarily unavailable: {str(e)}")
            
            # Fallback to demo mode
            st.info("Using demo calendar mode for now.")
            if st.button("Connect Apple Calendar (Demo)", key="connect_apple_demo"):
                result = calendar_integration.sync_apple_calendar()
                if result["status"] == "success":
                    st.success(f"✅ {result['message']} - {result['events_synced']} events synced")
                    st.rerun()
                else:
                    st.error(f"❌ {result['message']}")
    
    with tab2:
        st.markdown("""
        ### Google Calendar Integration
        
        **Setup Instructions:**
        1. Sign in with your Google account
        2. Grant calendar access permissions
        3. Select which calendars to include
        """)
        
        st.markdown("""
        **Setup Instructions:**
        1. Enter your Google account email below
        2. Click "Connect Google Calendar" to begin OAuth setup
        3. Sign in to Google and grant calendar access permissions
        4. Select which calendars to sync (Work, Personal, etc.)
        
        **What gets synced:**
        - All calendar events and their details
        - Teaching schedules and class periods
        - Meetings, parent conferences, and faculty events
        - Personal appointments during work hours
        """)
        
        # Google email input with better feedback
        google_email = st.text_input(
            "Google Account Email:", 
            placeholder="your-email@gmail.com",
            key=f"google_email_{context}"
        )
        
        if google_email:
            st.success(f"✓ Email configured: {google_email}")
            st.info("📋 Next: Click 'Connect Google Calendar' to begin setup")
        
        if st.button("Connect Google Calendar", key="connect_google_settings"):
            if google_email:
                # Use the existing Google Calendar integration
                from google_calendar_integration import GoogleCalendarIntegration
                google_cal = GoogleCalendarIntegration()
                
                # Check if OAuth credentials are configured
                credentials = google_cal.load_credentials()
                if not credentials or not credentials.get('client_id'):
                    st.error("OAuth credentials not configured. Please set up Google Cloud credentials first.")
                    with st.expander("🔧 Setup Instructions"):
                        st.markdown("""
                        **To enable Google Calendar sync:**
                        1. Go to [Google Cloud Console](https://console.cloud.google.com)
                        2. Create a new project or select existing one
                        3. Enable Google Calendar API
                        4. Create OAuth 2.0 Client ID credentials
                        5. Add this as authorized redirect URI: `https://your-replit-url.com/oauth/callback`
                        6. Copy the Client ID and Secret to the OAuth section below
                        """)
                        
                        client_id = st.text_input("Google Client ID:", type="password")
                        client_secret = st.text_input("Google Client Secret:", type="password")
                        
                        if st.button("Save OAuth Credentials", key="save_oauth_creds"):
                            if client_id and client_secret:
                                google_cal.save_credentials(client_id, client_secret)
                                st.success("OAuth credentials saved! Try connecting again.")
                                st.rerun()
                            else:
                                st.warning("Please enter both Client ID and Secret")
                else:
                    # Generate OAuth URL and start authentication flow
                    auth_url = google_cal.generate_auth_url()
                    if auth_url:
                        st.markdown(f"**Click this link to authorize calendar access:**")
                        st.markdown(f"[Authorize Google Calendar]({auth_url})")
                        st.info("After authorization, you'll be redirected back to complete the setup.")
                        
                        # Input for authorization code
                        auth_code = st.text_input("Paste the authorization code here:", key="auth_code_input")
                        
                        if st.button("Complete Connection", key="complete_oauth") and auth_code:
                            try:
                                # Exchange code for tokens
                                success = google_cal.exchange_code_for_tokens(auth_code, "calendar_setup")
                                if success:
                                    st.success("Google Calendar connected successfully!")
                                    st.rerun()
                                else:
                                    st.error("Failed to connect. Please try again.")
                            except Exception as e:
                                st.error(f"Connection error: {str(e)}")
                    else:
                        st.error("Could not generate authorization URL. Check OAuth credentials.")
            else:
                st.warning("Please enter your Google email first")
    
    with tab3:
        st.markdown("""
        ### Canvas LMS Integration
        
        **Setup Instructions:**
        1. Log into your Canvas account
        2. Go to Account → Settings → Approved Integrations
        3. Generate a new access token
        4. Enter your Canvas URL and token below
        """)
        
        canvas_url = st.text_input(
            "Canvas URL:", 
            placeholder="https://yourschool.instructure.com",
            key=f"canvas_url_input_{context}"
        )
        canvas_token = st.text_input(
            "Canvas API Token:", 
            type="password", 
            placeholder="Your Canvas API token",
            key=f"canvas_token_input_{context}"
        )
        
        if canvas_url and canvas_token:
            st.success("✓ Canvas credentials configured")
            st.info("📋 Ready to connect - click 'Connect Canvas LMS' below")
        elif canvas_url and not canvas_token:
            st.warning("Please add your Canvas API token")
        elif canvas_token and not canvas_url:
            st.warning("Please add your Canvas URL")
        
        if st.button("Connect Canvas LMS", key="connect_canvas_settings"):
            if canvas_url and canvas_token:
                with st.spinner("Connecting to Canvas..."):
                    result = calendar_integration.sync_canvas_lms(canvas_token, canvas_url)
                    if result["status"] == "success":
                        st.success(f"✅ {result['message']}")
                        st.rerun()
                    else:
                        st.error(f"❌ {result['message']}")
            else:
                st.error("Please enter both Canvas URL and API token")
    
    # Calendar events display
    if calendar_integration.calendar_data["events"]:
        st.subheader("📅 Upcoming Events")
        
        # Filter events for next 7 days
        now = datetime.now()
        next_week = now + timedelta(days=7)
        upcoming_events = calendar_integration.get_events_for_timeframe(now, next_week)
        
        if upcoming_events:
            for event in upcoming_events[:10]:  # Show first 10 events
                event_start = datetime.fromisoformat(event["start_time"].replace('Z', '+00:00'))
                event_end = datetime.fromisoformat(event["end_time"].replace('Z', '+00:00'))
                
                # Color code by category
                category_colors = {
                    "teaching": "🟢",
                    "meetings": "🔵", 
                    "planning": "🟡",
                    "personal": "🟣"
                }
                
                color_icon = category_colors.get(event.get("category", "other"), "⚪")
                
                with st.container():
                    col1, col2, col3 = st.columns([1, 3, 2])
                    with col1:
                        st.write(f"{color_icon} {event.get('category', 'other').title()}")
                    with col2:
                        st.write(f"**{event['title']}**")
                    with col3:
                        st.write(f"{event_start.strftime('%m/%d %H:%M')} - {event_end.strftime('%H:%M')}")
        else:
            st.info("No upcoming events in the next 7 days")

def display_stress_schedule_correlation(stress_history: List[Dict]):
    """Display stress-schedule correlation analysis"""
    st.header("📊 Stress & Schedule Analysis")
    
    calendar_integration = CalendarIntegration()
    
    if not calendar_integration.calendar_data["events"]:
        st.warning("📅 Connect your calendar first to see stress-schedule correlations")
        return
    
    if not stress_history:
        st.warning("📈 No stress data available for correlation analysis")
        return
    
    # Run correlation analysis
    correlations = calendar_integration.correlate_stress_with_events(stress_history)
    
    # High stress events
    if correlations["high_stress_events"]:
        st.subheader("🔴 High Stress Events")
        st.write("Events where your stress level was 7+ out of 10:")
        
        for event_data in correlations["high_stress_events"]:
            event = event_data["event"]
            stress_level = event_data["stress_level"]
            
            with st.expander(f"{event['title']} - Stress: {stress_level:.1f}/10"):
                event_start = datetime.fromisoformat(event["start_time"].replace('Z', '+00:00'))
                st.write(f"**Date:** {event_start.strftime('%Y-%m-%d %H:%M')}")
                st.write(f"**Category:** {event.get('category', 'Unknown').title()}")
                st.write(f"**Average Stress:** {stress_level:.1f}/10")
                st.write(f"**Stress Readings:** {event_data['stress_readings']}")
    
    # Category analysis
    if correlations["category_stress_averages"]:
        st.subheader("📈 Stress by Activity Type")
        
        category_data = correlations["category_stress_averages"]
        categories = list(category_data.keys())
        averages = [category_data[cat]["average"] for cat in categories]
        
        # Create bar chart
        chart_data = pd.DataFrame({
            "Activity Type": [cat.title() for cat in categories],
            "Average Stress Level": averages
        })
        
        st.bar_chart(chart_data.set_index("Activity Type"))
        
        # Detailed breakdown
        for category, data in category_data.items():
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric(f"{category.title()}", f"{data['average']:.1f}/10")
            with col2:
                st.metric("Events", data['count'])
            with col3:
                st.metric("Highest", f"{data['max']}/10")
            with col4:
                st.metric("Lowest", f"{data['min']}/10")
    
    # Recommendations
    if correlations["recommendations"]:
        st.subheader("💡 Personalized Recommendations")
        for i, recommendation in enumerate(correlations["recommendations"], 1):
            st.write(f"{i}. {recommendation}")
    else:
        st.info("Keep logging stress data to get personalized schedule recommendations!")