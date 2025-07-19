"""
Coach Dashboard for supporting multiple teachers with stress monitoring.
This module provides coaches/administrators with tools to monitor and support
teacher wellbeing across multiple users.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
import os
from typing import Dict, List, Any, Optional

def load_coach_data():
    """
    Load coach dashboard data including teacher list and permissions
    
    Returns:
        dict: Coach dashboard configuration
    """
    coach_file = "coach_data.json"
    default_data = {
        "coaches": [],
        "teachers": [],
        "access_permissions": {},
        "coach_settings": {
            "alert_threshold": 7,
            "notification_preferences": {
                "high_stress_alerts": True,
                "weekly_summaries": True,
                "pattern_changes": True
            }
        }
    }
    
    try:
        if os.path.exists(coach_file):
            with open(coach_file, 'r') as f:
                return json.load(f)
        else:
            return default_data
    except Exception as e:
        print(f"Error loading coach data: {e}")
        return default_data

def save_coach_data(coach_data):
    """
    Save coach dashboard data
    
    Args:
        coach_data (dict): Coach dashboard configuration to save
    """
    try:
        with open("coach_data.json", 'w') as f:
            json.dump(coach_data, f, indent=2, default=str)
    except Exception as e:
        print(f"Error saving coach data: {e}")

def load_teacher_data(teacher_id: str) -> Dict[str, Any]:
    """
    Load individual teacher's stress and journal data
    
    Args:
        teacher_id (str): Unique teacher identifier
        
    Returns:
        dict: Teacher's data including stress history and journal entries
    """
    teacher_file = f"teacher_data_{teacher_id}.json"
    default_data = {
        "teacher_id": teacher_id,
        "name": f"Teacher {teacher_id}",
        "stress_history": [],
        "journal_entries": [],
        "last_updated": None,
        "consent_given": False,
        "privacy_level": "aggregated"  # aggregated, detailed, or full
    }
    
    try:
        if os.path.exists(teacher_file):
            with open(teacher_file, 'r') as f:
                return json.load(f)
        else:
            return default_data
    except Exception as e:
        print(f"Error loading teacher data for {teacher_id}: {e}")
        return default_data

def get_teacher_summary_stats(teacher_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Calculate summary statistics for a teacher
    
    Args:
        teacher_data (dict): Teacher's complete data
        
    Returns:
        dict: Summary statistics
    """
    stress_history = teacher_data.get('stress_history', [])
    
    if not stress_history:
        return {
            "avg_stress": 0,
            "max_stress": 0,
            "days_tracked": 0,
            "high_stress_episodes": 0,
            "trend": "stable"
        }
    
    # Convert to DataFrame for easier analysis
    df = pd.DataFrame(stress_history)
    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp')
    
    # Calculate statistics
    recent_data = df.tail(7) if len(df) >= 7 else df  # Last 7 days
    
    avg_stress = df['stress_level'].mean()
    max_stress = df['stress_level'].max()
    days_tracked = len(df['timestamp'].dt.date.unique()) if 'timestamp' in df.columns else len(df)
    high_stress_episodes = len(df[df['stress_level'] >= 7])
    
    # Calculate trend (comparing recent week to previous week)
    trend = "stable"
    if len(df) >= 14:
        recent_avg = recent_data['stress_level'].mean()
        previous_week = df.iloc[-14:-7] if len(df) >= 14 else df.iloc[:-7]
        if len(previous_week) > 0:
            previous_avg = previous_week['stress_level'].mean()
            if recent_avg > previous_avg + 0.5:
                trend = "increasing"
            elif recent_avg < previous_avg - 0.5:
                trend = "decreasing"
    
    return {
        "avg_stress": round(avg_stress, 1),
        "max_stress": round(max_stress, 1),
        "days_tracked": days_tracked,
        "high_stress_episodes": high_stress_episodes,
        "trend": trend
    }

def display_teacher_overview(coach_data: Dict[str, Any]):
    """
    Display overview of all teachers under coach supervision
    
    Args:
        coach_data (dict): Coach dashboard configuration
    """
    st.header("Teacher Overview")
    
    teachers = coach_data.get('teachers', [])
    
    if not teachers:
        st.info("No teachers are currently enrolled in the monitoring program.")
        st.subheader("Add Teacher")
        
        with st.form("add_teacher_form"):
            teacher_name = st.text_input("Teacher Name")
            teacher_id = st.text_input("Teacher ID", help="Unique identifier for the teacher")
            privacy_level = st.selectbox(
                "Privacy Level", 
                ["aggregated", "detailed", "full"],
                help="aggregated: only summary stats, detailed: includes patterns, full: complete access"
            )
            
            if st.form_submit_button("Add Teacher"):
                if teacher_name and teacher_id:
                    # Add teacher to coach data
                    coach_data['teachers'].append({
                        "id": teacher_id,
                        "name": teacher_name,
                        "privacy_level": privacy_level,
                        "added_date": datetime.now().isoformat(),
                        "active": True
                    })
                    
                    # Create initial teacher data file
                    teacher_data = {
                        "teacher_id": teacher_id,
                        "name": teacher_name,
                        "stress_history": [],
                        "journal_entries": [],
                        "last_updated": None,
                        "consent_given": True,
                        "privacy_level": privacy_level
                    }
                    
                    # Save teacher data
                    teacher_file = f"teacher_data_{teacher_id}.json"
                    with open(teacher_file, 'w') as f:
                        json.dump(teacher_data, f, indent=2, default=str)
                    
                    save_coach_data(coach_data)
                    st.success(f"Teacher {teacher_name} added successfully!")
                    st.rerun()
        return
    
    # Display teacher cards
    st.subheader(f"Monitoring {len(teachers)} Teachers")
    
    # Create columns for teacher cards
    cols = st.columns(min(3, len(teachers)))
    
    for idx, teacher in enumerate(teachers):
        with cols[idx % 3]:
            teacher_data = load_teacher_data(teacher['id'])
            stats = get_teacher_summary_stats(teacher_data)
            
            # Teacher card
            with st.container():
                st.markdown(f"""
                <div style="border: 1px solid #ddd; border-radius: 10px; padding: 15px; margin: 10px 0;">
                    <h4>{teacher['name']}</h4>
                    <p><strong>Avg Stress:</strong> {stats['avg_stress']}/10</p>
                    <p><strong>Trend:</strong> {stats['trend'].title()}</p>
                    <p><strong>High Stress Episodes:</strong> {stats['high_stress_episodes']}</p>
                    <p><strong>Days Tracked:</strong> {stats['days_tracked']}</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Alert if high stress
                if stats['avg_stress'] >= coach_data['coach_settings']['alert_threshold']:
                    st.warning(f"⚠️ {teacher['name']} needs attention")
                
                if st.button(f"View Details", key=f"view_{teacher['id']}"):
                    st.session_state.selected_teacher = teacher['id']
                    st.rerun()

def display_teacher_details(teacher_id: str, coach_data: Dict[str, Any]):
    """
    Display detailed view of a specific teacher
    
    Args:
        teacher_id (str): Teacher identifier
        coach_data (dict): Coach dashboard configuration
    """
    teacher_data = load_teacher_data(teacher_id)
    teacher_info = next((t for t in coach_data['teachers'] if t['id'] == teacher_id), None)
    
    if not teacher_info:
        st.error("Teacher not found")
        return
    
    # Header with back button
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("← Back to Overview"):
            if 'selected_teacher' in st.session_state:
                del st.session_state.selected_teacher
            st.rerun()
    
    with col2:
        st.header(f"{teacher_info['name']} - Detailed View")
    
    # Privacy level check
    privacy_level = teacher_info.get('privacy_level', 'aggregated')
    
    if privacy_level == 'aggregated':
        st.info("Privacy Level: Aggregated - Only summary statistics are available")
        stats = get_teacher_summary_stats(teacher_data)
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Average Stress", f"{stats['avg_stress']}/10")
        with col2:
            st.metric("Max Stress", f"{stats['max_stress']}/10")
        with col3:
            st.metric("Days Tracked", stats['days_tracked'])
        with col4:
            st.metric("High Stress Episodes", stats['high_stress_episodes'])
        
        return
    
    # Detailed view for higher privacy levels
    stress_history = teacher_data.get('stress_history', [])
    
    if not stress_history:
        st.info("No stress data available for this teacher yet.")
        return
    
    # Convert to DataFrame
    df = pd.DataFrame(stress_history)
    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp')
    
    # Summary metrics
    stats = get_teacher_summary_stats(teacher_data)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Average Stress", f"{stats['avg_stress']}/10")
    with col2:
        st.metric("Max Stress", f"{stats['max_stress']}/10")
    with col3:
        st.metric("Days Tracked", stats['days_tracked'])
    with col4:
        trend_arrow = "↗️" if stats['trend'] == "increasing" else "↘️" if stats['trend'] == "decreasing" else "→"
        st.metric("Trend", f"{stats['trend'].title()} {trend_arrow}")
    
    # Stress timeline chart
    if privacy_level in ['detailed', 'full']:
        st.subheader("Stress Timeline")
        
        fig = px.line(
            df, 
            x='timestamp', 
            y='stress_level',
            title="Stress Levels Over Time",
            labels={"stress_level": "Stress Level (1-10)", "timestamp": "Time"}
        )
        
        # Add threshold line
        fig.add_hline(
            y=coach_data['coach_settings']['alert_threshold'], 
            line_dash="dash", 
            line_color="red",
            annotation_text="Alert Threshold"
        )
        
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Recent alerts and patterns
    if privacy_level == 'full':
        st.subheader("Recent Alerts & Patterns")
        
        # High stress periods in last 7 days
        recent_data = df[df['timestamp'] >= df['timestamp'].max() - timedelta(days=7)]
        high_stress_recent = recent_data[recent_data['stress_level'] >= coach_data['coach_settings']['alert_threshold']]
        
        if not high_stress_recent.empty:
            st.warning(f"⚠️ {len(high_stress_recent)} high stress readings in the last 7 days")
            
            # Show recent high stress times
            for _, row in high_stress_recent.tail(5).iterrows():
                st.write(f"• {row['timestamp'].strftime('%Y-%m-%d %H:%M')}: Stress level {row['stress_level']}")
        else:
            st.success("✅ No high stress alerts in the last 7 days")
        
        # Journal insights (if available)
        journal_entries = teacher_data.get('journal_entries', [])
        if journal_entries:
            st.subheader("Recent Journal Activity")
            recent_journals = sorted(journal_entries, key=lambda x: x.get('timestamp', ''), reverse=True)[:3]
            
            for entry in recent_journals:
                timestamp = entry.get('timestamp', 'Unknown time')
                if isinstance(timestamp, str):
                    try:
                        timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                        timestamp_str = timestamp.strftime('%Y-%m-%d %H:%M')
                    except:
                        timestamp_str = timestamp
                else:
                    timestamp_str = str(timestamp)
                
                st.write(f"**{timestamp_str}**: Journal entry recorded")
                if entry.get('mood_rating'):
                    st.write(f"  Mood: {entry['mood_rating']}/10")

def display_coach_settings(coach_data: Dict[str, Any]):
    """
    Display and manage coach dashboard settings
    
    Args:
        coach_data (dict): Coach dashboard configuration
    """
    st.header("Coach Settings")
    
    # Alert threshold setting
    st.subheader("Alert Thresholds")
    current_threshold = coach_data['coach_settings'].get('alert_threshold', 7)
    
    new_threshold = st.slider(
        "High Stress Alert Threshold",
        min_value=5,
        max_value=10,
        value=current_threshold,
        help="Teachers with stress levels at or above this value will trigger alerts"
    )
    
    # Notification preferences
    st.subheader("Notification Preferences")
    current_prefs = coach_data['coach_settings'].get('notification_preferences', {})
    
    high_stress_alerts = st.checkbox(
        "High Stress Alerts",
        value=current_prefs.get('high_stress_alerts', True),
        help="Receive alerts when teachers exceed stress threshold"
    )
    
    weekly_summaries = st.checkbox(
        "Weekly Summaries",
        value=current_prefs.get('weekly_summaries', True),
        help="Receive weekly summary reports for all teachers"
    )
    
    pattern_changes = st.checkbox(
        "Pattern Change Alerts",
        value=current_prefs.get('pattern_changes', True),
        help="Receive alerts when stress patterns change significantly"
    )
    
    # Save settings
    if st.button("Save Settings"):
        coach_data['coach_settings']['alert_threshold'] = new_threshold
        coach_data['coach_settings']['notification_preferences'] = {
            'high_stress_alerts': high_stress_alerts,
            'weekly_summaries': weekly_summaries,
            'pattern_changes': pattern_changes
        }
        
        save_coach_data(coach_data)
        st.success("Settings saved successfully!")

def display_coach_dashboard():
    """
    Main coach dashboard interface
    """
    st.title("🎓 Coach Dashboard")
    st.markdown("Monitor and support teacher wellbeing across your team")
    
    # Load coach data
    coach_data = load_coach_data()
    
    # Navigation tabs
    tab1, tab2, tab3 = st.tabs(["Teacher Overview", "Detailed View", "Settings"])
    
    with tab1:
        display_teacher_overview(coach_data)
    
    with tab2:
        if 'selected_teacher' in st.session_state:
            display_teacher_details(st.session_state.selected_teacher, coach_data)
        else:
            st.info("Select a teacher from the Overview tab to view detailed information")
    
    with tab3:
        display_coach_settings(coach_data)
    
    # Emergency contact section
    st.sidebar.markdown("---")
    st.sidebar.subheader("Emergency Support")
    st.sidebar.markdown("""
    **If a teacher needs immediate support:**
    - National Suicide Prevention Lifeline: 988
    - Crisis Text Line: Text HOME to 741741
    - Employee Assistance Program: Contact HR
    """)

if __name__ == "__main__":
    display_coach_dashboard()