"""
User Management System for Teacher Stress Monitor
Handles user roles, permissions, and access control
"""

import streamlit as st
import json
import os
from datetime import datetime
from typing import Dict, List, Optional

USER_ROLES_FILE = "user_roles.json"

class UserRole:
    TEACHER = "teacher"
    COACH = "coach"
    ADMIN = "admin"

class UserManager:
    def __init__(self):
        self.roles_data = self.load_user_roles()
    
    def load_user_roles(self) -> Dict:
        """Load user roles from JSON file"""
        if os.path.exists(USER_ROLES_FILE):
            try:
                with open(USER_ROLES_FILE, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        
        # Default structure
        return {
            "users": {},
            "coach_assignments": {},
            "created_at": datetime.now().isoformat()
        }
    
    def save_user_roles(self):
        """Save user roles to JSON file"""
        try:
            with open(USER_ROLES_FILE, 'w') as f:
                json.dump(self.roles_data, f, indent=2)
        except Exception as e:
            st.error(f"Failed to save user roles: {str(e)}")
    
    def get_current_user_id(self) -> str:
        """Get current user ID from session state or create one"""
        if 'user_id' not in st.session_state:
            # For demo purposes, use a simple ID system
            # In production, this would come from authentication
            st.session_state.user_id = f"user_{len(self.roles_data['users']) + 1}"
        return st.session_state.user_id
    
    def get_user_role(self, user_id: Optional[str] = None) -> str:
        """Get user role, default to teacher if not set"""
        if user_id is None:
            user_id = self.get_current_user_id()
        
        user_data = self.roles_data["users"].get(user_id, {})
        return user_data.get("role", UserRole.TEACHER)
    
    def set_user_role(self, user_id: str, role: str, name: str = None, email: str = None):
        """Set user role and basic info"""
        if role not in [UserRole.TEACHER, UserRole.COACH, UserRole.ADMIN]:
            raise ValueError(f"Invalid role: {role}")
        
        if user_id not in self.roles_data["users"]:
            self.roles_data["users"][user_id] = {}
        
        self.roles_data["users"][user_id].update({
            "role": role,
            "created_at": datetime.now().isoformat(),
            "name": name or f"User {user_id}",
            "email": email or f"{user_id}@example.com"
        })
        
        self.save_user_roles()
    
    def has_permission(self, permission: str, user_id: Optional[str] = None) -> bool:
        """Check if user has specific permission"""
        role = self.get_user_role(user_id)
        
        permissions = {
            UserRole.TEACHER: [
                "view_personal_dashboard",
                "create_journal_entries",
                "use_self_regulation_tools",
                "view_personal_insights"
            ],
            UserRole.COACH: [
                "view_personal_dashboard",
                "create_journal_entries", 
                "use_self_regulation_tools",
                "view_personal_insights",
                "view_coach_dashboard",
                "manage_assigned_teachers",
                "view_teacher_data"
            ],
            UserRole.ADMIN: [
                "view_personal_dashboard",
                "create_journal_entries",
                "use_self_regulation_tools", 
                "view_personal_insights",
                "view_coach_dashboard",
                "manage_assigned_teachers",
                "view_teacher_data",
                "manage_users",
                "system_administration"
            ]
        }
        
        return permission in permissions.get(role, [])
    
    def assign_teacher_to_coach(self, teacher_id: str, coach_id: str):
        """Assign a teacher to a coach"""
        if self.get_user_role(coach_id) not in [UserRole.COACH, UserRole.ADMIN]:
            raise ValueError("Only coaches and admins can be assigned teachers")
        
        if coach_id not in self.roles_data["coach_assignments"]:
            self.roles_data["coach_assignments"][coach_id] = []
        
        if teacher_id not in self.roles_data["coach_assignments"][coach_id]:
            self.roles_data["coach_assignments"][coach_id].append(teacher_id)
            self.save_user_roles()
    
    def get_assigned_teachers(self, coach_id: str) -> List[str]:
        """Get list of teachers assigned to a coach"""
        if not self.has_permission("manage_assigned_teachers", coach_id):
            return []
        
        return self.roles_data["coach_assignments"].get(coach_id, [])
    
    def get_all_users(self) -> Dict:
        """Get all users (admin only)"""
        current_user = self.get_current_user_id()
        if not self.has_permission("manage_users", current_user):
            return {}
        
        return self.roles_data["users"]
    
    def initialize_demo_users(self):
        """Initialize demo users for testing"""
        # Create demo users if none exist
        if not self.roles_data["users"]:
            # Demo teacher
            self.set_user_role("demo_teacher", UserRole.TEACHER, "Daniel Teacher", "daniel.teacher@school.edu")
            
            # Demo coach  
            self.set_user_role("demo_coach", UserRole.COACH, "Sarah Coach", "sarah.coach@school.edu")
            
            # Demo admin
            self.set_user_role("demo_admin", UserRole.ADMIN, "Admin User", "admin@school.edu")
            
            # Assign teacher to coach
            self.assign_teacher_to_coach("demo_teacher", "demo_coach")

def display_user_setup(context="main"):
    """Display user setup interface"""
    st.subheader("User Account Setup")
    
    user_manager = UserManager()
    current_user_id = user_manager.get_current_user_id()
    current_role = user_manager.get_user_role()
    
    # Show current user info
    st.info(f"Current User ID: {current_user_id} | Role: {current_role.title()}")
    
    # Role selection for new users or role changes
    if current_role == UserRole.TEACHER:
        st.write("**Teacher Account**: You have access to personal stress monitoring, journaling, and self-regulation tools.")
        
        # Option to request coach access
        if st.button("Request Coach Access", key=f"request_coach_access_teacher_{context}"):
            st.info("Contact your administrator to upgrade to coach access.")
    
    elif current_role == UserRole.COACH:
        st.write("**Coach Account**: You can monitor assigned teachers and access all personal features.")
        
        # Show assigned teachers
        assigned_teachers = user_manager.get_assigned_teachers(current_user_id)
        if assigned_teachers:
            st.write("**Assigned Teachers:**")
            for teacher_id in assigned_teachers:
                st.write(f"- {teacher_id}")
        else:
            st.write("No teachers currently assigned.")
    
    elif current_role == UserRole.ADMIN:
        st.write("**Admin Account**: Full system access including user management.")
    
    # Demo user switcher (for development/demo purposes)
    with st.expander("Demo User Switcher", expanded=False):
        user_manager.initialize_demo_users()
        
        demo_users = {
            "demo_teacher": "Daniel Teacher (Teacher)",
            "demo_coach": "Sarah Coach (Coach)", 
            "demo_admin": "Admin User (Admin)"
        }
        
        selected_user = st.selectbox(
            "Switch to demo user:",
            options=list(demo_users.keys()),
            format_func=lambda x: demo_users[x],
            index=0,
            key=f"demo_user_selector_{context}"
        )
        
        if st.button("Switch User", key=f"switch_demo_user_{context}"):
            st.session_state.user_id = selected_user
            st.success(f"Switched to {demo_users[selected_user]}")
            st.rerun()

def require_permission(permission: str):
    """Decorator to require specific permission"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            user_manager = UserManager()
            if not user_manager.has_permission(permission):
                st.error("You don't have permission to access this feature.")
                st.info("Contact your administrator if you need access.")
                return None
            return func(*args, **kwargs)
        return wrapper
    return decorator

# Convenience functions for common permission checks
def is_teacher_or_above() -> bool:
    """Check if user is teacher or higher role"""
    user_manager = UserManager()
    return user_manager.has_permission("view_personal_dashboard")

def is_coach_or_above() -> bool:
    """Check if user is coach or higher role"""
    user_manager = UserManager()
    return user_manager.has_permission("view_coach_dashboard")

def is_admin() -> bool:
    """Check if user is admin"""
    user_manager = UserManager()
    return user_manager.has_permission("manage_users")

def get_current_user_role() -> str:
    """Get current user's role"""
    user_manager = UserManager()
    return user_manager.get_user_role()