"""
Google Calendar Integration Module for Teacher Stress Monitor
Implements OAuth 2.0 authentication and event synchronization
"""

import streamlit as st
import requests
import json
import os
from datetime import datetime, timedelta
from urllib.parse import urlencode, parse_qs
import base64
import hashlib
import secrets

class GoogleCalendarIntegration:
    def __init__(self):
        self.client_id = None
        self.client_secret = None
        # Use the actual Replit domain for OAuth redirect
        self.redirect_uri = "https://teacherstressmonitor--5000.us-west1.replit.app"
        self.scope = "https://www.googleapis.com/auth/calendar.readonly"
        self.auth_url = "https://accounts.google.com/o/oauth2/auth"
        self.token_url = "https://oauth2.googleapis.com/token"
        self.calendar_api_base = "https://www.googleapis.com/calendar/v3"
        
        # Load stored credentials and tokens
        self.load_credentials()
        self.load_tokens()
        
    def load_credentials(self):
        """Load Google OAuth credentials from environment or storage"""
        # Check environment variables first
        self.client_id = os.environ.get('GOOGLE_CLIENT_ID')
        self.client_secret = os.environ.get('GOOGLE_CLIENT_SECRET')
        
        # If not in environment, check local storage
        if not self.client_id or not self.client_secret:
            try:
                with open('.google_credentials.json', 'r') as f:
                    creds = json.load(f)
                    self.client_id = creds.get('client_id')
                    self.client_secret = creds.get('client_secret')
            except FileNotFoundError:
                pass
    
    def save_credentials(self, client_id, client_secret):
        """Save Google OAuth credentials"""
        self.client_id = client_id
        self.client_secret = client_secret
        
        # Save to local file (encrypted in production)
        credentials = {
            'client_id': client_id,
            'client_secret': client_secret
        }
        
        with open('.google_credentials.json', 'w') as f:
            json.dump(credentials, f)
    
    def load_tokens(self):
        """Load stored OAuth tokens"""
        self.access_token = None
        self.refresh_token = None
        self.token_expires = None
        
        try:
            with open('.google_tokens.json', 'r') as f:
                tokens = json.load(f)
                self.access_token = tokens.get('access_token')
                self.refresh_token = tokens.get('refresh_token')
                self.token_expires = tokens.get('expires_at')
        except FileNotFoundError:
            pass
    
    def save_tokens(self, access_token, refresh_token=None, expires_in=3600):
        """Save OAuth tokens"""
        self.access_token = access_token
        if refresh_token:
            self.refresh_token = refresh_token
        
        # Calculate expiration time
        self.token_expires = (datetime.now() + timedelta(seconds=expires_in)).isoformat()
        
        tokens = {
            'access_token': access_token,
            'refresh_token': self.refresh_token,
            'expires_at': self.token_expires
        }
        
        with open('.google_tokens.json', 'w') as f:
            json.dump(tokens, f)
    
    def generate_auth_url(self):
        """Generate Google OAuth authorization URL with PKCE"""
        if not self.client_id:
            return None, "Google Client ID not configured"
        
        # Generate PKCE parameters
        code_verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode('utf-8').rstrip('=')
        code_challenge = base64.urlsafe_b64encode(
            hashlib.sha256(code_verifier.encode('utf-8')).digest()
        ).decode('utf-8').rstrip('=')
        
        # Store code verifier for later use
        st.session_state.google_code_verifier = code_verifier
        
        # Generate state parameter for CSRF protection
        state = secrets.token_urlsafe(32)
        st.session_state.google_oauth_state = state
        
        params = {
            'client_id': self.client_id,
            'redirect_uri': self.redirect_uri,
            'scope': self.scope,
            'response_type': 'code',
            'state': state,
            'code_challenge': code_challenge,
            'code_challenge_method': 'S256',
            'access_type': 'offline',
            'prompt': 'consent'
        }
        
        auth_url = f"{self.auth_url}?{urlencode(params)}"
        return auth_url, None
    
    def exchange_code_for_tokens(self, authorization_code, state):
        """Exchange authorization code for access tokens"""
        # Verify state parameter
        if state != st.session_state.get('google_oauth_state'):
            return False, "Invalid state parameter"
        
        code_verifier = st.session_state.get('google_code_verifier')
        if not code_verifier:
            return False, "Missing code verifier"
        
        data = {
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'code': authorization_code,
            'grant_type': 'authorization_code',
            'redirect_uri': self.redirect_uri,
            'code_verifier': code_verifier
        }
        
        try:
            response = requests.post(self.token_url, data=data)
            response.raise_for_status()
            
            token_data = response.json()
            
            self.save_tokens(
                access_token=token_data['access_token'],
                refresh_token=token_data.get('refresh_token'),
                expires_in=token_data.get('expires_in', 3600)
            )
            
            return True, "Successfully connected to Google Calendar"
            
        except requests.exceptions.RequestException as e:
            return False, f"Failed to exchange code for tokens: {str(e)}"
    
    def refresh_access_token(self):
        """Refresh expired access token"""
        if not self.refresh_token:
            return False, "No refresh token available"
        
        data = {
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'refresh_token': self.refresh_token,
            'grant_type': 'refresh_token'
        }
        
        try:
            response = requests.post(self.token_url, data=data)
            response.raise_for_status()
            
            token_data = response.json()
            
            self.save_tokens(
                access_token=token_data['access_token'],
                expires_in=token_data.get('expires_in', 3600)
            )
            
            return True, "Token refreshed successfully"
            
        except requests.exceptions.RequestException as e:
            return False, f"Failed to refresh token: {str(e)}"
    
    def is_token_valid(self):
        """Check if current access token is valid"""
        if not self.access_token or not self.token_expires:
            return False
        
        expires_at = datetime.fromisoformat(self.token_expires)
        return datetime.now() < expires_at - timedelta(minutes=5)  # 5 minute buffer
    
    def ensure_valid_token(self):
        """Ensure we have a valid access token"""
        if self.is_token_valid():
            return True, "Token is valid"
        
        if self.refresh_token:
            return self.refresh_access_token()
        
        return False, "Authentication required"
    
    def get_calendar_list(self):
        """Get list of user's calendars"""
        valid, message = self.ensure_valid_token()
        if not valid:
            return None, message
        
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Accept': 'application/json'
        }
        
        try:
            response = requests.get(
                f"{self.calendar_api_base}/users/me/calendarList",
                headers=headers
            )
            response.raise_for_status()
            
            calendar_data = response.json()
            calendars = []
            
            for calendar in calendar_data.get('items', []):
                calendars.append({
                    'id': calendar['id'],
                    'name': calendar['summary'],
                    'primary': calendar.get('primary', False),
                    'access_role': calendar.get('accessRole', 'reader')
                })
            
            return calendars, None
            
        except requests.exceptions.RequestException as e:
            return None, f"Failed to fetch calendars: {str(e)}"
    
    def get_events(self, calendar_id='primary', days_back=30, days_forward=7):
        """Get calendar events for stress correlation analysis"""
        valid, message = self.ensure_valid_token()
        if not valid:
            return None, message
        
        # Calculate time range
        start_time = datetime.now() - timedelta(days=days_back)
        end_time = datetime.now() + timedelta(days=days_forward)
        
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Accept': 'application/json'
        }
        
        params = {
            'timeMin': start_time.isoformat() + 'Z',
            'timeMax': end_time.isoformat() + 'Z',
            'singleEvents': 'true',
            'orderBy': 'startTime',
            'maxResults': 500
        }
        
        try:
            response = requests.get(
                f"{self.calendar_api_base}/calendars/{calendar_id}/events",
                headers=headers,
                params=params
            )
            response.raise_for_status()
            
            events_data = response.json()
            events = []
            
            for event in events_data.get('items', []):
                # Parse event data
                event_info = self.parse_event(event)
                if event_info:
                    events.append(event_info)
            
            return events, None
            
        except requests.exceptions.RequestException as e:
            return None, f"Failed to fetch events: {str(e)}"
    
    def parse_event(self, event):
        """Parse Google Calendar event into standardized format"""
        try:
            # Skip events without start time
            if 'start' not in event:
                return None
            
            start = event['start']
            end = event['end']
            
            # Handle all-day events
            if 'dateTime' in start:
                start_datetime = datetime.fromisoformat(start['dateTime'].replace('Z', '+00:00'))
                end_datetime = datetime.fromisoformat(end['dateTime'].replace('Z', '+00:00'))
                all_day = False
            else:
                # All-day event
                start_datetime = datetime.fromisoformat(start['date'] + 'T00:00:00')
                end_datetime = datetime.fromisoformat(end['date'] + 'T23:59:59')
                all_day = True
            
            # Categorize event
            title = event.get('summary', 'Untitled Event')
            description = event.get('description', '')
            location = event.get('location', '')
            
            category = self.categorize_teaching_event(title, description)
            
            return {
                'id': event['id'],
                'title': title,
                'description': description,
                'location': location,
                'start_time': start_datetime,
                'end_time': end_datetime,
                'all_day': all_day,
                'category': category,
                'duration_minutes': int((end_datetime - start_datetime).total_seconds() / 60),
                'attendees': len(event.get('attendees', [])),
                'created': datetime.fromisoformat(event['created'].replace('Z', '+00:00')) if 'created' in event else None
            }
            
        except (ValueError, KeyError) as e:
            # Skip events with parsing errors
            return None
    
    def categorize_teaching_event(self, title, description):
        """Categorize calendar events for teacher stress analysis"""
        title_lower = title.lower()
        desc_lower = description.lower()
        combined = f"{title_lower} {desc_lower}"
        
        # Teaching categories
        if any(keyword in combined for keyword in ['class', 'lesson', 'period', 'block', 'teaching', 'lecture', 'instruction']):
            return 'teaching'
        elif any(keyword in combined for keyword in ['meeting', 'conference', 'call', 'discussion', 'team']):
            return 'meeting'
        elif any(keyword in combined for keyword in ['planning', 'prep', 'preparation', 'grading', 'grade']):
            return 'planning'
        elif any(keyword in combined for keyword in ['parent', 'guardian', 'family', 'conference']):
            return 'parent_communication'
        elif any(keyword in combined for keyword in ['training', 'development', 'workshop', 'seminar']):
            return 'professional_development'
        elif any(keyword in combined for keyword in ['duty', 'supervision', 'monitor', 'lunch', 'recess']):
            return 'supervision'
        elif any(keyword in combined for keyword in ['iep', 'special needs', 'accommodation', 'support']):
            return 'special_needs'
        elif any(keyword in combined for keyword in ['break', 'lunch', 'free', 'personal']):
            return 'break'
        else:
            return 'other'
    
    def sync_calendar_data(self):
        """Sync calendar data and save for stress correlation"""
        calendars, error = self.get_calendar_list()
        if error:
            return False, error
        
        all_events = []
        
        # Get events from primary calendar and any teaching-related calendars
        for calendar in calendars:
            if calendar['primary'] or any(keyword in calendar['name'].lower() 
                                        for keyword in ['school', 'class', 'teaching', 'work']):
                events, error = self.get_events(calendar['id'])
                if events:
                    all_events.extend(events)
        
        # Save calendar data
        calendar_data = {
            'last_sync': datetime.now().isoformat(),
            'calendars': calendars,
            'events': all_events,
            'sync_status': 'success'
        }
        
        with open('.google_calendar_data.json', 'w') as f:
            json.dump(calendar_data, f, default=str)
        
        return True, f"Synced {len(all_events)} events from {len(calendars)} calendars"

def display_google_calendar_setup():
    """Display Google Calendar setup interface"""
    st.subheader("🗓️ Google Calendar Integration")
    
    google_cal = GoogleCalendarIntegration()
    
    # Check if already connected
    if google_cal.is_token_valid():
        st.success("✅ Connected to Google Calendar")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🔄 Sync Calendar Data", type="primary", key="sync_calendar_data_main"):
                with st.spinner("Syncing calendar data..."):
                    success, message = google_cal.sync_calendar_data()
                    if success:
                        st.success(message)
                    else:
                        st.error(message)
        
        with col2:
            if st.button("🔌 Disconnect Calendar", key="disconnect_calendar_main"):
                # Remove stored tokens
                if os.path.exists('.google_tokens.json'):
                    os.remove('.google_tokens.json')
                st.success("Disconnected from Google Calendar")
                st.rerun()
        
        # Show calendar status
        try:
            with open('.google_calendar_data.json', 'r') as f:
                calendar_data = json.load(f)
                last_sync = datetime.fromisoformat(calendar_data['last_sync'])
                st.info(f"Last sync: {last_sync.strftime('%Y-%m-%d %H:%M')} - {len(calendar_data['events'])} events")
        except FileNotFoundError:
            st.warning("No calendar data found. Click 'Sync Calendar Data' to fetch events.")
    
    else:
        st.info("Connect your Google Calendar to enable schedule-based stress analysis")
        
        # For production use, we'll use demo/test credentials
        st.markdown("""
        **Google Calendar Connection Status:**
        
        To enable full Google Calendar integration, we need to set up OAuth credentials.
        For now, you can test the Schedule Analysis with demo teacher data.
        """)
        
        # Simplified setup for testing
        if st.button("🧪 Use Demo Calendar Data", key="use_demo_calendar_main"):
            st.info("Using demo teacher schedule for testing. The Schedule Analysis tab will show correlation patterns with generated teaching events.")
            st.success("Demo calendar mode activated!")
        
        # Future OAuth setup
        with st.expander("🔧 Setup OAuth Credentials (Future)"):
            st.markdown("""
            **For full Google Calendar integration:**
            1. Create Google Cloud Project with Calendar API enabled
            2. Configure OAuth 2.0 Client ID with authorized redirect URI
            3. Add your credentials here
            
            **Authorized Redirect URI:** `https://teacherstressmonitor--5000.us-west1.replit.app`
            
            [Google Cloud Console →](https://console.cloud.google.com)
            """)
            
            client_id = st.text_input("Google Client ID:", type="password", help="From Google Cloud Console")
            client_secret = st.text_input("Google Client Secret:", type="password", help="From Google Cloud Console")
            
            if st.button("Save OAuth Credentials", key="save_oauth_creds_main") and client_id and client_secret:
                google_cal.save_credentials(client_id, client_secret)
                st.success("OAuth credentials saved! You can now connect your calendar.")
                st.rerun()
        
        # Connection flow
        if google_cal.client_id and google_cal.client_secret:
            st.markdown("### Connect to Google Calendar")
            
            if st.button("🔗 Connect Google Calendar", type="primary"):
                auth_url, error = google_cal.generate_auth_url()
                if auth_url:
                    st.markdown(f"**[Click here to authorize Google Calendar access]({auth_url})**")
                    st.info("After authorization, copy the authorization code from the URL and paste it below.")
                else:
                    st.error(error)
            
            # Handle authorization callback
            auth_code = st.text_input("Authorization Code:", help="Paste the code from the authorization URL")
            state = st.text_input("State Parameter:", help="Paste the state parameter from the URL")
            
            if st.button("Complete Connection") and auth_code and state:
                with st.spinner("Connecting to Google Calendar..."):
                    success, message = google_cal.exchange_code_for_tokens(auth_code, state)
                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

def get_google_calendar_events():
    """Get Google Calendar events for stress correlation"""
    try:
        with open('.google_calendar_data.json', 'r') as f:
            calendar_data = json.load(f)
            return calendar_data.get('events', [])
    except FileNotFoundError:
        return []