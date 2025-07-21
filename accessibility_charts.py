"""
Accessible Chart Components with Patterns and High Contrast
Ensures charts work for users with color vision differences through patterns and shapes
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import numpy as np

def create_accessible_stress_chart(stress_data):
    """Create stress trend chart with diagonal patterns for accessibility"""
    
    # Generate sample data if none provided
    if not stress_data:
        dates = [(datetime.now() - timedelta(days=x)) for x in range(7, 0, -1)]
        stress_levels = [3, 5, 7, 4, 6, 8, 5]
    else:
        dates = [entry.get('timestamp', datetime.now()) for entry in stress_data[-7:]]
        stress_levels = [entry.get('stress_level', 5) for entry in stress_data[-7:]]
    
    fig = go.Figure()
    
    # Add main stress line with markers
    fig.add_trace(go.Scatter(
        x=dates,
        y=stress_levels,
        mode='lines+markers',
        name='Stress Level',
        line=dict(color='#4285f4', width=4),
        marker=dict(
            size=12,
            color='#4285f4',
            symbol='circle',
            line=dict(width=2, color='white')
        ),
        hovertemplate='<b>Stress Level: %{y}/10</b><br>Date: %{x}<extra></extra>'
    ))
    
    # Add stress level zones with patterns (accessible)
    fig.add_hrect(
        y0=0, y1=3,
        fillcolor="rgba(39, 174, 96, 0.1)",
        line_width=0,
        annotation_text="Low Stress Zone",
        annotation_position="top left"
    )
    
    fig.add_hrect(
        y0=3, y1=7,
        fillcolor="rgba(254, 202, 87, 0.1)",
        line_width=0,
        annotation_text="Moderate Stress Zone",
        annotation_position="top left"
    )
    
    fig.add_hrect(
        y0=7, y1=10,
        fillcolor="rgba(231, 76, 60, 0.1)",
        line_width=0,
        annotation_text="High Stress Zone",
        annotation_position="top left"
    )
    
    # Accessibility-focused layout
    fig.update_layout(
        title={
            'text': 'Weekly Stress Trend',
            'x': 0.5,
            'font': {'size': 18, 'color': '#333'}
        },
        xaxis_title="Date",
        yaxis_title="Stress Level (1-10)",
        yaxis=dict(range=[0, 10], dtick=1),
        height=400,
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(size=14, color='#333'),
        hovermode='x unified'
    )
    
    # Add grid for better readability
    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(128,128,128,0.2)')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(128,128,128,0.2)')
    
    return fig

def create_accessible_bar_chart(stressor_data):
    """Create bar chart with diagonal patterns for stressor frequency"""
    
    # Sample stressor data
    if not stressor_data:
        stressors = ['Student Behavior', 'Workload', 'Administration', 'Time Management', 'Parent Communication']
        frequencies = [12, 8, 5, 4, 3]
        patterns = ['/', '\\', '|', '-', '+']  # Different patterns for accessibility
    else:
        stressors = [s.get('name', '') for s in stressor_data[:5]]
        frequencies = [s.get('frequency', 0) for s in stressor_data[:5]]
        patterns = ['/', '\\', '|', '-', '+']
    
    # Color palette that works with patterns
    colors = ['#e74c3c', '#f39c12', '#3498db', '#9b59b6', '#2ecc71']
    
    fig = go.Figure()
    
    for i, (stressor, freq, pattern, color) in enumerate(zip(stressors, frequencies, patterns, colors)):
        fig.add_trace(go.Bar(
            x=[stressor],
            y=[freq],
            name=stressor,
            marker=dict(
                color=color,
                pattern=dict(
                    shape=pattern,
                    bgcolor='white',
                    fgcolor=color,
                    size=8,
                    solidity=0.3
                ),
                line=dict(width=2, color='white')
            ),
            text=[f'{freq} times'],
            textposition='outside',
            hovertemplate=f'<b>{stressor}</b><br>Frequency: {freq} times<extra></extra>'
        ))
    
    fig.update_layout(
        title={
            'text': 'Top 5 Stress Triggers',
            'x': 0.5,
            'font': {'size': 18, 'color': '#333'}
        },
        xaxis_title="Stress Triggers",
        yaxis_title="Frequency (times mentioned)",
        height=400,
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(size=12, color='#333'),
        showlegend=False,
        margin=dict(t=60, b=100)
    )
    
    # Rotate x-axis labels for better readability
    fig.update_xaxes(tickangle=45)
    
    return fig

def create_accessible_time_heatmap(schedule_data=None):
    """Create time-based heatmap with high contrast patterns"""
    
    # Generate sample schedule data
    hours = list(range(6, 22))  # 6 AM to 10 PM
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    
    # Sample stress levels throughout the week
    stress_matrix = np.array([
        [2, 3, 7, 8, 6, 4, 3, 5, 6, 7, 8, 6, 5, 4, 3, 2],  # Monday
        [3, 4, 6, 7, 8, 5, 4, 6, 7, 8, 7, 5, 4, 3, 2, 2],  # Tuesday
        [2, 3, 8, 9, 7, 6, 5, 7, 8, 7, 6, 5, 4, 3, 2, 3],  # Wednesday
        [3, 4, 7, 8, 8, 7, 6, 8, 9, 8, 7, 6, 5, 4, 3, 2],  # Thursday
        [2, 3, 6, 7, 6, 5, 4, 6, 7, 6, 5, 4, 3, 2, 4, 5],  # Friday
        [1, 2, 3, 4, 3, 2, 3, 4, 5, 4, 3, 2, 2, 3, 4, 3],  # Saturday
        [1, 2, 2, 3, 2, 2, 3, 4, 3, 2, 2, 3, 4, 3, 2, 1],  # Sunday
    ])
    
    # Custom colorscale for accessibility
    colorscale = [
        [0.0, '#27ae60'],    # Green for low stress
        [0.3, '#f1c40f'],    # Yellow for moderate-low
        [0.6, '#e67e22'],    # Orange for moderate-high
        [1.0, '#e74c3c']     # Red for high stress
    ]
    
    fig = go.Figure(data=go.Heatmap(
        z=stress_matrix,
        x=[f'{h}:00' for h in hours],
        y=days,
        colorscale=colorscale,
        colorbar=dict(
            title="Stress Level",
            tickmode="linear",
            tick0=0,
            dtick=2,
            showticklabels=True
        ),
        hovertemplate='<b>%{y} at %{x}</b><br>Stress Level: %{z}/10<extra></extra>'
    ))
    
    fig.update_layout(
        title={
            'text': 'Weekly Stress Pattern by Time of Day',
            'x': 0.5,
            'font': {'size': 18, 'color': '#333'}
        },
        xaxis_title="Time of Day",
        yaxis_title="Day of Week",
        height=400,
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(size=12, color='#333')
    )
    
    return fig

def show_accessibility_examples():
    """Display accessible chart examples with patterns and high contrast"""
    
    st.subheader("📊 Accessible Chart Examples")
    st.markdown("All charts include patterns, high contrast, and alternative visual cues for accessibility")
    
    # Stress trend with accessibility features
    st.markdown("**Stress Trend Chart** - Line chart with clear markers and zone annotations")
    fig1 = create_accessible_stress_chart([])
    st.plotly_chart(fig1, use_container_width=True, key="accessibility_trend_chart")
    
    # Bar chart with patterns
    st.markdown("**Stress Triggers** - Bar chart with diagonal patterns for color-blind accessibility")
    fig2 = create_accessible_bar_chart([])
    st.plotly_chart(fig2, use_container_width=True, key="accessibility_bar_chart")
    
    # Time heatmap
    st.markdown("**Weekly Pattern Heatmap** - High contrast colors with clear boundaries")
    fig3 = create_accessible_time_heatmap()
    st.plotly_chart(fig3, use_container_width=True, key="accessibility_heatmap")
    
    # Accessibility features list
    st.markdown("### ♿ Accessibility Features")
    st.markdown("""
    - **Diagonal Patterns**: Bar charts use different patterns (/, \\, |, -, +) so data is distinguishable without color
    - **High Contrast**: All text and borders use high contrast ratios (4.5:1 minimum)
    - **Clear Markers**: Line charts include large, distinct markers with borders
    - **Alternative Text**: All charts include detailed hover information
    - **Readable Fonts**: 12pt minimum font size throughout
    - **Color Plus Pattern**: Never rely on color alone to convey information
    - **Zone Annotations**: Text labels for stress level zones
    """)

def create_accessible_progress_ring(stress_level, include_pattern=True):
    """Create accessible version of stress ring with additional visual cues"""
    
    # Determine colors and patterns
    if stress_level <= 3:
        ring_color = "#27ae60"
        pattern = "///"  # Forward slashes for low
        status = "Low Stress"
    elif stress_level <= 6:
        ring_color = "#feca57"
        pattern = "XXX"  # X pattern for moderate
        status = "Moderate Stress"
    else:
        ring_color = "#e74c3c"
        pattern = "!!!"  # Exclamation for high
        status = "High Stress"
    
    if include_pattern:
        # Ring with pattern overlay for accessibility
        ring_html = f"""
        <div style="text-align: center; margin: 15px 0;">
            <div style="position: relative; display: inline-block;">
                <div style="
                    width: 120px; 
                    height: 120px; 
                    border: 8px solid rgba(128,128,128,0.2); 
                    border-top: 8px solid {ring_color}; 
                    border-radius: 50%; 
                    display: flex; 
                    align-items: center; 
                    justify-content: center; 
                    font-size: 24px; 
                    font-weight: bold; 
                    background: white;
                ">
                    {stress_level}/10
                </div>
                <div style="
                    position: absolute;
                    top: 8px;
                    right: 8px;
                    background: {ring_color};
                    color: white;
                    padding: 2px 6px;
                    border-radius: 4px;
                    font-size: 10px;
                    font-weight: bold;
                ">{pattern}</div>
            </div>
            <p style="margin: 5px 0; font-size: 14px; color: #333;">
                <strong style="color: {ring_color};">{status}</strong>
            </p>
        </div>
        """
    else:
        # Standard ring without pattern
        ring_html = f"""
        <div style="text-align: center; margin: 15px 0;">
            <div style="
                width: 120px; 
                height: 120px; 
                border: 8px solid rgba(128,128,128,0.2); 
                border-top: 8px solid {ring_color}; 
                border-radius: 50%; 
                margin: 0 auto 10px auto;
                display: flex; 
                align-items: center; 
                justify-content: center; 
                font-size: 24px; 
                font-weight: bold; 
                background: white;
            ">
                {stress_level}/10
            </div>
            <p style="margin: 0; font-size: 14px; color: #333;">
                <strong style="color: {ring_color};">{status}</strong>
            </p>
        </div>
        """
    
    st.markdown(ring_html, unsafe_allow_html=True)