"""
Authentication Manager for Teacher Stress Monitor
Handles user authentication, registration, and session management
with hybrid fallback to local storage when Supabase is unavailable
"""

import streamlit as st
import json
import os
from datetime import datetime
from typing import Dict, Optional, Any
from supabase_client import get_supabase_manager
import uuid
import hashlib

LOCAL_USERS_FILE = "local_users.json"

class AuthManager:
    def __init__(self):
        self.supabase = get_supabase_manager()
        
    def display_auth_interface(self):
        """Display authentication interface with sign up/in options"""
        st.title("🔆 Teacher Stress Monitor")
        
        # Check if user is already authenticated
        current_user = self.get_current_user()
        if current_user:
            self.display_user_dashboard(current_user)
            return
        
        # Show authentication options
        auth_tab1, auth_tab2 = st.tabs(["Sign In", "Sign Up"])
        
        with auth_tab1:
            self.display_sign_in()
            
        with auth_tab2:
            self.display_sign_up()
    
    def display_sign_in(self):
        """Display sign in form"""
        st.subheader("Sign In to Your Account")
        
        with st.form("sign_in_form"):
            email = st.text_input("Email", placeholder="your-email@school.edu")
            password = st.text_input("Password", type="password")
            
            submitted = st.form_submit_button("Sign In", type="primary")
            
            if submitted:
                if email and password:
                    self.authenticate_user(email, password)
                else:
                    st.error("Please enter both email and password")
    
    def display_sign_up(self):
        """Display sign up form"""
        st.subheader("Create Your Account")
        
        with st.form("sign_up_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Full Name", placeholder="Jane Smith")
                email = st.text_input("Email", placeholder="jane.smith@school.edu")
                password = st.text_input("Password", type="password")
                
            with col2:
                school = st.text_input("School/Organization", placeholder="Springfield Elementary")
                grade_level = st.selectbox(
                    "Grade Level/Subject",
                    ["K-2", "3-5", "6-8", "9-12", "Special Education", "Administration", "Other"]
                )
                role = st.selectbox("Role", ["teacher", "coach", "administrator"])
            
            submitted = st.form_submit_button("Create Account", type="primary")
            
            if submitted:
                if email and password and name:
                    user_data = {
                        "name": name,
                        "school": school,
                        "grade_level": grade_level,
                        "role": role
                    }
                    self.register_user(email, password, user_data)
                else:
                    st.error("Please fill in all required fields (Name, Email, Password)")
    
    def display_user_dashboard(self, user: Dict[str, Any]):
        """Display user dashboard when authenticated"""
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            st.write(f"Welcome back, **{user.get('name', 'User')}**!")
            if user.get('school'):
                st.write(f"📍 {user['school']}")
                
        with col2:
            if user.get('role') == 'coach':
                st.write("👥 Coach Dashboard")
            elif user.get('role') == 'administrator':
                st.write("🏫 Administrator")
            else:
                st.write("👨‍🏫 Teacher")
                
        with col3:
            if st.button("Sign Out", type="secondary"):
                self.sign_out_user()
                st.rerun()
        
        # Show sync status
        if self.supabase.is_available():
            st.success("🔄 Cloud sync enabled")
        else:
            st.info("💾 Local mode - data stored locally")
    
    def authenticate_user(self, email: str, password: str):
        """Authenticate user with Supabase or local fallback"""
        # Try Supabase first
        if self.supabase.is_available():
            success, message = self.supabase.sign_in(email, password)
            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)
                # Try local fallback
                if self.authenticate_local(email, password):
                    st.info("Signed in locally - will sync when cloud is available")
                    st.rerun()
        else:
            # Use local authentication
            if self.authenticate_local(email, password):
                st.success("Signed in locally")
                st.rerun()
            else:
                st.error("Invalid email or password")
    
    def register_user(self, email: str, password: str, user_data: Dict[str, Any]):
        """Register new user with Supabase or local fallback"""
        # Try Supabase first
        if self.supabase.is_available():
            success, message = self.supabase.sign_up(email, password, user_data)
            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)
                # Offer local registration as fallback
                if st.button("Register Locally Instead"):
                    if self.register_local(email, password, user_data):
                        st.success("Account created locally - will sync when cloud is available")
                        st.rerun()
        else:
            # Use local registration
            if self.register_local(email, password, user_data):
                st.success("Account created locally")
                st.rerun()
            else:
                st.error("Failed to create local account")
    
    def authenticate_local(self, email: str, password: str) -> bool:
        """Authenticate user locally using JSON file"""
        try:
            if not os.path.exists(LOCAL_USERS_FILE):
                return False
                
            with open(LOCAL_USERS_FILE, 'r') as f:
                users = json.load(f)
            
            # Hash password for comparison
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            
            for user in users:
                if user['email'] == email and user['password_hash'] == password_hash:
                    # Store user in session state
                    st.session_state.local_user = user
                    return True
            
            return False
            
        except Exception as e:
            st.error(f"Local authentication error: {e}")
            return False
    
    def register_local(self, email: str, password: str, user_data: Dict[str, Any]) -> bool:
        """Register user locally using JSON file"""
        try:
            # Load existing users
            users = []
            if os.path.exists(LOCAL_USERS_FILE):
                with open(LOCAL_USERS_FILE, 'r') as f:
                    users = json.load(f)
            
            # Check if email already exists
            for user in users:
                if user['email'] == email:
                    st.error("Email already registered")
                    return False
            
            # Create new user
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            new_user = {
                "id": str(uuid.uuid4()),
                "email": email,
                "password_hash": password_hash,
                "name": user_data.get("name"),
                "school": user_data.get("school"),
                "grade_level": user_data.get("grade_level"),
                "role": user_data.get("role", "teacher"),
                "created_at": datetime.now().isoformat()
            }
            
            users.append(new_user)
            
            # Save to file
            with open(LOCAL_USERS_FILE, 'w') as f:
                json.dump(users, f, indent=2)
            
            # Store user in session state
            st.session_state.local_user = new_user
            return True
            
        except Exception as e:
            st.error(f"Local registration error: {e}")
            return False
    
    def get_current_user(self) -> Optional[Dict[str, Any]]:
        """Get current authenticated user from Supabase or local storage"""
        # Check Supabase user first
        if self.supabase.is_available():
            user = self.supabase.get_current_user()
            if user:
                return user
        
        # Check local user
        if hasattr(st.session_state, 'local_user') and st.session_state.local_user:
            return st.session_state.local_user
        
        return None
    
    def sign_out_user(self):
        """Sign out current user"""
        # Sign out from Supabase
        if self.supabase.is_available():
            self.supabase.sign_out()
        
        # Clear local session
        if 'local_user' in st.session_state:
            del st.session_state.local_user
        if 'supabase_user' in st.session_state:
            del st.session_state.supabase_user
    
    def is_authenticated(self) -> bool:
        """Check if user is authenticated"""
        return self.get_current_user() is not None
    
    def get_user_id(self) -> Optional[str]:
        """Get current user ID"""
        user = self.get_current_user()
        return user.get('id') if user else None


# Global instance
auth_manager = AuthManager()

def get_auth_manager() -> AuthManager:
    """Get the global auth manager instance"""
    return auth_manager