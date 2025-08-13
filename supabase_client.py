"""
Supabase Client for Teacher Stress Monitor - Updated for Profiles Architecture
Handles authentication and data synchronization with proper auth.users integration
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
        """Sign up a new user with analytics consent tracking"""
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
            
            # Sign up with Supabase Auth with automatic URL detection
            response = self.supabase.auth.sign_up({
                "email": email,
                "password": password,
                "options": {
                    "email_redirect_to": url_config.get_auth_redirect_url(),
                    "data": enhanced_user_data
                }
            })
            
            if response.user:
                # Check if user is already confirmed or if confirmation is disabled
                if response.user.email_confirmed_at or not response.user.confirmation_sent_at:
                    # User is confirmed or confirmation is disabled - create profile immediately
                    self._create_user_profile(response.user, enhanced_user_data)
                    return True, "Account created successfully! You can now sign in."
                else:
                    # Email confirmation required but not yet confirmed
                    return True, "Account created! Please check your email to verify your account before signing in."
            else:
                return False, "Failed to create account"
                
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Sign up error: {e}")
            
            # Handle common Supabase auth errors
            if "email_address_invalid" in error_msg:
                return False, "Please enter a valid email address"
            elif "password" in error_msg.lower() and "weak" in error_msg.lower():
                return False, "Password is too weak. Please use at least 6 characters"
            elif "already_registered" in error_msg:
                return False, "This email is already registered. Try signing in instead."
            else:
                return False, f"Sign up failed: {error_msg}"
    
    def sign_in_with_google(self) -> tuple[bool, str]:
        """Sign in with Google OAuth (setup for future implementation)"""
        if not self.is_available():
            return False, "Supabase not configured"
        
        try:
            # Note: This requires additional setup in Supabase dashboard
            # For now, return a helpful message
            return False, "Google OAuth setup pending - use email/password for now"
            
        except Exception as e:
            logger.error(f"Google OAuth error: {e}")
            return False, f"Google sign-in error: {str(e)}"
    
    def sign_in(self, email: str, password: str) -> tuple[bool, str]:
        """Sign in an existing user and track login analytics"""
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
                
                # Log successful sign-in for analytics (if user consented)
                self._log_user_activity("sign_in", {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "method": "email_password"
                })
                
                return True, "Signed in successfully!"
            else:
                return False, "Invalid email or password"
                
        except Exception as e:
            logger.error(f"Sign in error: {e}")
            return False, f"Sign in failed: {str(e)}"
    
    def sign_out(self) -> tuple[bool, str]:
        """Sign out the current user"""
        if not self.is_available():
            return False, "Supabase not configured"
            
        try:
            self.supabase.auth.sign_out()
            self.user = None
            if 'supabase_user' in st.session_state:
                del st.session_state.supabase_user
            return True, "Signed out successfully!"
            
        except Exception as e:
            logger.error(f"Sign out error: {e}")
            return False, f"Sign out failed: {str(e)}"
    
    def delete_user(self, email: str) -> tuple[bool, str]:
        """Delete a user account from Supabase"""
        if not self.is_available():
            return False, "Supabase not configured"
            
        try:
            # First, find the user by email
            result = self.supabase.table("users").select("id").eq("email", email).execute()
            
            if not result.data:
                return False, f"No cloud account found for {email}"
            
            user_id = result.data[0]["id"]
            
            # Delete user data from users table
            self.supabase.table("users").delete().eq("id", user_id).execute()
            
            # Note: Supabase auth users are automatically cleaned up
            # when the associated user record is deleted
            
            return True, f"Cloud account for {email} deleted successfully"
            
        except Exception as e:
            logger.error(f"Delete user error: {e}")
            return False, f"Failed to delete account: {str(e)}"
    
    def get_current_user(self) -> Optional[Dict[str, Any]]:
        """Get current authenticated user - handles both users and profiles table"""
        if not self.is_available() or not self.user:
            return None
            
        try:
            # First try the new profiles table (proper Supabase architecture)
            try:
                result = self.supabase.table("profiles").select("*").eq("id", self.user.id).execute()
                if result.data:
                    logger.info("Using profiles table (proper Supabase auth)")
                    return result.data[0]
            except Exception as e:
                logger.info(f"Profiles table not available: {e}")
            
            # Fallback to old users table (legacy architecture)
            try:
                result = self.supabase.table("users").select("*").eq("id", self.user.id).execute()
                if result.data:
                    logger.info("Using users table (legacy architecture)")
                    return result.data[0]
            except Exception as e:
                logger.error(f"Users table error: {e}")
            
            return None
            
        except Exception as e:
            logger.error(f"Get current user error: {e}")
            return None
    
    def _create_user_profile(self, user, user_data: Dict[str, Any]):
        """Create user profile - tries profiles table first, falls back to users table"""
        try:
            # Basic profile data that should exist in most schemas
            profile_data = {
                "id": user.id,
                "email": user.email,
                "name": user_data.get("name", ""),
                "role": user_data.get("role", "teacher"),
                "analytics_consent": user_data.get("analytics_consent", False),
                "data_sharing_consent": user_data.get("data_sharing_consent", False),
                "created_at": datetime.now(timezone.utc).isoformat()
            }
            
            # Add optional fields if they exist in the data
            if user_data.get("school"):
                profile_data["school"] = user_data["school"]
            if user_data.get("grade_level"):
                profile_data["grade_level"] = user_data["grade_level"]
            
            # Try profiles table first (proper Supabase architecture)
            try:
                self.supabase.table("profiles").insert(profile_data).execute()
                logger.info(f"User profile created in profiles table for {user.email}")
                return
            except Exception as e:
                logger.info(f"Profiles table not available, trying users table: {e}")
            
            # Fallback to users table (legacy)
            self.supabase.table("users").insert(profile_data).execute()
            logger.info(f"User profile created in users table for {user.email}")
            
        except Exception as e:
            logger.error(f"Failed to create user profile: {e}")
    
    def _log_user_activity(self, activity_type: str, activity_data: Dict[str, Any]):
        """Log user activity for analytics (only if user consented)"""
        if not self.is_available() or not self.user:
            return
            
        try:
            # Check if user has consented to analytics
            user_profile = self.get_current_user()
            if not user_profile or not user_profile.get("analytics_consent"):
                return
            
            # Log activity to user_sessions table
            activity_log = {
                "user_id": self.user.id,
                "activity_type": activity_type,
                "activity_data": activity_data,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
            # For now, just log - we'll create the table structure in Phase 1
            logger.info(f"User activity logged: {activity_type} for user {self.user.id}")
            
        except Exception as e:
            logger.error(f"Failed to log user activity: {e}")
    
    def update_analytics_consent(self, user_id: str, analytics_consent: bool, data_sharing_consent: bool) -> tuple[bool, str]:
        """Update user's analytics and data sharing consent - handles both table structures"""
        if not self.is_available():
            return False, "Supabase not configured"
            
        try:
            consent_data = {
                "analytics_consent": analytics_consent,
                "data_sharing_consent": data_sharing_consent,
                "consent_updated_at": datetime.now(timezone.utc).isoformat(),
                "updated_at": datetime.now(timezone.utc).isoformat()
            }
            
            # Try profiles table first (proper Supabase architecture)
            try:
                result = self.supabase.table("profiles").update(consent_data).eq("id", user_id).execute()
                if result.data:
                    logger.info("Consent updated in profiles table")
                    return True, "Consent preferences updated successfully"
            except Exception as e:
                logger.info(f"Profiles table update failed, trying users table: {e}")
            
            # Fallback to users table (legacy)
            result = self.supabase.table("users").update(consent_data).eq("id", user_id).execute()
            logger.info("Consent updated in users table")
            return True, "Consent preferences updated successfully"
            
        except Exception as e:
            logger.error(f"Failed to update consent: {e}")
            return False, f"Failed to update consent: {str(e)}"
    
    def sync_stress_readings(self, stress_data: List[Dict[str, Any]]) -> tuple[bool, str]:
        """Sync stress readings to Supabase - handles both old and new table structure"""
        if not self.is_available() or not self.user:
            return False, "Not authenticated"
            
        try:
            # Prepare data for insertion
            supabase_data = []
            for reading in stress_data:
                supabase_data.append({
                    "user_id": self.user.id,
                    "stress_level": reading.get("stress_level"),
                    "heart_rate": reading.get("heart_rate"),
                    "hrv": reading.get("hrv"),
                    "timestamp": reading.get("timestamp", datetime.now(timezone.utc).isoformat()),
                    "source": reading.get("source", "manual")
                })
            
            # Insert data using upsert to handle duplicates
            result = self.supabase.table("stress_readings").upsert(supabase_data).execute()
            
            if result.data:
                return True, f"Synced {len(result.data)} stress readings"
            return False, "No data was synced"
            
        except Exception as e:
            logger.error(f"Sync stress readings error: {e}")
            return False, f"Sync failed: {str(e)}"
    
    def get_stress_readings(self, days: int = 30) -> List[Dict[str, Any]]:
        """Get stress readings from Supabase"""
        if not self.is_available() or not self.user:
            return []
            
        try:
            # Get readings from last N days
            cutoff_date = (datetime.now(timezone.utc) - 
                          timedelta(days=days)).isoformat()
            
            result = self.supabase.table("stress_readings") \
                .select("*") \
                .eq("user_id", self.user.id) \
                .gte("timestamp", cutoff_date) \
                .order("timestamp", desc=True) \
                .execute()
            
            return result.data if result.data else []
            
        except Exception as e:
            logger.error(f"Get stress readings error: {e}")
            return []
    
    def sync_journal_entries(self, journal_data: List[Dict[str, Any]]) -> tuple[bool, str]:
        """Sync journal entries to Supabase"""
        if not self.is_available() or not self.user:
            return False, "Not authenticated"
            
        try:
            supabase_data = []
            for entry in journal_data:
                supabase_data.append({
                    "user_id": self.user.id,
                    "content": entry.get("content"),
                    "stress_level": entry.get("stress_level"),
                    "ai_analysis": entry.get("ai_analysis", {}),
                    "timestamp": entry.get("timestamp", datetime.now(timezone.utc).isoformat())
                })
            
            result = self.supabase.table("journal_entries").upsert(supabase_data).execute()
            
            if result.data:
                return True, f"Synced {len(result.data)} journal entries"
            return False, "No data was synced"
            
        except Exception as e:
            logger.error(f"Sync journal entries error: {e}")
            return False, f"Sync failed: {str(e)}"
    
    def get_journal_entries(self, days: int = 30) -> List[Dict[str, Any]]:
        """Get journal entries from Supabase"""
        if not self.is_available() or not self.user:
            return []
            
        try:
            cutoff_date = (datetime.now(timezone.utc) - 
                          timedelta(days=days)).isoformat()
            
            result = self.supabase.table("journal_entries") \
                .select("*") \
                .eq("user_id", self.user.id) \
                .gte("timestamp", cutoff_date) \
                .order("timestamp", desc=True) \
                .execute()
            
            return result.data if result.data else []
            
        except Exception as e:
            logger.error(f"Get journal entries error: {e}")
            return []
    
    def verify_tables_exist(self) -> tuple[bool, str]:
        """Verify that required tables exist in the database"""
        if not self.is_available():
            return False, "Supabase not configured"
            
        try:
            # Try to query each table to see if it exists
            required_tables = [
                "users", "stress_readings", "journal_entries", 
                "recommendations", "calendar_events", "coach_assignments"
            ]
            
            existing_tables = []
            for table in required_tables:
                try:
                    # Simple query to check if table exists
                    result = self.supabase.table(table).select("*").limit(1).execute()
                    existing_tables.append(table)
                except Exception:
                    pass  # Table doesn't exist or no access
            
            if len(existing_tables) == len(required_tables):
                return True, f"All {len(existing_tables)} tables exist and accessible"
            else:
                missing = set(required_tables) - set(existing_tables)
                return False, f"Missing tables: {', '.join(missing)}. Please create them manually in Supabase dashboard."
            
        except Exception as e:
            logger.error(f"Verify tables error: {e}")
            return False, f"Failed to verify tables: {str(e)}"


# Global instance
supabase_manager = SupabaseManager()

def get_supabase_manager() -> SupabaseManager:
    """Get the global Supabase manager instance"""
    return supabase_manager