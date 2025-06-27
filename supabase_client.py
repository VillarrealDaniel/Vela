"""
Supabase Client and Database Management for Teacher Stress Monitor
Handles authentication, database operations, and real-time sync
"""

import os
import json
import streamlit as st
from supabase import create_client, Client
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Any
import uuid
import logging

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
        """Sign up a new user"""
        if not self.is_available():
            return False, "Supabase not configured"
            
        try:
            # Sign up with Supabase Auth
            response = self.supabase.auth.sign_up({
                "email": email,
                "password": password
            })
            
            if response.user:
                # Create user profile in users table
                user_profile = {
                    "id": response.user.id,
                    "email": email,
                    "name": user_data.get("name", ""),
                    "school": user_data.get("school", ""),
                    "grade_level": user_data.get("grade_level", ""),
                    "role": user_data.get("role", "teacher"),
                    "created_at": datetime.now(timezone.utc).isoformat()
                }
                
                result = self.supabase.table("users").insert(user_profile).execute()
                
                if result.data:
                    self.user = response.user
                    st.session_state.supabase_user = response.user
                    return True, "Account created successfully! Please check your email to verify your account."
                else:
                    return False, "Failed to create user profile"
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
    
    def get_current_user(self) -> Optional[Dict[str, Any]]:
        """Get current authenticated user"""
        if not self.is_available() or not self.user:
            return None
            
        try:
            # Get user profile from users table
            result = self.supabase.table("users").select("*").eq("id", self.user.id).execute()
            if result.data:
                return result.data[0]
            return None
            
        except Exception as e:
            logger.error(f"Get user error: {e}")
            return None
    
    def sync_stress_readings(self, stress_data: List[Dict[str, Any]]) -> tuple[bool, str]:
        """Sync stress readings to Supabase"""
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
    
    def setup_database_schema(self) -> tuple[bool, str]:
        """Set up database schema with tables and policies"""
        if not self.is_available():
            return False, "Supabase not configured"
            
        try:
            # Enable UUID extension
            self.supabase.rpc('exec_sql', {'sql': 'CREATE EXTENSION IF NOT EXISTS "uuid-ossp";'}).execute()
            
            # Create users table
            users_sql = """
            CREATE TABLE IF NOT EXISTS users (
              id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
              email text NOT NULL UNIQUE,
              name text,
              school text,
              grade_level text,
              role text DEFAULT 'teacher',
              created_at timestamp DEFAULT now()
            );
            """
            self.supabase.rpc('exec_sql', {'sql': users_sql}).execute()
            
            # Create other tables
            tables_sql = """
            CREATE TABLE IF NOT EXISTS stress_readings (
              id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
              user_id uuid REFERENCES users(id) ON DELETE CASCADE,
              stress_level int,
              heart_rate int,
              hrv int,
              timestamp timestamptz DEFAULT now(),
              source text
            );
            
            CREATE TABLE IF NOT EXISTS journal_entries (
              id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
              user_id uuid REFERENCES users(id) ON DELETE CASCADE,
              content text,
              stress_level int,
              ai_analysis jsonb,
              timestamp timestamptz DEFAULT now()
            );
            
            CREATE TABLE IF NOT EXISTS recommendations (
              id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
              user_id uuid REFERENCES users(id) ON DELETE CASCADE,
              technique_id text,
              effectiveness_rating int,
              used_at timestamp
            );
            
            CREATE TABLE IF NOT EXISTS calendar_events (
              id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
              user_id uuid REFERENCES users(id) ON DELETE CASCADE,
              title text,
              start_time timestamptz,
              end_time timestamptz,
              category text,
              source text
            );
            
            CREATE TABLE IF NOT EXISTS coach_assignments (
              coach_id uuid REFERENCES users(id) ON DELETE CASCADE,
              teacher_id uuid REFERENCES users(id) ON DELETE CASCADE,
              permissions text,
              created_at timestamp DEFAULT now(),
              PRIMARY KEY (coach_id, teacher_id)
            );
            """
            self.supabase.rpc('exec_sql', {'sql': tables_sql}).execute()
            
            return True, "Database schema created successfully"
            
        except Exception as e:
            logger.error(f"Setup database error: {e}")
            return False, f"Failed to setup database: {str(e)}"


# Global instance
supabase_manager = SupabaseManager()

def get_supabase_manager() -> SupabaseManager:
    """Get the global Supabase manager instance"""
    return supabase_manager