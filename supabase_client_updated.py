"""
Updated Supabase Client for Profiles-Based Architecture
Handles authentication with proper auth.users integration
"""

import os
import json
import streamlit as st
from supabase import create_client, Client
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Any
import uuid
import logging
from url_config import url_config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SupabaseManager:
    def __init__(self):
        self.supabase: Optional[Client] = None
        self.user = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Supabase client with environment variables"""
        try:
            url = os.environ.get('SUPABASE_URL')
            key = os.environ.get('SUPABASE_ANON_KEY')
            
            if url and key:
                self.supabase = create_client(url, key)
                logger.info("Supabase client initialized successfully")
                
                # Check if user is already authenticated
                if hasattr(st.session_state, 'supabase_user') and st.session_state.supabase_user:
                    self.user = st.session_state.supabase_user
                    
            else:
                logger.warning("Supabase credentials not found in environment")
                
        except Exception as e:
            logger.error(f"Failed to initialize Supabase client: {e}")
    
    def is_available(self) -> bool:
        """Check if Supabase is available and configured"""
        return self.supabase is not None
    
    def sign_up(self, email: str, password: str, user_data: Dict[str, Any]) -> tuple[bool, str]:
        """Sign up a new user with automatic profile creation"""
        if not self.is_available():
            return False, "Supabase not configured"
            
        try:
            # Add analytics consent and registration timestamp to user data
            enhanced_user_data = {
                **user_data,
                "analytics_consent": user_data.get("analytics_consent", False),
                "data_sharing_consent": user_data.get("data_sharing_consent", False),
                "registration_source": "teacher_wellness_app",
                "registration_timestamp": datetime.now(timezone.utc).isoformat()
            }
            
            # Sign up with Supabase Auth - profile will be auto-created by trigger
            response = self.supabase.auth.sign_up({
                "email": email,
                "password": password,
                "options": {
                    "email_redirect_to": url_config.get_auth_redirect_url(),
                    "data": enhanced_user_data
                }
            })
            
            if response.user:
                # Update the auto-created profile with additional data
                profile_data = {
                    "school": user_data.get("school"),
                    "grade_level": user_data.get("grade_level"),
                    "role": user_data.get("role", "teacher"),
                    "analytics_consent": user_data.get("analytics_consent", False),
                    "data_sharing_consent": user_data.get("data_sharing_consent", False)
                }
                
                # Update profile with additional fields
                self.supabase.table("profiles").update(profile_data).eq("id", response.user.id).execute()
                
                return True, "Account created successfully! Please check your email to verify your account."
            else:
                return False, "Failed to create account"
                
        except Exception as e:
            logger.error(f"Sign up error: {e}")
            return False, f"Sign up failed: {str(e)}"
    
    def sign_in(self, email: str, password: str) -> tuple[bool, str]:
        """Sign in an existing user"""
        if not self.is_available():
            return False, "Supabase not configured"
            
        try:
            response = self.supabase.auth.sign_in_with_password({
                "email": email,
                "password": password
            })
            
            if response.user:
                self.user = response.user
                st.session_state.supabase_user = response.user
                
                # Get user profile data
                profile_response = self.supabase.table("profiles").select("*").eq("id", response.user.id).execute()
                
                if profile_response.data:
                    st.session_state.user_profile = profile_response.data[0]
                
                return True, "Signed in successfully!"
            else:
                return False, "Invalid credentials"
                
        except Exception as e:
            logger.error(f"Sign in error: {e}")
            return False, f"Sign in failed: {str(e)}"
    
    def sign_out(self):
        """Sign out the current user"""
        if not self.is_available():
            return
            
        try:
            self.supabase.auth.sign_out()
            self.user = None
            
            # Clear session state
            if 'supabase_user' in st.session_state:
                del st.session_state.supabase_user
            if 'user_profile' in st.session_state:
                del st.session_state.user_profile
                
        except Exception as e:
            logger.error(f"Sign out error: {e}")
    
    def get_current_user(self) -> Optional[Dict[str, Any]]:
        """Get current authenticated user with profile data"""
        if not self.is_available() or not self.user:
            return None
            
        try:
            # Get profile data from profiles table
            if hasattr(st.session_state, 'user_profile') and st.session_state.user_profile:
                return st.session_state.user_profile
            
            # Fetch from database if not in session
            response = self.supabase.table("profiles").select("*").eq("id", self.user.id).execute()
            
            if response.data:
                profile = response.data[0]
                st.session_state.user_profile = profile
                return profile
                
            return None
            
        except Exception as e:
            logger.error(f"Get current user error: {e}")
            return None
    
    def sync_stress_readings(self, readings: List[Dict[str, Any]]) -> bool:
        """Sync stress readings to new table"""
        if not self.is_available() or not self.user:
            return False
            
        try:
            # Prepare readings for new schema
            processed_readings = []
            for reading in readings:
                processed_reading = {
                    "user_id": self.user.id,
                    "stress_level": reading.get("stress_level"),
                    "heart_rate": reading.get("heart_rate"),
                    "source": reading.get("source", "manual"),
                    "recorded_at": reading.get("timestamp", datetime.now(timezone.utc).isoformat()),
                    "timestamp": reading.get("timestamp", datetime.now(timezone.utc).isoformat())
                }
                processed_readings.append(processed_reading)
            
            # Insert into new table
            response = self.supabase.table("stress_readings_new").insert(processed_readings).execute()
            
            if response.data:
                logger.info(f"Synced {len(response.data)} stress readings")
                return True
            else:
                logger.error("Failed to sync stress readings")
                return False
                
        except Exception as e:
            logger.error(f"Sync stress readings error: {e}")
            return False
    
    def sync_journal_entries(self, entries: List[Dict[str, Any]]) -> bool:
        """Sync journal entries to new table"""
        if not self.is_available() or not self.user:
            return False
            
        try:
            # Prepare entries for new schema
            processed_entries = []
            for entry in entries:
                processed_entry = {
                    "user_id": self.user.id,
                    "entry_type": entry.get("entry_type", "daily"),
                    "journal_text": entry.get("content", ""),
                    "stress_level": entry.get("stress_level"),
                    "stressors": entry.get("stressors"),
                    "strategies_used": entry.get("strategies_used", []),
                    "recorded_at": entry.get("timestamp", datetime.now(timezone.utc).isoformat()),
                    "ai_analysis": entry.get("ai_analysis", {})
                }
                processed_entries.append(processed_entry)
            
            # Insert into new table
            response = self.supabase.table("journal_entries_new").insert(processed_entries).execute()
            
            if response.data:
                logger.info(f"Synced {len(response.data)} journal entries")
                return True
            else:
                logger.error("Failed to sync journal entries")
                return False
                
        except Exception as e:
            logger.error(f"Sync journal entries error: {e}")
            return False
    
    def get_stress_readings(self, days: int = 7) -> List[Dict[str, Any]]:
        """Get recent stress readings from new table"""
        if not self.is_available() or not self.user:
            return []
            
        try:
            cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
            
            response = self.supabase.table("stress_readings_new")\
                .select("*")\
                .eq("user_id", self.user.id)\
                .gte("timestamp", cutoff_date.isoformat())\
                .order("timestamp", desc=True)\
                .execute()
            
            return response.data if response.data else []
            
        except Exception as e:
            logger.error(f"Get stress readings error: {e}")
            return []
    
    def get_journal_entries(self, days: int = 30) -> List[Dict[str, Any]]:
        """Get recent journal entries from new table"""
        if not self.is_available() or not self.user:
            return []
            
        try:
            cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
            
            response = self.supabase.table("journal_entries_new")\
                .select("*")\
                .eq("user_id", self.user.id)\
                .gte("recorded_at", cutoff_date.isoformat())\
                .order("recorded_at", desc=True)\
                .execute()
            
            return response.data if response.data else []
            
        except Exception as e:
            logger.error(f"Get journal entries error: {e}")
            return []
    
    def get_dashboard_summary(self) -> Optional[Dict[str, Any]]:
        """Get dashboard summary using secure function"""
        if not self.is_available() or not self.user:
            return None
            
        try:
            response = self.supabase.rpc("get_user_dashboard_summary_new", {
                "user_uuid": self.user.id
            }).execute()
            
            if response.data and len(response.data) > 0:
                return response.data[0]
            else:
                return None
                
        except Exception as e:
            logger.error(f"Get dashboard summary error: {e}")
            return None

# Global instance
_supabase_manager = None

def get_supabase_manager() -> SupabaseManager:
    """Get or create the global Supabase manager instance"""
    global _supabase_manager
    if _supabase_manager is None:
        _supabase_manager = SupabaseManager()
    return _supabase_manager