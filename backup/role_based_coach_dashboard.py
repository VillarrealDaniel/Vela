"""
Role-based wrapper for coach dashboard functionality
Ensures only authorized users can access coach features
"""

import streamlit as st
from user_management import UserManager, is_coach_or_above
from coach_dashboard import display_coach_dashboard as original_coach_dashboard

def display_coach_dashboard():
    """
    Secure wrapper for coach dashboard that checks permissions
    """
    user_manager = UserManager()
    
    if not is_coach_or_above():
        st.error("Access denied. You need coach privileges to view this page.")
        st.info("Contact your administrator to request coach access.")
        
        # Show information about coach features
        with st.expander("What coaches can see", expanded=True):
            st.markdown("""
            **Coach Dashboard Features:**
            - Monitor multiple teachers' stress patterns
            - View aggregated wellness data across assigned teachers
            - Access teaching-specific stress insights
            - Generate reports for administrative review
            - Support teacher wellbeing with data-driven insights
            
            **Privacy Protection:**
            - Coaches only see teachers assigned to them
            - Individual journal content remains private
            - Focus on patterns and support, not surveillance
            """)
        
        return
    
    # User has permission - display the actual coach dashboard
    try:
        original_coach_dashboard()
    except Exception as e:
        st.error(f"Error loading coach dashboard: {str(e)}")
        st.info("Please contact technical support if this issue persists.")

def check_teacher_assignment(coach_id: str, teacher_id: str) -> bool:
    """
    Check if a coach is assigned to view a specific teacher's data
    """
    user_manager = UserManager()
    assigned_teachers = user_manager.get_assigned_teachers(coach_id)
    return teacher_id in assigned_teachers

def get_accessible_teachers(coach_id: str) -> list:
    """
    Get list of teachers that a coach can access
    """
    user_manager = UserManager()
    return user_manager.get_assigned_teachers(coach_id)