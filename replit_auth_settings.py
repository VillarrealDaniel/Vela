"""
Replit Authentication Settings Manager
Allows app administrators to manage authorized users
"""

import streamlit as st
import json
import os
from typing import List

REPLIT_AUTH_CONFIG_FILE = "replit_auth_config.json"

class ReplitAuthSettings:
    def __init__(self):
        self.config = self.load_config()
    
    def load_config(self) -> dict:
        """Load Replit auth configuration from file"""
        try:
            if os.path.exists(REPLIT_AUTH_CONFIG_FILE):
                with open(REPLIT_AUTH_CONFIG_FILE, 'r') as f:
                    return json.load(f)
            else:
                # Default configuration
                return {
                    "authorized_users": ["dvilla18"],
                    "require_replit_auth": True,
                    "admin_users": ["dvilla18"]
                }
        except Exception as e:
            st.error(f"Error loading Replit auth config: {e}")
            return {
                "authorized_users": ["dvilla18"],
                "require_replit_auth": True,
                "admin_users": ["dvilla18"]
            }
    
    def save_config(self):
        """Save configuration to file"""
        try:
            with open(REPLIT_AUTH_CONFIG_FILE, 'w') as f:
                json.dump(self.config, f, indent=2)
            return True
        except Exception as e:
            st.error(f"Error saving Replit auth config: {e}")
            return False
    
    def get_authorized_users(self) -> List[str]:
        """Get list of authorized Replit users"""
        return self.config.get("authorized_users", ["dvilla18"])
    
    def add_authorized_user(self, username: str) -> bool:
        """Add a user to the authorized list"""
        if username and username not in self.config["authorized_users"]:
            self.config["authorized_users"].append(username)
            return self.save_config()
        return False
    
    def remove_authorized_user(self, username: str) -> bool:
        """Remove a user from the authorized list"""
        if username in self.config["authorized_users"]:
            # Don't allow removing the last admin
            if username in self.config.get("admin_users", []) and len(self.config.get("admin_users", [])) <= 1:
                return False
            self.config["authorized_users"].remove(username)
            return self.save_config()
        return False
    
    def is_replit_auth_required(self) -> bool:
        """Check if Replit authentication is required"""
        return self.config.get("require_replit_auth", True)
    
    def toggle_replit_auth(self, enabled: bool):
        """Enable or disable Replit authentication requirement"""
        self.config["require_replit_auth"] = enabled
        self.save_config()
    
    def display_admin_settings(self, current_replit_user: str):
        """Display admin interface for managing Replit auth settings"""
        st.subheader("🔐 Replit Authentication Settings")
        
        # Check if current user is admin
        if current_replit_user not in self.config.get("admin_users", ["dvilla18"]):
            st.warning("Only administrators can modify Replit authentication settings.")
            return
        
        # Toggle Replit auth requirement
        auth_enabled = st.checkbox(
            "Require Replit Authentication", 
            value=self.is_replit_auth_required(),
            help="When enabled, only authorized Replit users can access the app"
        )
        
        if auth_enabled != self.is_replit_auth_required():
            self.toggle_replit_auth(auth_enabled)
            st.success("Replit authentication setting updated!")
            st.rerun()
        
        if auth_enabled:
            st.markdown("---")
            
            # Display current authorized users
            st.write("**Authorized Replit Users:**")
            authorized_users = self.get_authorized_users()
            
            if authorized_users:
                for i, user in enumerate(authorized_users):
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        is_admin = user in self.config.get("admin_users", [])
                        admin_label = " (Admin)" if is_admin else ""
                        st.write(f"• {user}{admin_label}")
                    with col2:
                        if len(authorized_users) > 1:  # Don't allow removing the last user
                            if st.button("Remove", key=f"remove_{i}"):
                                if self.remove_authorized_user(user):
                                    st.success(f"Removed {user} from authorized users")
                                    st.rerun()
                                else:
                                    st.error("Cannot remove the last administrator")
            else:
                st.info("No authorized users configured")
            
            # Add new user
            st.markdown("---")
            st.write("**Add New Authorized User:**")
            
            with st.form("add_replit_user"):
                new_username = st.text_input(
                    "Replit Username", 
                    placeholder="Enter Replit username",
                    help="The username they use to log into Replit"
                )
                make_admin = st.checkbox("Make this user an administrator")
                
                submitted = st.form_submit_button("Add User")
                
                if submitted and new_username:
                    if self.add_authorized_user(new_username):
                        if make_admin:
                            if "admin_users" not in self.config:
                                self.config["admin_users"] = []
                            if new_username not in self.config["admin_users"]:
                                self.config["admin_users"].append(new_username)
                                self.save_config()
                        
                        admin_status = " as administrator" if make_admin else ""
                        st.success(f"Added {new_username} to authorized users{admin_status}")
                        st.rerun()
                    else:
                        st.error("Failed to add user (may already exist)")
                elif submitted:
                    st.warning("Please enter a username")
        
        else:
            st.info("Replit authentication is disabled. Anyone can access the app.")

def get_replit_auth_settings():
    """Get singleton instance of ReplitAuthSettings"""
    if 'replit_auth_settings' not in st.session_state:
        st.session_state.replit_auth_settings = ReplitAuthSettings()
    return st.session_state.replit_auth_settings