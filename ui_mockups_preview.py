"""
UI Design Mockups - Apple Watch + OURA + Google Education Style
Visual preview of proposed design changes without modifying the main app
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import numpy as np

def show_current_vs_new_design():
    """Show side-by-side comparison of current vs proposed design"""
    st.title("🎨 UI Design Mockups")
    st.markdown("**Preview of Apple Watch + OURA + Google Education Style**")
    
    # Design comparison tabs
    tab1, tab2, tab3 = st.tabs(["Current Design", "Proposed Redesign", "Style Guide"])
    
    with tab1:
        show_current_design_mockup()
    
    with tab2:
        show_proposed_design_mockup()
    
    with tab3:
        show_style_guide()

def show_current_design_mockup():
    """Mockup of current design"""
    st.subheader("Current Dashboard Layout")
    st.info("This represents your current working dashboard")
    
    # Current stress level display
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.metric("Current Stress Level", "6/10", "↑ 1 from yesterday")
    with col2:
        st.metric("Heart Rate", "78 bpm", "")
    with col3:
        st.metric("HRV", "45 ms", "")
    
    # Current stress patterns
    st.subheader("Stress Patterns")
    patterns_data = {
        "Student Behavior": {"freq": 12, "impact": 8.2},
        "Workload": {"freq": 8, "impact": 7.5},
        "Administration": {"freq": 5, "impact": 6.8}
    }
    
    for pattern, data in patterns_data.items():
        st.write(f"**{pattern}**: {data['freq']} mentions, {data['impact']}/10 impact")
    
    # Simple chart
    fig = px.line(x=list(range(7)), y=[4, 6, 5, 7, 6, 8, 6], 
                  title="Stress Levels - Past Week")
    st.plotly_chart(fig, use_container_width=True)

def show_proposed_design_mockup():
    """Mockup of proposed Apple Watch + OURA + Google Education design"""
    st.subheader("Proposed Redesign: Premium Health Interface")
    
    # Add custom CSS for the mockup
    st.markdown("""
    <style>
    .wellness-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 16px;
        color: white;
        text-align: center;
        margin: 10px 0;
    }
    .stress-ring {
        width: 120px;
        height: 120px;
        border: 8px solid rgba(255,255,255,0.3);
        border-top: 8px solid #ff6b6b;
        border-radius: 50%;
        margin: 0 auto 15px auto;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;
        font-weight: bold;
    }
    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 15px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        border-left: 4px solid #4285f4;
        margin: 8px 0;
    }
    .insight-card {
        background: #f8f9ff;
        border-radius: 12px;
        padding: 20px;
        border: 1px solid #e3e8ff;
        margin: 15px 0;
    }
    .coaching-prompt {
        background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
        border-radius: 12px;
        padding: 20px;
        margin: 15px 0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Show multiple color options for stress card
    st.subheader("Stress Card Color Options")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Option 1: Health-focused (OURA style)**")
        st.markdown("""
        <div style="background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%); padding: 20px; border-radius: 16px; color: white; text-align: center; margin: 10px 0;">
            <div style="width: 120px; height: 120px; border: 8px solid rgba(255,255,255,0.3); border-top: 8px solid white; border-radius: 50%; margin: 0 auto 15px auto; display: flex; align-items: center; justify-content: center; font-size: 24px; font-weight: bold;">6/10</div>
            <h3>Moderate Stress</h3>
            <p>Your stress is elevated but manageable</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("**Option 2: Google Education (calm blue)**")
        st.markdown("""
        <div style="background: linear-gradient(135deg, #4285f4 0%, #1a73e8 100%); padding: 20px; border-radius: 16px; color: white; text-align: center; margin: 10px 0;">
            <div style="width: 120px; height: 120px; border: 8px solid rgba(255,255,255,0.3); border-top: 8px solid white; border-radius: 50%; margin: 0 auto 15px auto; display: flex; align-items: center; justify-content: center; font-size: 24px; font-weight: bold;">6/10</div>
            <h3>Moderate Stress</h3>
            <p>Your stress is elevated but manageable</p>
        </div>
        """, unsafe_allow_html=True), unsafe_allow_html=True)
    
    # OURA-style metrics in clean cards
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h4>💓 Heart Rate</h4>
            <h2>78 <span style="font-size:14px; color:#666;">bpm</span></h2>
            <p style="color:#4285f4; margin:0;">+5 from resting</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <h4>🫀 HRV</h4>
            <h2>45 <span style="font-size:14px; color:#666;">ms</span></h2>
            <p style="color:#34a853; margin:0;">Good variability</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <h4>😤 Stress Score</h4>
            <h2>68 <span style="font-size:14px; color:#666;">/100</span></h2>
            <p style="color:#ea4335; margin:0;">Elevated today</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Personal insights (OURA-style cards) - showing 5 stressors like current app
    st.markdown("""
    <div class="insight-card">
        <h4>🎯 Your Main Stress Triggers</h4>
        <div style="display: flex; flex-wrap: wrap; gap: 8px; margin: 15px 0;">
            <span style="background:#ff6b6b; color:white; padding:6px 10px; border-radius:16px; font-size:11px;">
                Student Behavior (12 times)
            </span>
            <span style="background:#feca57; color:white; padding:6px 10px; border-radius:16px; font-size:11px;">
                Workload (8 times)
            </span>
            <span style="background:#48dbfb; color:white; padding:6px 10px; border-radius:16px; font-size:11px;">
                Administration (5 times)
            </span>
            <span style="background:#a55eea; color:white; padding:6px 10px; border-radius:16px; font-size:11px;">
                Time Management (4 times)
            </span>
            <span style="background:#26de81; color:white; padding:6px 10px; border-radius:16px; font-size:11px;">
                Parents (3 times)
            </span>
        </div>
        <p><strong>Insight:</strong> Student behavior challenges spike your stress most significantly</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Smart coaching (Google Education friendly)
    st.markdown("""
    <div class="coaching-prompt">
        <h4>🤔 Coaching Question</h4>
        <p style="font-size: 16px; font-style: italic; margin: 10px 0;">
            "When student behavior becomes challenging, what is one boundary you can set right now to protect your emotional energy?"
        </p>
        <small>Based on your stress patterns and current moderate stress level</small>
    </div>
    """, unsafe_allow_html=True)
    
    # Elegant circular chart (Apple Watch rings style)
    create_circular_progress_chart()

def create_circular_progress_chart():
    """Create Apple Watch-style circular progress chart"""
    st.subheader("Wellness Rings")
    
    # Create circular progress visualization
    fig = go.Figure()
    
    # Stress ring (red)
    fig.add_trace(go.Scatterpolar(
        r=[6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6],
        theta=list(range(0, 360, 33)),
        mode='lines',
        line=dict(color='#ff6b6b', width=15),
        name='Stress Level (6/10)'
    ))
    
    # HRV ring (green)  
    fig.add_trace(go.Scatterpolar(
        r=[7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7],
        theta=list(range(0, 360, 33)),
        mode='lines',
        line=dict(color='#4ecdc4', width=12),
        name='HRV Health (7/10)'
    ))
    
    # Sleep ring (blue)
    fig.add_trace(go.Scatterpolar(
        r=[8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8],
        theta=list(range(0, 360, 33)),
        mode='lines',
        line=dict(color='#45b7d1', width=10),
        name='Sleep Quality (8/10)'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 10]),
            angularaxis=dict(visible=False)
        ),
        showlegend=True,
        title="Daily Wellness Overview",
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)

def show_style_guide():
    """Show the design style guide"""
    st.subheader("Design Style Guide")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🍎 Apple Watch Elements")
        st.markdown("""
        - **Circular progress rings** for key metrics
        - **Bold, large typography** for numbers
        - **Dark backgrounds** with bright accents
        - **Glanceable information** hierarchy
        - **Smooth, rounded corners**
        """)
        
        st.markdown("### 🔵 Google Education Feel")
        st.markdown("""
        - **Material Design** principles
        - **Accessible color palette** (blues, greens)
        - **Clear navigation** and organization
        - **Collaborative, friendly** interface
        - **Professional but approachable**
        """)
    
    with col2:
        st.markdown("### 💍 OURA Ring Inspiration")
        st.markdown("""
        - **Health-focused color coding**
        - **Sophisticated data visualization**
        - **Personal insights** in digestible cards
        - **Wellness scoring** with explanations
        - **Minimalist but informative**
        """)
        
        st.markdown("### 🎨 Color Palette")
        st.markdown("""
        - **Primary**: #4285f4 (Google Blue)
        - **Success**: #34a853 (Healthy Green)  
        - **Warning**: #fbbc04 (Alert Yellow)
        - **Error**: #ea4335 (Stress Red)
        - **Background**: #f8f9ff (Soft Blue-White)
        """)
    
    # Color swatches
    st.markdown("### Color Preview")
    colors_html = """
    <div style="display: flex; gap: 10px; margin: 20px 0;">
        <div style="width: 50px; height: 50px; background: #4285f4; border-radius: 8px;"></div>
        <div style="width: 50px; height: 50px; background: #34a853; border-radius: 8px;"></div>
        <div style="width: 50px; height: 50px; background: #fbbc04; border-radius: 8px;"></div>
        <div style="width: 50px; height: 50px; background: #ea4335; border-radius: 8px;"></div>
        <div style="width: 50px; height: 50px; background: #f8f9ff; border: 1px solid #ccc; border-radius: 8px;"></div>
    </div>
    """
    st.markdown(colors_html, unsafe_allow_html=True)

if __name__ == "__main__":
    show_current_vs_new_design()