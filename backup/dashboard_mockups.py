import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta

def display_dashboard_mockups():
    st.title("Stress Dashboard Improvement Mockups")
    st.write("These mockups illustrate potential improvements to the stress dashboard. Please review them to decide which direction you prefer.")
    
    tab1, tab2, tab3, tab4 = st.tabs(["Color-Coded Visualization", "Time-Context Awareness", 
                                      "Comparative Analytics", "Personalized Insights"])
    
    with tab1:
        display_color_coded_mockup()
    
    with tab2:
        display_time_context_mockup()
    
    with tab3:
        display_comparative_mockup()
        
    with tab4:
        display_personalized_insights_mockup()

def display_color_coded_mockup():
    st.header("1. Enhanced Stress Level Visualization")
    
    # Sample data
    dates = pd.date_range(start=datetime.now() - timedelta(days=14), end=datetime.now(), freq='H')
    stress_levels = np.random.normal(5, 2, size=len(dates))
    stress_levels = np.clip(stress_levels, 1, 10)
    df = pd.DataFrame({'timestamp': dates, 'stress': stress_levels})
    
    # Create figure
    fig = go.Figure()
    
    # Add stress level line
    fig.add_trace(go.Scatter(
        x=df['timestamp'], 
        y=df['stress'],
        mode='lines',
        name='Stress Level',
        line=dict(color='blue', width=2)
    ))
    
    # Add colored zones
    fig.add_hrect(y0=1, y1=4, fillcolor="green", opacity=0.1, line_width=0)
    fig.add_hrect(y0=4, y1=7, fillcolor="yellow", opacity=0.1, line_width=0)
    fig.add_hrect(y0=7, y1=10, fillcolor="red", opacity=0.1, line_width=0)
    
    # Add trend line
    trend = np.polyfit(range(len(df)), df['stress'], 1)
    trend_line = np.polyval(trend, range(len(df)))
    fig.add_trace(go.Scatter(
        x=df['timestamp'],
        y=trend_line,
        mode='lines',
        name='Trend',
        line=dict(color='black', width=1, dash='dash')
    ))
    
    # Update layout
    fig.update_layout(
        title="Color-Coded Stress Levels with Trend Line",
        xaxis_title="Date",
        yaxis_title="Stress Level",
        yaxis=dict(range=[1, 10]),
        height=500,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    # Add annotations
    fig.add_annotation(x=df['timestamp'][len(df)//3], y=3, 
                      text="Low Stress Zone", showarrow=False, 
                      font=dict(color="green"))
    fig.add_annotation(x=df['timestamp'][len(df)//3], y=5.5, 
                      text="Moderate Stress Zone", showarrow=False, 
                      font=dict(color="orange"))
    fig.add_annotation(x=df['timestamp'][len(df)//3], y=8.5, 
                      text="High Stress Zone", showarrow=False, 
                      font=dict(color="red"))
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("""
    ### Key Features:
    - **Color-coded stress zones** make it easy to identify low (green), moderate (yellow), and high (red) stress periods
    - **Trend line** shows overall stress direction over time
    - **Smooth animations** when transitioning between time periods (not visible in static mockup)
    - **Clearer visual hierarchy** for stress levels with improved labeling
    """)
    
    # Create a small additional example showing the hover tooltip
    st.subheader("Interactive Elements:")
    tooltip_data = pd.DataFrame({
        'Time': ['9:30 AM'],
        'Stress Level': [7.8],
        'Heart Rate': ['92 bpm'],
        'HRV': ['42 ms'],
        'Context': ['Teaching - Algebra I'],
        'Notes': ['Pop quiz day']
    })
    
    st.write("Example tooltip when hovering over a data point:")
    st.table(tooltip_data)

def display_time_context_mockup():
    st.header("2. Time-Context Aware Dashboard")
    
    # Sample data for a weekly view
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    hours = list(range(7, 19))
    stress_data = {}
    
    # Generate realistic teacher schedule data
    for day in days:
        daily_data = []
        for hour in hours:
            if 8 <= hour <= 15:  # School hours
                # Higher stress during teaching periods
                if hour in [9, 11, 14]:  # Teaching periods
                    stress = np.random.normal(7, 1)
                elif hour in [12]:  # Lunch
                    stress = np.random.normal(4, 1)
                else:  # Planning periods
                    stress = np.random.normal(5, 1)
            else:  # Before/after school
                stress = np.random.normal(3, 1)
            
            daily_data.append(max(1, min(10, stress)))
        stress_data[day] = daily_data
    
    # Create heatmap
    df = pd.DataFrame(stress_data, index=[f"{h}:00" for h in hours])
    
    fig = px.imshow(df.values,
                   labels=dict(x="Day", y="Hour", color="Stress Level"),
                   x=days,
                   y=[f"{h}:00" for h in hours],
                   color_continuous_scale=["green", "yellow", "orange", "red"],
                   zmin=1, zmax=10,
                   aspect="auto")
    
    # Add rectangles to highlight school hours
    for i, day in enumerate(days):
        fig.add_shape(
            type="rect",
            x0=i-0.5, x1=i+0.5,
            y0=1-0.5, y1=8+0.5,  # School hours (8:00-15:00)
            line=dict(color="RoyalBlue"),
            fillcolor="rgba(0,0,0,0)",
            line_width=2
        )
    
    # Add markers for teaching periods
    teaching_hours = [2, 4, 7]  # 9:00, 11:00, 14:00
    for i, day in enumerate(days):
        for j in teaching_hours:
            fig.add_annotation(
                x=i, y=j,
                text="T",
                showarrow=False,
                font=dict(color="white", size=10)
            )
    
    fig.update_layout(
        title="Weekly Stress Pattern with School Context",
        height=500
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("""
    ### Key Features:
    - **School hours highlighted** (blue borders) to distinguish between work and personal time
    - **Teaching periods marked** with 'T' to identify class times
    - **Color intensity** shows stress levels throughout the day
    - **Day-to-hour view** makes it easy to identify patterns across the week
    - **Lunch breaks and planning periods** are clearly visible
    """)
    
    # Add a small legend/key explanation
    st.subheader("Schedule Context Key:")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("**T** = Teaching Period")
    with col2:
        st.markdown("**Blue Box** = School Hours")
    with col3:
        st.markdown("**Unmarked** = Planning/Admin Time")

def display_comparative_mockup():
    st.header("3. Comparative Analytics Dashboard")
    
    # Create sample data
    dates = pd.date_range(start=datetime.now() - timedelta(days=30), end=datetime.now(), freq='D')
    current_stress = np.random.normal(6, 1.5, size=len(dates))
    previous_stress = np.random.normal(7, 1.5, size=len(dates))
    baseline = np.ones(len(dates)) * 5.5
    
    # Clip to valid range
    current_stress = np.clip(current_stress, 1, 10)
    previous_stress = np.clip(previous_stress, 1, 10)
    
    # Create figure
    fig = go.Figure()
    
    # Add current period
    fig.add_trace(go.Scatter(
        x=dates, 
        y=current_stress,
        mode='lines',
        name='Current Period',
        line=dict(color='blue', width=3)
    ))
    
    # Add previous period
    fig.add_trace(go.Scatter(
        x=dates, 
        y=previous_stress,
        mode='lines',
        name='Previous Period',
        line=dict(color='gray', width=2, dash='dash')
    ))
    
    # Add baseline
    fig.add_trace(go.Scatter(
        x=dates, 
        y=baseline,
        mode='lines',
        name='Your Baseline',
        line=dict(color='green', width=2, dash='dot')
    ))
    
    # Update layout
    fig.update_layout(
        title="Stress Comparison: Current vs Previous Period",
        xaxis_title="Date",
        yaxis_title="Stress Level",
        yaxis=dict(range=[1, 10]),
        height=400,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Add recovery metrics
    st.subheader("Stress Recovery Metrics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        avg_current = np.mean(current_stress)
        avg_previous = np.mean(previous_stress)
        change = ((avg_previous - avg_current) / avg_previous) * 100
        
        st.metric(
            "Average Stress Level", 
            f"{avg_current:.1f}/10",
            f"{change:.1f}% {'lower' if change > 0 else 'higher'} than previous"
        )
    
    with col2:
        recovery_current = np.sum(np.diff(current_stress) < -0.5)
        recovery_previous = np.sum(np.diff(previous_stress) < -0.5)
        rec_change = ((recovery_current - recovery_previous) / max(1, recovery_previous)) * 100
        
        st.metric(
            "Recovery Episodes", 
            f"{recovery_current}",
            f"{rec_change:.1f}% {'more' if rec_change > 0 else 'fewer'} than previous"
        )
        
    with col3:
        high_stress_current = np.sum(current_stress >= 7)
        high_stress_previous = np.sum(previous_stress >= 7)
        high_change = ((high_stress_previous - high_stress_current) / max(1, high_stress_previous)) * 100
        
        st.metric(
            "High Stress Days", 
            f"{high_stress_current}",
            f"{high_change:.1f}% {'fewer' if high_change > 0 else 'more'} than previous"
        )
    
    st.markdown("""
    ### Key Features:
    - **Direct comparison** between current and previous periods
    - **Your personal baseline** shown to contextualize stress levels
    - **Recovery metrics** highlighting improvement trends
    - **Percentage changes** make progress quantifiable
    - **High stress episode tracking** to show reduction in extreme stress events
    """)

def display_personalized_insights_mockup():
    st.header("4. Personalized Insights Dashboard")
    
    # Create two columns for layout
    col1, col2 = st.columns([3, 2])
    
    with col1:
        # Create top stressors chart
        stressors = ["Student behavior issues", "Administrative deadlines", 
                    "Parent communications", "Lesson planning", "Testing preparation"]
        impact_scores = [8.2, 7.5, 6.8, 5.4, 4.9]
        
        fig = px.bar(
            x=impact_scores,
            y=stressors,
            orientation='h',
            color=impact_scores,
            color_continuous_scale=["green", "yellow", "orange", "red"],
            title="Top Stressors This Week",
            labels={"x": "Impact Score", "y": ""}
        )
        
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)
        
        # Create stress recovery chart
        dates = pd.date_range(start=datetime.now() - timedelta(days=14), end=datetime.now(), freq='D')
        recovery_scores = np.linspace(65, 85, len(dates)) + np.random.normal(0, 5, size=len(dates))
        recovery_scores = np.clip(recovery_scores, 0, 100)
        
        fig = px.line(
            x=dates, 
            y=recovery_scores,
            title="Stress Recovery Score (higher is better)",
            labels={"x": "Date", "y": "Recovery Score"}
        )
        
        # Add goal line
        fig.add_hline(y=80, line_dash="dash", line_color="green",
                    annotation_text="Target Recovery", annotation_position="top right")
        
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Your Stress Insights")
        
        st.markdown("""
        📊 **Weekly Summary**
        - Average stress: **6.3/10** (↓0.4)
        - Peak stress: **8.7/10** on Wed 2pm
        - Best recovery: Mon evening

        📋 **Patterns Detected**
        - Higher stress on meeting days
        - Morning prep time helps reduce day stress
        - Weekend recovery improving

        🔍 **Journal Correlations**
        - Mentioned "deadlines" in 8 entries
        - Self-regulation used in 5 episodes
        - Box breathing most effective technique

        📈 **Progress Indicators**
        - Stress duration: ↓12% from last week
        - Recovery time: ↑15% improvement
        - Regulation effectiveness: ↑8%
        """)
        
        # Add a celebration card
        st.success("""
        **Achievement Unlocked!** 🎉
        
        You've had 3 consecutive days with successful stress recovery! 
        
        Your consistent use of breathing techniques is showing clear results in your biometric data.
        """)
    
    st.markdown("""
    ### Key Features:
    - **Top stressors visualization** highlighting most impactful issues
    - **Recovery score trending** to track improvement over time
    - **Weekly summary statistics** providing quick overview
    - **Pattern detection** connecting behaviors to stress outcomes
    - **Journal correlation** linking your reflections to stress data
    - **Progress indicators** showing measurable improvements
    - **Achievement celebrations** to recognize positive changes
    """)

if __name__ == "__main__":
    display_dashboard_mockups()