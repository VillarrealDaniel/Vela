"""
Authentication Manager for Teacher Stress Monitor
Handles user authentication, registration, and session management
with hybrid fallback to local storage when Supabase is unavailable
"""

import streamlit as st
import json
import os
import logging
from datetime import datetime
from typing import Dict, Optional, Any
from supabase_client import get_supabase_manager
from url_config import url_config
import uuid
import hashlib

logger = logging.getLogger(__name__)

LOCAL_USERS_FILE = "local_users.json"

class AuthManager:
    def __init__(self):
        self.supabase = get_supabase_manager()
        
    def display_auth_interface(self):
        """Display authentication interface with sign up/in options"""
        st.title("🔆 Teacher Stress Monitor")
        
        # Handle email confirmation callback
        query_params = st.query_params
        if any(param in query_params for param in ['access_token', 'refresh_token', 'code', 'token_type']):
            self.handle_email_confirmation()
        
        # Check if user is already authenticated
        current_user = self.get_current_user()
        if current_user:
            # User is authenticated - automatically proceed to main app
            st.session_state.show_main_app = True
            st.success(f"Welcome back, {current_user.get('name', 'User')}!")
            st.info("Redirecting to your dashboard...")
            st.rerun()
            return
        
        # Check if user is authenticated but missing profile
        if self.supabase.is_available() and self.supabase.user and not current_user:
            # Add bypass option to prevent infinite loops
            if st.session_state.get('skip_profile_completion', False):
                # Create a minimal local profile to bypass this check
                self.create_minimal_local_profile()
                st.success("Profile bypass activated - you can now access the app!")
                st.rerun()
                return
            self.display_complete_profile()
            return
        
        # Recommend local accounts for easier setup
        st.info("💡 **Quick Start**: Use 'Create Local Account' below for immediate access without email verification")
        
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
            
            col1, col2, col3 = st.columns(3)
            with col1:
                local_signin = st.form_submit_button("Sign In (Local)", type="primary")
            with col2:
                cloud_signin = st.form_submit_button("Sign In (Cloud)", type="secondary")
            with col3:
                reset_account = st.form_submit_button("Reset Cloud Account", help="Delete and recreate your cloud account")
                
        # Handle form submissions
        if cloud_signin or local_signin or reset_account:
            if email and password:
                if local_signin:
                    if self.authenticate_local(email, password):
                        st.success("Signed in successfully!")
                        # Force clear any cached states
                        st.cache_data.clear()
                        st.cache_resource.clear()
                        st.rerun()
                    else:
                        st.error("Invalid email or password. Try 'Forgot Local Password?' to reset.")
                elif cloud_signin:
                    self.authenticate_user(email, password)
            elif reset_account and email:
                self.reset_cloud_account(email)
            elif not email:
                st.error("Please enter your email address")
            else:
                st.error("Please enter both email and password")
        
        # Add password reset option for local accounts
        if st.button("Forgot Local Password?"):
            st.session_state.show_password_reset = True
            
        if st.session_state.get('show_password_reset', False):
            self.display_password_reset()
    
    def display_complete_profile(self):
        """Display profile completion form for authenticated users without profiles"""
        st.title("🔆 Complete Your Profile")
        st.info("You're signed in! Please complete your profile to access all features.")
        
        # Add bypass button to escape the loop
        col1, col2 = st.columns([3, 1])
        with col2:
            if st.button("Skip for Now", help="Continue without completing profile", type="secondary"):
                st.session_state.skip_profile_completion = True
                st.rerun()
        
        with st.form("complete_profile_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Full Name", placeholder="Daniel Martinez")
                school = st.text_input("School/Organization", placeholder="Springfield Elementary")
                
            with col2:
                grade_level = st.selectbox(
                    "Grade Level/Subject",
                    ["K-2", "3-5", "6-8", "9-12", "Special Education", "Administration", "Other"]
                )
                role = st.selectbox("Role", ["teacher", "coach", "administrator"])
            
            # Consent checkboxes
            st.markdown("---")
            st.markdown("**📊 Help Us Improve the App (Optional)**")
            col1, col2 = st.columns(2)
            with col1:
                analytics_consent = st.checkbox(
                    "Allow usage analytics to help improve stress management features",
                    value=True
                )
            with col2:
                data_sharing_consent = st.checkbox(
                    "Allow anonymized data to be used for teacher wellness research",
                    value=False
                )
            
            submitted = st.form_submit_button("Complete Profile", type="primary")
            
            if submitted:
                if name and school:
                    user_data = {
                        "name": name,
                        "school": school,
                        "grade_level": grade_level,
                        "role": role,
                        "analytics_consent": analytics_consent,
                        "data_sharing_consent": data_sharing_consent
                    }
                    
                    # Create the profile for the authenticated user
                    try:
                        self.supabase._create_user_profile(self.supabase.user, user_data)
                        st.success("Profile completed successfully!")
                        st.rerun()
                    except Exception as e:
                        st.error("Cloud profile creation failed. Creating local account instead...")
                        
                        # Fall back to local account with the same data
                        user_data_with_email = {
                            **user_data,
                            "email": self.supabase.user.email
                        }
                        
                        # Sign out from cloud and create local account
                        self.supabase.sign_out()
                        
                        if self.create_local_user(self.supabase.user.email, "temp_password", user_data_with_email):
                            # Set up local session
                            st.session_state.authenticated = True
                            st.session_state.auth_type = "local"
                            st.session_state.current_user = user_data_with_email
                            
                            st.success("Local account created successfully! You can now access the app.")
                            st.info("You can change your password in Settings if needed.")
                            st.rerun()
                        else:
                            st.error("Failed to create both cloud and local accounts. Please try signing up again.")
                else:
                    st.error("Please fill in your name and school.")
    
    def display_sign_up(self):
        """Display sign up form"""
        st.subheader("Create Your Account")
        
        # Show info about local vs cloud accounts
        st.markdown("""
        **Account Types:**
        - **Local Account** (Recommended): Instant access, no email verification needed
        - **Cloud Account**: Requires email verification but enables sync across devices
        """)
        
        if self.supabase.is_available():
            st.warning("⚠️ Cloud accounts require email verification and may redirect to external pages")
        else:
            st.info("Cloud sync unavailable. Local accounts only.")
        
        with st.form("sign_up_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Full Name", placeholder="Jane Smith")
                email = st.text_input("Email", placeholder="jane.smith@school.edu")
                password = st.text_input("Password", type="password", help="Minimum 6 characters")
                
            with col2:
                school = st.text_input("School/Organization", placeholder="Springfield Elementary")
                grade_level = st.selectbox(
                    "Grade Level/Subject",
                    ["K-2", "3-5", "6-8", "9-12", "Special Education", "Administration", "Other"]
                )
                role = st.selectbox("Role", ["teacher", "coach", "administrator"])
            
            # Consent checkboxes for data collection
            st.markdown("---")
            st.markdown("**📊 Help Us Improve the App (Optional)**")
            col1, col2 = st.columns(2)
            with col1:
                analytics_consent = st.checkbox(
                    "Allow usage analytics to help improve stress management features",
                    value=True,
                    help="We'll track which tools you use most to make better recommendations"
                )
            with col2:
                data_sharing_consent = st.checkbox(
                    "Allow anonymized data to be used for teacher wellness research",
                    value=False,
                    help="Your personal information stays private, but patterns help other educators"
                )
            
            col1, col2, col3 = st.columns(3)
            with col1:
                local_signup = st.form_submit_button("Create Local Account", type="primary")
            with col2:
                cloud_signup = st.form_submit_button("Create Cloud Account", type="secondary") 
            with col3:
                google_signup = st.form_submit_button("🔍 Google", disabled=True, help="Google OAuth coming soon")
            
            if cloud_signup or local_signup:
                if email and password and name:
                    if len(password) < 6:
                        st.error("Password must be at least 6 characters long")
                    else:
                        user_data = {
                            "name": name,
                            "school": school,
                            "grade_level": grade_level,
                            "role": role,
                            "analytics_consent": analytics_consent,
                            "data_sharing_consent": data_sharing_consent
                        }
                        if local_signup:
                            if self.register_local(email, password, user_data):
                                st.success("Local account created successfully!")
                                st.rerun()
                            else:
                                st.error("Failed to create local account")
                        else:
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
        
        st.markdown("---")
        st.info("✅ Authentication successful! Navigate to other tabs to access all Teacher Stress Monitor features.")
        
        # Show sync status
        if self.supabase.is_available():
            st.success("🔄 Cloud sync enabled")
        else:
            st.info("💾 Local mode - data stored locally")
    
    def authenticate_user(self, email: str, password: str):
        """Authenticate user with Supabase"""
        if not self.supabase.is_available():
            st.error("Cloud sign in unavailable. Please try signing in locally.")
            return
            
        success, message = self.supabase.sign_in(email, password)
        if success:
            st.success(message)
            st.rerun()
        else:
            st.error(message)
            if "credentials" in message.lower():
                st.info("Double-check your email and password, or try signing in locally if you created a local account.")
    
    def register_user(self, email: str, password: str, user_data: Dict[str, Any]):
        """Register new user with Supabase"""
        if not self.supabase.is_available():
            st.error("Cloud registration unavailable. Please try creating a local account.")
            return
            
        success, message = self.supabase.sign_up(email, password, user_data)
        if success:
            st.success(message)
            if "check your email" in message.lower():
                st.warning("⚠️ Email delivery can be unreliable. If you don't receive the email in 2-3 minutes:")
                st.info("💡 **Recommended**: Create a local account instead for immediate access")
            else:
                st.rerun()
        else:
            st.error(message)
            if "email" in message.lower() or "confirm" in message.lower():
                st.info("💡 Try creating a local account if you don't want to use email confirmation.")
    
    def reset_cloud_account(self, email: str):
        """Reset cloud account by deleting it from Supabase"""
        st.markdown("---")
        st.subheader("🔄 Reset Cloud Account")
        st.warning(f"⚠️ This will permanently delete the cloud account for **{email}** and all associated data!")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("⚠️ Yes, Delete My Cloud Account", type="secondary", key="confirm_delete"):
                try:
                    if self.supabase.is_available():
                        with st.spinner("Deleting cloud account..."):
                            # Try to delete the user from Supabase
                            success, message = self.supabase.delete_user(email)
                            if success:
                                st.success(f"✅ Cloud account for **{email}** has been deleted successfully!")
                                st.info("🆕 You can now create a new cloud account with the same email address by going to the 'Sign Up' tab.")
                                st.balloons()
                            else:
                                st.error(f"❌ Failed to delete cloud account: {message}")
                                if "not found" in message.lower():
                                    st.info("💡 No cloud account found with this email. You can create a new one in the 'Sign Up' tab.")
                                else:
                                    st.info("🔧 Try creating a local account instead, or check the email address.")
                    else:
                        st.error("❌ Cloud service unavailable. Cannot reset cloud account.")
                        st.info("🔧 Try again later or create a local account.")
                except Exception as e:
                    st.error(f"❌ Error resetting cloud account: {e}")
                    st.info("🔧 Try creating a local account instead.")
        
        with col2:
            if st.button("Cancel", key="cancel_delete"):
                st.info("Cloud account reset cancelled.")
                st.rerun()
    
    def authenticate_local(self, email: str, password: str) -> bool:
        """Authenticate user locally using JSON file"""
        try:
            LOCAL_USERS_FILE = "local_users.json"
            if not os.path.exists(LOCAL_USERS_FILE):
                st.error("No local users file found")
                return False
                
            with open(LOCAL_USERS_FILE, 'r') as f:
                users = json.load(f)
            
            # Hash password for comparison
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            
            for user in users:
                if user['email'] == email and user['password_hash'] == password_hash:
                    # Store user in session state with explicit assignment
                    st.session_state['authenticated'] = True
                    st.session_state['current_user'] = user
                    st.session_state['auth_type'] = 'local'
                    # Also set legacy format for compatibility
                    st.session_state['local_user'] = user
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
        # Check authenticated session first
        if st.session_state.get('authenticated', False) and st.session_state.get('current_user'):
            return st.session_state.current_user
        
        # Check legacy local user
        if hasattr(st.session_state, 'local_user') and st.session_state.local_user:
            return st.session_state.local_user
        
        # Check Supabase user
        if self.supabase.is_available() and self.supabase.user:
            user_profile = self.supabase.get_current_user()
            
            # If user is authenticated but profile doesn't exist, create it
            if not user_profile and self.supabase.user:
                try:
                    # Create basic profile for existing authenticated user
                    self.supabase._create_user_profile(self.supabase.user, {
                        "name": self.supabase.user.email.split('@')[0],
                        "role": "teacher",
                        "analytics_consent": False,
                        "data_sharing_consent": False
                    })
                    # Try to get the profile again
                    user_profile = self.supabase.get_current_user()
                except Exception as e:
                    logger.error(f"Failed to create user profile: {e}")
            
            return user_profile
        
        return None
    
    def sign_out_user(self):
        """Sign out current user"""
        # Sign out from Supabase
        if self.supabase.is_available():
            self.supabase.sign_out()
        
        # Clear local session
        st.session_state.authenticated = False
        if 'current_user' in st.session_state:
            del st.session_state.current_user
        if 'auth_type' in st.session_state:
            del st.session_state.auth_type
        if 'local_user' in st.session_state:
            del st.session_state.local_user
        if 'supabase_user' in st.session_state:
            del st.session_state.supabase_user
    
    def is_authenticated(self) -> bool:
        """Check if user is authenticated"""
        # Check session state first (including debug mode)
        if st.session_state.get('authenticated', False):
            return True
        # Fall back to user check
        user = self.get_current_user()
        return user is not None
    
    def get_user_id(self) -> Optional[str]:
        """Get current user ID"""
        user = self.get_current_user()
        return user.get('id') if user else None
    
    def handle_email_confirmation(self):
        """Handle email confirmation callback from Supabase"""
        try:
            if not self.supabase.is_available():
                st.error("Cloud authentication unavailable")
                return
                
            query_params = dict(st.query_params)
            
            # Handle different auth callback formats
            if 'access_token' in query_params and 'refresh_token' in query_params:
                # Direct token callback
                try:
                    session_data = {
                        'access_token': query_params['access_token'],
                        'refresh_token': query_params['refresh_token'],
                        'token_type': query_params.get('token_type', 'bearer')
                    }
                    
                    # Set the session in Supabase
                    session = self.supabase.supabase.auth.set_session(
                        access_token=session_data['access_token'],
                        refresh_token=session_data['refresh_token']
                    )
                    
                    if session and session.user:
                        st.session_state.supabase_user = session.user
                        self.user = session.user
                        st.success("Email confirmed! You are now signed in.")
                        # Clear URL parameters and refresh
                        st.query_params.clear()
                        st.rerun()
                    else:
                        st.error("Failed to establish session after email confirmation")
                        
                except Exception as token_error:
                    logger.error(f"Token handling error: {token_error}")
                    st.error("Session setup failed. Please try signing in manually.")
            
            elif 'code' in query_params:
                # Authorization code flow
                try:
                    session = self.supabase.supabase.auth.exchange_code_for_session(
                        query_params['code']
                    )
                    
                    if session and session.user:
                        st.session_state.supabase_user = session.user
                        self.user = session.user
                        st.success("Email confirmed! You are now signed in.")
                        st.query_params.clear()
                        st.rerun()
                    else:
                        st.error("Failed to exchange code for session")
                        
                except Exception as code_error:
                    logger.error(f"Code exchange error: {code_error}")
                    st.error("Authentication failed. Please try signing in manually.")
            
            else:
                # Try to get existing session
                session = self.supabase.supabase.auth.get_session()
                if session and session.user:
                    st.session_state.supabase_user = session.user
                    self.user = session.user
                    st.success("Authentication successful!")
                    st.rerun()
                    
        except Exception as e:
            logger.error(f"Email confirmation error: {e}")
            st.error("Authentication callback failed. Please try signing in with your email and password.")
            st.info(f"Current URL: {url_config.get_app_url()}")
    
    def display_password_reset(self):
        """Display password reset form for local accounts"""
        st.subheader("Reset Local Account Password")
        
        with st.form("password_reset_form"):
            email = st.text_input("Enter your email address")
            new_password = st.text_input("New Password", type="password")
            confirm_password = st.text_input("Confirm New Password", type="password")
            
            col1, col2 = st.columns(2)
            with col1:
                reset_submit = st.form_submit_button("Reset Password", type="primary")
            with col2:
                cancel_reset = st.form_submit_button("Cancel")
            
            if cancel_reset:
                st.session_state.show_password_reset = False
                st.rerun()
                
            if reset_submit:
                if not email or not new_password:
                    st.error("Please fill in all fields")
                elif len(new_password) < 6:
                    st.error("Password must be at least 6 characters")
                elif new_password != confirm_password:
                    st.error("Passwords don't match")
                else:
                    if self.reset_local_password(email, new_password):
                        st.success("Password reset successfully! You can now sign in with your new password.")
                        st.session_state.show_password_reset = False
                        st.rerun()
                    else:
                        st.error("Email not found in local accounts")
    
    def reset_local_password(self, email: str, new_password: str) -> bool:
        """Reset password for local account"""
        import hashlib
        import json
        import os
        
        users_file = "local_users.json"
        if not os.path.exists(users_file):
            return False
            
        try:
            with open(users_file, 'r') as f:
                users = json.load(f)
            
            # Find user by email
            user_found = False
            for user in users:
                if user['email'] == email:
                    # Update password hash
                    password_hash = hashlib.sha256(new_password.encode()).hexdigest()
                    user['password_hash'] = password_hash
                    user_found = True
                    break
            
            if user_found:
                # Save updated users
                with open(users_file, 'w') as f:
                    json.dump(users, f, indent=2)
                return True
            else:
                return False
                
        except Exception as e:
            print(f"Error resetting password: {e}")
            return False
    
    def create_minimal_local_profile(self):
        """Create a minimal local profile to bypass Supabase profile requirements"""
        try:
            # Get the current Supabase user ID if available
            user_id = self.supabase.user.id if self.supabase.user else str(uuid.uuid4())
            
            # Create minimal profile data
            minimal_profile = {
                'id': user_id,
                'email': self.supabase.user.email if self.supabase.user else 'local@app.com',
                'name': 'Local User',
                'school': 'Not Specified',
                'grade_level': 'teacher',
                'role': 'teacher',
                'created_at': datetime.now().isoformat(),
                'analytics_consent': False,
                'data_sharing_consent': False
            }
            
            # Store in session state
            st.session_state.current_user = minimal_profile
            st.session_state.user_id = user_id
            st.session_state.authenticated = True
            
            # Save to local storage as backup
            self.save_local_user(minimal_profile['email'], 'temp_password', minimal_profile)
            
        except Exception as e:
            logger.error(f"Error creating minimal profile: {e}")
            # Fallback - just clear the Supabase user to force local mode
            if hasattr(self.supabase, 'user'):
                self.supabase.user = None
    
    def save_local_user(self, email: str, password: str, user_data: Dict[str, Any]):
        """Save user data to local storage"""
        try:
            users = []
            if os.path.exists(LOCAL_USERS_FILE):
                with open(LOCAL_USERS_FILE, 'r') as f:
                    users = json.load(f)
            
            # Check if user exists, if so update, otherwise add
            user_exists = False
            for i, user in enumerate(users):
                if user['email'] == email:
                    users[i] = user_data
                    user_exists = True
                    break
            
            if not user_exists:
                users.append(user_data)
            
            with open(LOCAL_USERS_FILE, 'w') as f:
                json.dump(users, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error saving local user: {e}")


# Global instance
auth_manager = AuthManager()

def get_auth_manager() -> AuthManager:
    """Get the global auth manager instance"""
    return auth_manager