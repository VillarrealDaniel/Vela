import streamlit as st
import datetime
import time

def check_stress_and_notify(stress_level):
    """
    Check stress level and create a notification if it's high
    
    Args:
        stress_level (int): Current stress level (1-10)
    """
    # Get user's notification threshold from preferences
    threshold = st.session_state.user_preferences.get('stress_threshold', 7)
    notifications_enabled = st.session_state.user_preferences.get('notifications_enabled', True)
    
    # Check if stress level exceeds threshold and notifications are enabled
    if stress_level >= threshold and notifications_enabled:
        # Create notification
        create_stress_notification(stress_level)

def create_stress_notification(stress_level):
    """
    Create a notification for high stress
    
    Args:
        stress_level (int): Current stress level (1-10)
    """
    current_time = datetime.datetime.now().strftime("%H:%M:%S")
    
    # Add notification to session state if it doesn't exist
    if 'notifications' not in st.session_state:
        st.session_state.notifications = []
    
    # Create notification message based on stress level
    if stress_level >= 9:
        message = "⚠️ VERY HIGH stress detected! Take a break as soon as possible."
    elif stress_level >= 7:
        message = "⚠️ HIGH stress detected. Consider using a quick regulation strategy."
    else:
        message = "⚠️ Elevated stress detected. Be mindful of your stress levels."
    
    # Add recommendation
    if stress_level >= 9:
        recommendation = "Try the Emergency Stress Stop technique if possible."
    elif stress_level >= 7:
        recommendation = "Try box breathing or the STOP technique."
    else:
        recommendation = "Consider taking a few deep breaths."
    
    # Add to notifications
    notification = {
        "timestamp": current_time,
        "message": message,
        "recommendation": recommendation,
        "stress_level": stress_level,
        "read": False
    }
    
    st.session_state.notifications.insert(0, notification)
    
    # Keep only the latest 10 notifications
    if len(st.session_state.notifications) > 10:
        st.session_state.notifications = st.session_state.notifications[:10]
    
    # Also store in history for analytics
    if 'notification_history' not in st.session_state:
        st.session_state.notification_history = []
    
    st.session_state.notification_history.append({
        "timestamp": datetime.datetime.now().isoformat(),
        "stress_level": stress_level,
        "message": message
    })

def display_notifications():
    """
    Display any active notifications in the sidebar
    """
    if 'notifications' in st.session_state and st.session_state.notifications:
        with st.sidebar.expander("📢 Notifications", expanded=True):
            for i, notification in enumerate(st.session_state.notifications):
                # Create colored background based on stress level
                stress_level = notification.get('stress_level', 0)
                if stress_level >= 9:
                    color = "#e63946"  # Red
                elif stress_level >= 7:
                    color = "#f9844a"  # Orange
                else:
                    color = "#f9c74f"  # Yellow
                
                st.markdown(
                    f"""
                    <div style="background-color: {color}; padding: 10px; border-radius: 5px; margin-bottom: 10px;">
                        <strong>{notification['timestamp']}</strong>: {notification['message']}
                        <br><em>Recommendation: {notification['recommendation']}</em>
                    </div>
                    """, 
                    unsafe_allow_html=True
                )
                
                # Mark as read button
                if not notification['read']:
                    if st.button(f"Mark as read", key=f"read_{i}"):
                        st.session_state.notifications[i]['read'] = True
                        st.rerun()
