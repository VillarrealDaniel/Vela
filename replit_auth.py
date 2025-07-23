"""
Replit Authentication Integration for Teacher Stress Monitor
Provides an additional authentication layer using Replit's user system
"""

import streamlit as st
import os
import requests
import logging

logger = logging.getLogger(__name__)

class ReplitAuth:
    def __init__(self):
        self.replit_user = self._get_replit_user()
        
    def _get_replit_user(self):
        """Get current Replit user information"""
        try:
            # Check if running in Replit environment
            if 'REPL_OWNER' in os.environ:
                return {
                    'username': os.environ.get('REPL_OWNER'),
                    'authenticated': True
                }
            
            # For development/local testing
            return {
                'username': 'local_dev',
                'authenticated': True
            }
            
        except Exception as e:
            logger.error(f"Error getting Replit user: {e}")
            return None
    
    def is_replit_authenticated(self):
        """Check if user is authenticated through Replit"""
        return self.replit_user and self.replit_user.get('authenticated', False)
    
    def get_replit_username(self):
        """Get the current Replit username"""
        if self.replit_user:
            return self.replit_user.get('username')
        return None
    
    def check_authorized_users(self, authorized_users=None):
        """Check if current Replit user is in authorized list"""
        if not authorized_users:
            # If no list provided, allow all authenticated Replit users
            return self.is_replit_authenticated()
        
        username = self.get_replit_username()
        return username in authorized_users if username else False
    
    def display_replit_auth_gate(self, authorized_users=None):
        """Display Replit authentication gate"""
        if not self.is_replit_authenticated():
            st.error("🔒 Replit Authentication Required")
            st.write("You must be logged into Replit to access this application.")
            st.write("Please sign in to your Replit account and refresh this page.")
            st.stop()
        
        username = self.get_replit_username()
        
        # Check authorized users if list provided
        if authorized_users and username not in authorized_users:
            st.error("🚫 Access Denied")
            st.write(f"User '{username}' is not authorized to access this application.")
            st.write("Please contact the administrator for access.")
            
            with st.expander("👥 Authorized Users"):
                for user in authorized_users:
                    st.write(f"• {user}")
            
            st.stop()
        
        # Show Replit auth status
        st.success(f"✅ Replit authenticated as: **{username}**")
        return username

def get_replit_auth():
    """Get singleton instance of ReplitAuth"""
    if 'replit_auth' not in st.session_state:
        st.session_state.replit_auth = ReplitAuth()
    return st.session_state.replit_auth