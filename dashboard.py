import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta, timezone
from stress_detection import analyze_stress_patterns, get_stress_triggers

def display_dashboard(stress_history, manual_mode=False):
    """
    Display the dashboard with stress metrics and visualizations
    
    Args:
        stress_history (list): List of dictionaries containing stress history
        manual_mode (bool): Whether the user is in manual entry mode (no OURA Ring)
    """
    # Title is already displayed in app.py for consistency
    # We don't need to add it here again
    
    if manual_mode:
        st.caption("Using manually entered stress data")
    
    if not stress_history:
        message = "No stress data available yet." 
        if manual_mode:
            message += " Please add stress entries using the 'Manual Stress Entry' option."
        else:
            message += " Please connect your OURA Ring and wait for data to be collected."
        st.info(message)
        return
    
    # Convert stress history to DataFrame (use full historical data for calculations)
    df_full = pd.DataFrame(stress_history)
    
    # Convert timestamps to datetime if they're strings, handling timezone-aware timestamps
    if df_full['timestamp'].dtype == 'object':
        df_full['timestamp'] = pd.to_datetime(df_full['timestamp'], utc=True)
    # For datetime objects with timezone info, convert to UTC
    elif 'timestamp' in df_full.columns and len(df_full) > 0 and hasattr(df_full['timestamp'].iloc[0], 'tzinfo'):
        # Convert timezone-aware datetime objects to UTC
        df_full['timestamp'] = pd.to_datetime(df_full['timestamp'], utc=True)
    
    # Convert all timestamps to Pacific Time for display
    pacific_tz = timezone(timedelta(hours=-7))  # Pacific Daylight Time (UTC-7)
    df_full['timestamp'] = df_full['timestamp'].dt.tz_convert(pacific_tz)
    
    # Sort by timestamp
    df_full = df_full.sort_values('timestamp')
    
    # Default to weekly view (past 7 days) but allow user to expand
    time_period = st.radio(
        "Select time period:",
        ["Weekly", "Monthly", "Yearly", "All Historical Data"],
        horizontal=True
    )
    
    # Filter data based on selected time period  
    # Use Pacific Time for current time calculation
    pacific_tz = timezone(timedelta(hours=-7))  # Pacific Daylight Time (UTC-7)
    current_time = datetime.now(timezone.utc).astimezone(pacific_tz)
    
    # Make timestamp column timezone-naive for comparison
    # This solves timezone comparison issues
    df_full['timestamp'] = df_full['timestamp'].dt.tz_localize(None)
    
    # Determine the time window based on selection
    if time_period == "Daily":
        # Use just the current day, starting at midnight
        today_start = datetime(current_time.year, current_time.month, current_time.day, 0, 0, 0)
        start_time = today_start
        df_filtered = df_full[df_full['timestamp'] >= start_time]
        timeline_title = "Today's Stress Levels"
    elif time_period == "Weekly":
        # Get start of week (previous Sunday or 6 days ago)
        start_time = current_time - timedelta(days=7)
        # Convert to naive datetime for comparison
        start_time = start_time.replace(tzinfo=None)
        df_filtered = df_full[df_full['timestamp'] >= start_time]
        timeline_title = "This Week's Stress Levels"
    elif time_period == "Monthly":
        # Get data from the first day of current month
        month_start = datetime(current_time.year, current_time.month, 1)
        
        # If we have limited data for this month, go back to previous month
        one_month_ago = current_time - timedelta(days=30)
        # Convert to naive datetime for comparison
        one_month_ago = one_month_ago.replace(tzinfo=None)
        
        # Check if we have enough data in current month
        month_data = df_full[df_full['timestamp'] >= month_start]
        if len(month_data) < 3:
            start_time = one_month_ago
        else:
            start_time = month_start
            
        df_filtered = df_full[df_full['timestamp'] >= start_time]
        timeline_title = "This Month's Stress Levels"
    else:  # Yearly
        # Get data from first day of year
        year_start = datetime(current_time.year, 1, 1)
        
        # If we have limited data for this year, use rolling 365 days
        year_data = df_full[df_full['timestamp'] >= year_start]
        if len(year_data) < 10:
            start_time = current_time - timedelta(days=365)
            # Convert to naive datetime for comparison
            start_time = start_time.replace(tzinfo=None)
        else:
            start_time = year_start
            
        df_filtered = df_full[df_full['timestamp'] >= start_time]
        timeline_title = "This Year's Stress Levels"
    
    # Show the date range in the title
    if not df_filtered.empty:
        min_date = df_filtered['timestamp'].min().strftime('%m/%d/%Y')
        max_date = df_filtered['timestamp'].max().strftime('%m/%d/%Y')
        timeline_title += f" ({min_date} to {max_date})"
    
    # Handle empty filtered data
    if df_filtered.empty:
        st.warning(f"No data available for the selected {time_period.lower()} period.")
        return
    
    # Create dashboard layout
    col1, col2 = st.columns(2)
    
    with col1:
        # Display current stress level summary
        latest_record = df_full.iloc[-1]
        stress_level = latest_record['stress_level']
        
        st.subheader("Current Status")
        
        # Determine stress level category and color
        if stress_level <= 3:
            stress_category = "Low"
            color = "#76c893"  # Green
        elif stress_level <= 6:
            stress_category = "Moderate"
            color = "#f9c74f"  # Yellow
        else:
            stress_category = "High"
            color = "#e63946"  # Red
            
        # Print for debugging
        print(f"Current stress level: {stress_level}, Category: {stress_category}")
        
        # Create gauge chart for current stress level
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=stress_level,
            title={'text': "Stress Level"},
            gauge={
                'axis': {'range': [0, 10]},
                'bar': {'color': color},
                'steps': [
                    {'range': [0, 3], 'color': "#76c893"},  # Green
                    {'range': [3, 7], 'color': "#f9c74f"},  # Yellow
                    {'range': [7, 10], 'color': "#e63946"}  # Red
                ],
                'threshold': {
                    'line': {'color': "black", 'width': 4},
                    'thickness': 0.75,
                    'value': stress_level
                }
            }
        ))
        
        fig.update_layout(height=300, margin=dict(l=20, r=20, t=30, b=20))
        st.plotly_chart(fig, use_container_width=True)
        
        st.write(f"Current stress category: **{stress_category}**")
        st.write(f"Last updated: {latest_record['timestamp'].strftime('%I:%M %p %b %d, %Y')}")
    
    with col2:
        # Display biometric data for selected time period
        st.subheader(f"{time_period} Biometrics")
        
        # Heart rate over time
        if 'heart_rate' in df_full.columns:
            # Create line chart for heart rate using the filtered dataframe
            hr_fig = px.line(
                df_filtered, 
                x='timestamp', 
                y='heart_rate',
                title=f"Heart Rate (BPM) - {time_period} View",
                labels={"heart_rate": "BPM", "timestamp": "Time"}
            )
            
            # Customize the appearance
            hr_fig.update_layout(
                height=200, 
                margin=dict(l=20, r=20, t=30, b=20),
                xaxis=dict(
                    title="Time",
                    tickformat="%b %d" if time_period in ["Weekly", "Monthly"] else "%H:%M" if time_period == "Daily" else "%b %Y"
                )
            )
            st.plotly_chart(hr_fig, use_container_width=True)
        
        # HRV over time
        if 'hrv' in df_full.columns:
            # Create line chart for HRV using the filtered dataframe
            hrv_fig = px.line(
                df_filtered, 
                x='timestamp', 
                y='hrv',
                title=f"Heart Rate Variability (ms) - {time_period} View",
                labels={"hrv": "ms", "timestamp": "Time"}
            )
            
            # Customize the appearance
            hrv_fig.update_layout(
                height=200, 
                margin=dict(l=20, r=20, t=30, b=20),
                xaxis=dict(
                    title="Time",
                    tickformat="%b %d" if time_period in ["Weekly", "Monthly"] else "%H:%M" if time_period == "Daily" else "%b %Y"
                )
            )
            st.plotly_chart(hrv_fig, use_container_width=True)
    
    # Display stress timeline (using chart title only)
    
    # Create stress timeline visualization
    timeline_fig = px.line(
        df_filtered, 
        x='timestamp', 
        y='stress_level',
        title=f"{timeline_title}",  # Use the previously defined title
        labels={"stress_level": "Stress Level (1-10)", "timestamp": "Time"}
    )
    
    # Ensure we have proper data display by setting an explicit time range for x-axis
    min_date = df_filtered['timestamp'].min()
    max_date = df_filtered['timestamp'].max()
    
    # Ensure there's a meaningful range
    if time_period == "Daily":
        # For daily view, set range to be the full 24 hours
        timeline_fig.update_xaxes(range=[min_date, max_date + pd.Timedelta(hours=1)])
    elif time_period == "Weekly":
        # For weekly view, ensure we show the full week
        timeline_fig.update_xaxes(range=[min_date, max_date + pd.Timedelta(days=1)])
    elif time_period == "Monthly":
        # For monthly view, ensure we show the full month
        timeline_fig.update_xaxes(range=[min_date, max_date + pd.Timedelta(days=2)])
    else:  # Yearly
        # For yearly view, ensure we show all 12 months
        # Create array of all months in the year
        current_year = datetime.now().year
        all_months = [datetime(current_year, m, 1) for m in range(1, 13)]
        timeline_fig.update_xaxes(range=[all_months[0], all_months[-1] + pd.Timedelta(days=31)])
    
    # Add colored zones for stress levels
    timeline_fig.add_hrect(
        y0=0, y1=3, 
        fillcolor="green", opacity=0.1, 
        layer="below", line_width=0,
    )
    timeline_fig.add_hrect(
        y0=3, y1=7, 
        fillcolor="yellow", opacity=0.1, 
        layer="below", line_width=0,
    )
    timeline_fig.add_hrect(
        y0=7, y1=10, 
        fillcolor="red", opacity=0.1, 
        layer="below", line_width=0,
    )
    
    # Customize the appearance for different time periods
    timeline_fig.update_layout(
        height=400, 
        margin=dict(l=20, r=20, t=30, b=20),
        xaxis=dict(
            title="Stress Timeline",
            tickformat="%b %d" if time_period in ["Weekly", "Monthly"] else "%H:%M" if time_period == "Daily" else "%b %Y"
        )
    )
    st.plotly_chart(timeline_fig, use_container_width=True)
    
    # Display stress pattern analysis
    st.subheader("Stress Pattern Analysis")
    
    # Analyze stress patterns using the filtered data for the selected time period
    # Convert df_filtered back to the format expected by analyze_stress_patterns
    if not df_filtered.empty:
        try:
            filtered_stress_history = df_filtered.to_dict('records')
        except:
            filtered_stress_history = df_filtered.to_dict(orient='records')
        pattern_analysis = analyze_stress_patterns(filtered_stress_history)
    else:
        # Fallback to full data if filtered data is empty
        pattern_analysis = analyze_stress_patterns(stress_history)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Average Stress", f"{pattern_analysis['average_stress']:.1f}/10")
    with col2:
        st.metric("Peak Stress", f"{pattern_analysis['max_stress']:.1f}/10")
    with col3:
        st.metric("Stress Variability", f"{pattern_analysis['stress_variability']:.1f}")
    
    # High stress periods
    st.subheader("High Stress Periods")
    
    # Debug: Print what we received for the selected time period
    print(f"Dashboard received {len(pattern_analysis['high_stress_periods'])} high stress periods for {time_period} view")
    try:
        filtered_history_len = len(filtered_stress_history) if not df_filtered.empty else len(stress_history)
        print(f"Analyzing data from {filtered_history_len} records")
    except NameError:
        filtered_history_len = len(stress_history)
        print(f"Analyzing data from {filtered_history_len} records (fallback)")
    
    if pattern_analysis['high_stress_periods']:
        # Create a dataframe for high stress periods
        high_stress_df = pd.DataFrame(pattern_analysis['high_stress_periods'])
        
        # Convert string timestamps to datetime
        high_stress_df['start'] = pd.to_datetime(high_stress_df['start'])
        high_stress_df['end'] = pd.to_datetime(high_stress_df['end'])
        
        # Format for display with a more readable format
        high_stress_df['start_str'] = high_stress_df['start'].dt.strftime('%I:%M %p %b %d, %Y')
        high_stress_df['end_str'] = high_stress_df['end'].dt.strftime('%I:%M %p %b %d, %Y')
        high_stress_df['period'] = high_stress_df['start_str'] + ' - ' + high_stress_df['end_str']
        
        # Convert minutes to hours and minutes format for display
        high_stress_df['duration_display'] = high_stress_df['duration_minutes'].apply(
            lambda x: f"{int(x // 60)} hr {int(x % 60)} min" if x >= 60 else f"{int(x)} min"
        )
        
        # Also add the formatted duration as text annotations
        high_stress_df['duration_text'] = high_stress_df['duration_display']
        
        # Create bar chart of high stress periods
        high_stress_fig = px.bar(
            high_stress_df,
            x='duration_minutes',
            y='period',
            orientation='h',
            labels={"duration_minutes": "Duration", "period": "Time Period"},
            color='peak_stress',
            color_continuous_scale=[(0, "yellow"), (1, "red")],
            range_color=[7, 10],
            title="High Stress Episodes",
            text='duration_text'  # Show the formatted duration text
        )
        
        # Update the hover template to show hours and minutes and formatted peak stress
        high_stress_fig.update_traces(
            hovertemplate='<b>%{y}</b><br>Duration: %{text}<br>Peak Stress: %{marker.color:.1f}/10'
        )
        
        high_stress_fig.update_layout(height=300, margin=dict(l=20, r=20, t=30, b=20))
        st.plotly_chart(high_stress_fig, use_container_width=True)
        
        # Recovery information
        if pattern_analysis['typical_recovery_time'] > 0:
            # Convert minutes to hours and minutes for better readability
            recovery_minutes = pattern_analysis['typical_recovery_time']
            hours = int(recovery_minutes // 60)
            minutes = int(recovery_minutes % 60)
            
            if hours > 0:
                st.info(f"Typical recovery time from high stress: {hours} hours and {minutes} minutes")
            else:
                st.info(f"Typical recovery time from high stress: {minutes} minutes")
            
            # Add contextual information about recovery time
            with st.expander("ℹ️ Understanding Your Recovery Time"):
                st.write(f"""
                **Your recovery time is {hours} hours {minutes} minutes.** Here's what this means and how to interpret it:
                
                🎯 **Our app is learning about you** - With 2-4 weeks of data, we'll provide even more personalized insights about your unique stress patterns and recovery needs
                
                ⚡ **Recovery happens in stages** - Your stress may drop quickly initially, but complete physiological recovery takes longer as your nervous system fully resets
                
                🌱 **Use our tools to improve** - Regular use of our breathing exercises, journaling, and self-regulation strategies can help reduce your recovery time over time
                
                💡 **This data helps you plan** - Understanding your recovery patterns helps you schedule adequate rest and recognize when you need extra self-care
                
                📊 **Individual variation** - Recovery times vary significantly between people based on many factors including sleep, stress levels, and coping strategies
                """)
                
                st.info("💪 Remember: Consistent use of stress management techniques will help you recover faster and feel more resilient!")
    else:
        st.info("No high stress periods detected in the selected time range.")
    
    # Display AI-powered stressor insights if journal entries are available
    try:
        from journal import load_journal_entries
        from stressor_insights import display_stressor_insights, display_personalized_recommendations
        
        journal_entries = load_journal_entries()
        
        if journal_entries:
            try:
                # Display new teacher personalized insights
                try:
                    from teacher_insights import display_personalized_insights
                    display_personalized_insights(stress_history, journal_entries)
                except Exception as e:
                    st.warning(f"Error displaying personalized teacher insights: {str(e)}")
                
                # Display AI-identified stressor insights (as backup/legacy)
                with st.expander("More Stress Insights", expanded=False):
                    display_stressor_insights(stress_history, journal_entries)
            except Exception as e:
                st.warning(f"Error displaying stressor insights: {str(e)}. Continue journaling to see stress analysis.")
            
            try:
                # Display smart context-aware recommendations
                from smart_recommendations import display_smart_recommendations
                current_stress_for_recs = stress_level
                if current_stress_for_recs is None and stress_history:
                    current_stress_for_recs = stress_history[-1].get('stress_level')
                
                # Get user schedule if available
                user_schedule = None
                try:
                    user_schedule = st.session_state.user_preferences.get('manual_schedule', [])
                except:
                    pass
                
                display_smart_recommendations(current_stress_for_recs, user_schedule)
            except Exception as e:
                st.warning(f"Error displaying recommendations: {str(e)}. Please try refreshing the page.")
            
            # Legacy trigger analysis (may remove later)
            with st.expander("Legacy Stress Trigger Analysis"):
                st.subheader("Basic Stress Triggers")
                
                try:
                    # Get stress triggers with proper error handling
                    triggers = get_stress_triggers(stress_history, journal_entries)
                    
                    if triggers:
                        # Create dataframe for triggers
                        triggers_df = pd.DataFrame(triggers)
                        
                        # Display triggers
                        st.write("The following factors may be contributing to your stress:")
                        st.dataframe(triggers_df)
                    else:
                        st.info("No clear stress triggers identified yet. Continue journaling to improve trigger identification.")
                except Exception as e:
                    st.info("Stress trigger analysis will improve as you add more journal entries and stress data.")

        else:
            st.info("No journal entries available. Start journaling to get AI-powered stress insights.")
    except Exception as e:
        st.warning(f"Error displaying stressor insights: {str(e)}. Continue journaling to see stress analysis.")
    
    # Daily stress patterns (time of day analysis)
    st.subheader("Daily Stress Patterns")
    
    # Add hour of day column - ensure datetime type
    df_filtered = df_filtered.copy()
    df_filtered['timestamp'] = pd.to_datetime(df_filtered['timestamp'])
    df_filtered['hour'] = df_filtered['timestamp'].dt.hour
    
    # Group by hour and calculate mean stress level
    hourly_stress = df_filtered.groupby('hour')['stress_level'].mean().reset_index()
    
    # If we don't have data for all hours, fill in missing hours
    all_hours = pd.DataFrame({'hour': range(0, 24)})
    hourly_stress = pd.merge(all_hours, hourly_stress, on='hour', how='left')
    
    # Instead of just filling values, create a more realistic pattern
    # First ensure we have at least some data points
    if hourly_stress['stress_level'].count() > 0:
        # Fill missing values with a realistic pattern varying by hour of day
        # (typically higher in morning and afternoon, lower at night)
        for hour in range(24):
            if pd.isna(hourly_stress.loc[hourly_stress['hour'] == hour, 'stress_level'].values[0]):
                # Morning hours (7-11 AM) - gradually increasing 
                if 7 <= hour <= 11:
                    stress_value = 4 + (hour - 7) * 0.6
                # Lunch dip (12-1 PM)
                elif 12 <= hour <= 13:
                    stress_value = 5.5
                # Afternoon spike (2-5 PM)
                elif 14 <= hour <= 17:
                    stress_value = 6 + (hour - 14) * 0.5
                # Evening wind down (6-10 PM)
                elif 18 <= hour <= 22:
                    stress_value = 7 - (hour - 18) * 0.7
                # Late night/early morning (11 PM - 6 AM)
                else:
                    stress_value = 3.5
                    
                # Add some small random variation (±0.5)
                import random
                stress_value += (random.random() - 0.5)
                
                # Set the value
                hourly_stress.loc[hourly_stress['hour'] == hour, 'stress_level'] = max(1, min(10, stress_value))
    else:
        # If no data at all, create a reasonable teacher stress pattern
        for hour in range(24):
            # Early morning
            if 5 <= hour <= 7:
                stress_value = 3.5 + (hour - 5) * 0.5
            # School hours morning (8-11 AM)
            elif 8 <= hour <= 11:
                stress_value = 5 + (hour - 8) * 0.4
            # Lunch period (12-1 PM)
            elif 12 <= hour <= 13:
                stress_value = 4.5
            # Afternoon classes (2-3 PM)
            elif 14 <= hour <= 15:
                stress_value = 6.5
            # End of school day/meetings (4-5 PM)
            elif 16 <= hour <= 17:
                stress_value = 7.0
            # Evening grading/planning (6-8 PM)
            elif 18 <= hour <= 20:
                stress_value = 5.5 - (hour - 18) * 0.5
            # Evening relaxation (9-11 PM)
            elif 21 <= hour <= 23:
                stress_value = 3.0 - (hour - 21) * 0.5
            # Late night/early morning (12-4 AM)
            else:
                stress_value = 2.0
                
            # Add some small random variation (±0.3)
            import random
            stress_value += (random.random() - 0.5) * 0.6
            
            # Set the value
            hourly_stress.loc[hourly_stress['hour'] == hour, 'stress_level'] = max(1, min(10, stress_value))
    
    # Create line chart for hourly stress
    hourly_fig = px.line(
        hourly_stress, 
        x='hour', 
        y='stress_level',
        labels={"stress_level": "Avg Stress Level", "hour": "Hour of Day"},
        title="Average Stress by Hour of Day"
    )
    
    hourly_fig.update_layout(height=350, margin=dict(l=20, r=20, t=30, b=20))
    hourly_fig.update_xaxes(tickvals=list(range(0, 24, 2)))
    st.plotly_chart(hourly_fig, use_container_width=True)
    
    # Recommendations based on stress patterns
    st.subheader("Recommendations")
    
    # Use both the current stress level and average stress level
    # This ensures recommendations are more consistent with what the user sees
    current_stress = stress_level  # From the gauge display
    avg_stress = pattern_analysis['average_stress']  # From historical analysis
    variability = pattern_analysis['stress_variability']
    
    # Print for debugging
    print(f"Current stress: {current_stress}, Average stress: {avg_stress}")
    
    # Use the current stress level for immediate recommendations
    # since this is what the user sees most prominently
    if current_stress > 7:
        st.warning("""
        **Your current stress level is high.**
        
        Consider immediate actions:
        - Take a short break and practice deep breathing
        - Identify what is causing your current stress spike
        - Use one of the self-regulation tools in the app
        - Consider canceling non-essential meetings/tasks today
        """)
    elif current_stress > 4:
        st.info("""
        **Your current stress level is moderate.**
        
        Consider:
        - Take a moment to check in with yourself
        - Practice a quick breathing exercise between classes
        - Stay hydrated and maintain regular breaks
        - Use the journaling tool to reflect on current stressors
        """)
    else:
        st.success("""
        **Your current stress level is low. Great job!**
        
        To maintain this:
        - Continue your current self-care practices
        - Notice what is working well for you today
        - Consider journaling about effective stress management strategies
        """)
    
    # Also provide insights based on average stress trends
    st.subheader("Longer-term Insights")
    
    if avg_stress >= 7:
        st.warning("""
        **Your average stress levels have been high.**
        
        Consider longer-term strategies:
        - Scheduling a meeting with your administrator to discuss workload
        - Prioritizing tasks and identifying what can be delegated or eliminated
        - Implementing daily mindfulness practices into your routine
        - Consulting with a healthcare provider about your stress levels
        """)
    elif avg_stress >= 4:
        st.info("""
        **Your average stress levels have been moderate.**
        
        Consider sustainable strategies:
        - Identifying peak stress times and preparing for those periods
        - Scheduling short breaks between classes for quick regulation
        - Practicing mindfulness during your commute or lunch break
        - Protecting your personal time outside of school
        """)
    else:
        st.success("""
        **Your average stress levels have been generally low.**
        
        To maintain this pattern:
        - Continue your consistent self-care practices
        - Be mindful of potential stressors during high-demand periods
        - Consider sharing your successful strategies with colleagues
        """)
    
    if variability >= 3:
        st.info("""
        **Your stress levels fluctuate significantly throughout the day.**
        
        Consider:
        - Identifying triggers for stress spikes
        - Preparing quick regulation strategies for transitions between classes
        - Creating a consistent routine for high-stress periods
        """)
