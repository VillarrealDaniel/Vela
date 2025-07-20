"""
Enhanced UI Design Mockups - Multiple color schemes and 5 stressor display
Updated based on user feedback for more stressors and different color options
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import numpy as np

def show_enhanced_mockups():
    """Show enhanced mockups with multiple color schemes and 5 stressors"""
    st.title("🎨 Enhanced UI Design Options")
    st.markdown("**Updated mockups with 5 stressors and alternative color schemes**")
    
    # Color scheme options
    tab1, tab2, tab3 = st.tabs(["Health Red Theme", "Education Blue Theme", "Wellness Green Theme"])
    
    with tab1:
        show_health_red_theme()
    
    with tab2:
        show_education_blue_theme()
    
    with tab3:
        show_wellness_green_theme()

def show_health_red_theme():
    """OURA-inspired health theme with red stress indicators"""
    st.subheader("Health Red Theme (OURA-inspired)")
    
    # Add theme-specific CSS
    st.markdown("""
    <style>
    .health-red-card {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%);
        padding: 20px;
        border-radius: 16px;
        color: white;
        text-align: center;
        margin: 10px 0;
        box-shadow: 0 8px 25px rgba(255, 107, 107, 0.3);
    }
    .health-metric-card {
        background: white;
        border-radius: 12px;
        padding: 15px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.1);
        border-left: 4px solid #ff6b6b;
        margin: 8px 0;
    }
    .health-insight-card {
        background: #fff5f5;
        border-radius: 12px;
        padding: 20px;
        border: 1px solid #fed7d7;
        margin: 15px 0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Main stress card
    st.markdown("""
    <div class="health-red-card">
        <div style="width: 120px; height: 120px; border: 8px solid rgba(255,255,255,0.3); border-top: 8px solid white; border-radius: 50%; margin: 0 auto 15px auto; display: flex; align-items: center; justify-content: center; font-size: 24px; font-weight: bold;">6/10</div>
        <h3>Moderate Stress</h3>
        <p>Your stress is elevated but manageable</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Metrics row
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="health-metric-card">
            <h4>💓 Heart Rate</h4>
            <h2>78 <span style="font-size:14px; color:#666;">bpm</span></h2>
            <p style="color:#ff6b6b; margin:0;">+5 from resting</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="health-metric-card">
            <h4>🫀 HRV</h4>
            <h2>45 <span style="font-size:14px; color:#666;">ms</span></h2>
            <p style="color:#34a853; margin:0;">Good variability</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="health-metric-card">
            <h4>😤 Stress Score</h4>
            <h2>68 <span style="font-size:14px; color:#666;">/100</span></h2>
            <p style="color:#ff6b6b; margin:0;">Elevated today</p>
        </div>
        """, unsafe_allow_html=True)
    
    # 5 stressors as requested
    st.markdown("""
    <div class="health-insight-card">
        <h4>🎯 Your Main Stress Triggers (5 Most Common)</h4>
        <div style="display: flex; flex-wrap: wrap; gap: 8px; margin: 15px 0;">
            <span style="background:#ff6b6b; color:white; padding:8px 12px; border-radius:18px; font-size:12px; font-weight:500;">
                Student Behavior (12 times)
            </span>
            <span style="background:#feca57; color:white; padding:8px 12px; border-radius:18px; font-size:12px; font-weight:500;">
                Workload Pressure (8 times)
            </span>
            <span style="background:#48dbfb; color:white; padding:8px 12px; border-radius:18px; font-size:12px; font-weight:500;">
                Administration (5 times)
            </span>
            <span style="background:#a55eea; color:white; padding:8px 12px; border-radius:18px; font-size:12px; font-weight:500;">
                Time Management (4 times)
            </span>
            <span style="background:#26de81; color:white; padding:8px 12px; border-radius:18px; font-size:12px; font-weight:500;">
                Parent Communication (3 times)
            </span>
        </div>
        <p><strong>Insight:</strong> Student behavior challenges spike your stress most significantly, followed by workload pressure during busy periods.</p>
    </div>
    """, unsafe_allow_html=True)

def show_education_blue_theme():
    """Google Education-inspired calm blue theme with dynamic stress ring"""
    st.subheader("Education Blue Theme (Google-inspired) - With Dynamic Stress Ring")
    
    # Add theme-specific CSS
    st.markdown("""
    <style>
    .edu-blue-card {
        background: linear-gradient(135deg, #4285f4 0%, #1a73e8 100%);
        padding: 20px;
        border-radius: 16px;
        color: white;
        text-align: center;
        margin: 10px 0;
        box-shadow: 0 8px 25px rgba(66, 133, 244, 0.3);
    }
    .edu-metric-card {
        background: white;
        border-radius: 12px;
        padding: 15px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.08);
        border-left: 4px solid #4285f4;
        margin: 8px 0;
    }
    .edu-insight-card {
        background: #f8f9ff;
        border-radius: 12px;
        padding: 20px;
        border: 1px solid #e8eaff;
        margin: 15px 0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Main stress card with dynamic stress-level colored ring
    st.markdown("""
    <div class="edu-blue-card">
        <div style="width: 120px; height: 120px; border: 8px solid rgba(255,255,255,0.2); border-top: 8px solid #feca57; border-radius: 50%; margin: 0 auto 15px auto; display: flex; align-items: center; justify-content: center; font-size: 24px; font-weight: bold;">6/10</div>
        <h3>Moderate Stress</h3>
        <p>You're managing well - stay focused on what you can control</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Show different stress level colors
    st.markdown("**Ring Color Changes Based on Stress Level:**")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div style="text-align: center; margin: 10px 0;">
            <div style="width: 80px; height: 80px; border: 6px solid rgba(255,255,255,0.2); border-top: 6px solid #27ae60; border-radius: 50%; margin: 0 auto 10px auto; display: flex; align-items: center; justify-content: center; font-size: 16px; font-weight: bold; color: #27ae60; background: white;">3/10</div>
            <p style="margin: 0; font-size: 12px;"><strong>Low Stress</strong><br>Green Ring</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="text-align: center; margin: 10px 0;">
            <div style="width: 80px; height: 80px; border: 6px solid rgba(255,255,255,0.2); border-top: 6px solid #feca57; border-radius: 50%; margin: 0 auto 10px auto; display: flex; align-items: center; justify-content: center; font-size: 16px; font-weight: bold; color: #feca57; background: white;">6/10</div>
            <p style="margin: 0; font-size: 12px;"><strong>Moderate Stress</strong><br>Yellow Ring</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style="text-align: center; margin: 10px 0;">
            <div style="width: 80px; height: 80px; border: 6px solid rgba(255,255,255,0.2); border-top: 6px solid #e74c3c; border-radius: 50%; margin: 0 auto 10px auto; display: flex; align-items: center; justify-content: center; font-size: 16px; font-weight: bold; color: #e74c3c; background: white;">9/10</div>
            <p style="margin: 0; font-size: 12px;"><strong>High Stress</strong><br>Red Ring</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Show accessible progress rings
    st.markdown("---")
    st.subheader("♿ Accessible Progress Rings")
    st.markdown("Rings include visual patterns for users with color vision differences:")
    
    from accessibility_charts import create_accessible_progress_ring
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("**Low Stress (with /// pattern)**")
        create_accessible_progress_ring(3, include_pattern=True)
    
    with col2:
        st.markdown("**Moderate Stress (with XXX pattern)**")
        create_accessible_progress_ring(6, include_pattern=True)
    
    with col3:
        st.markdown("**High Stress (with !!! pattern)**")
        create_accessible_progress_ring(9, include_pattern=True), unsafe_allow_html=True)
    
    # Educational-friendly metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="edu-metric-card">
            <h4>💓 Heart Rate</h4>
            <h2>78 <span style="font-size:14px; color:#666;">bpm</span></h2>
            <p style="color:#4285f4; margin:0;">Slightly elevated</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="edu-metric-card">
            <h4>🫀 Heart Variability</h4>
            <h2>45 <span style="font-size:14px; color:#666;">ms</span></h2>
            <p style="color:#34a853; margin:0;">Healthy range</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="edu-metric-card">
            <h4>🎯 Wellness Score</h4>
            <h2>68 <span style="font-size:14px; color:#666;">/100</span></h2>
            <p style="color:#4285f4; margin:0;">Room for improvement</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Educational-friendly stressor display
    st.markdown("""
    <div class="edu-insight-card">
        <h4>📚 Teaching Stress Patterns (Top 5 Areas)</h4>
        <div style="display: flex; flex-wrap: wrap; gap: 8px; margin: 15px 0;">
            <span style="background:#4285f4; color:white; padding:8px 12px; border-radius:20px; font-size:12px;">
                🎭 Student Behavior (12 times)
            </span>
            <span style="background:#34a853; color:white; padding:8px 12px; border-radius:20px; font-size:12px;">
                📋 Workload (8 times)
            </span>
            <span style="background:#ea4335; color:white; padding:8px 12px; border-radius:20px; font-size:12px;">
                🏢 Administration (5 times)
            </span>
            <span style="background:#fbbc04; color:black; padding:8px 12px; border-radius:20px; font-size:12px;">
                ⏰ Time Pressure (4 times)
            </span>
            <span style="background:#9c27b0; color:white; padding:8px 12px; border-radius:20px; font-size:12px;">
                👨‍👩‍👧‍👦 Parent Meetings (3 times)
            </span>
        </div>
        <p><strong>Teaching Insight:</strong> Classroom management continues to be your primary stress trigger. Consider implementing new behavior strategies during your planning period.</p>
    </div>
    """, unsafe_allow_html=True)

def show_wellness_green_theme():
    """Wellness-focused green theme"""
    st.subheader("Wellness Green Theme (Calm & Growth-focused)")
    
    # Add theme-specific CSS
    st.markdown("""
    <style>
    .wellness-green-card {
        background: linear-gradient(135deg, #48c78e 0%, #06d6a0 100%);
        padding: 20px;
        border-radius: 16px;
        color: white;
        text-align: center;
        margin: 10px 0;
        box-shadow: 0 8px 25px rgba(72, 199, 142, 0.3);
    }
    .wellness-metric-card {
        background: white;
        border-radius: 12px;
        padding: 15px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.08);
        border-left: 4px solid #48c78e;
        margin: 8px 0;
    }
    .wellness-insight-card {
        background: #f0fdf4;
        border-radius: 12px;
        padding: 20px;
        border: 1px solid #d1fae5;
        margin: 15px 0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Growth-focused stress card
    st.markdown("""
    <div class="wellness-green-card">
        <div style="width: 120px; height: 120px; border: 8px solid rgba(255,255,255,0.3); border-top: 8px solid white; border-radius: 50%; margin: 0 auto 15px auto; display: flex; align-items: center; justify-content: center; font-size: 24px; font-weight: bold;">6/10</div>
        <h3>Growing Through Challenge</h3>
        <p>Your body is responding to stress - this is normal and manageable</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Wellness metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="wellness-metric-card">
            <h4>💚 Heart Rate</h4>
            <h2>78 <span style="font-size:14px; color:#666;">bpm</span></h2>
            <p style="color:#48c78e; margin:0;">Active but controlled</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="wellness-metric-card">
            <h4>🌱 Recovery Score</h4>
            <h2>45 <span style="font-size:14px; color:#666;">ms</span></h2>
            <p style="color:#34a853; margin:0;">Building resilience</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="wellness-metric-card">
            <h4>🌿 Balance Score</h4>
            <h2>68 <span style="font-size:14px; color:#666;">/100</span></h2>
            <p style="color:#48c78e; margin:0;">Opportunity for growth</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Growth-focused stressor display
    st.markdown("""
    <div class="wellness-insight-card">
        <h4>🌱 Growth Areas (Your Top 5 Learning Opportunities)</h4>
        <div style="display: flex; flex-wrap: wrap; gap: 8px; margin: 15px 0;">
            <span style="background:#ef476f; color:white; padding:8px 12px; border-radius:20px; font-size:12px;">
                🎭 Student Relationships (12 growth moments)
            </span>
            <span style="background:#ffd166; color:black; padding:8px 12px; border-radius:20px; font-size:12px;">
                ⚖️ Work Balance (8 learning experiences)
            </span>
            <span style="background:#06d6a0; color:white; padding:8px 12px; border-radius:20px; font-size:12px;">
                🤝 Leadership Skills (5 opportunities)
            </span>
            <span style="background:#118ab2; color:white; padding:8px 12px; border-radius:20px; font-size:12px;">
                ⏳ Time Mastery (4 practice moments)
            </span>
            <span style="background:#9d4edd; color:white; padding:8px 12px; border-radius:20px; font-size:12px;">
                💬 Communication (3 chances to improve)
            </span>
        </div>
        <p><strong>Growth Insight:</strong> Your student relationship challenges are actually opportunities to develop stronger classroom management skills. Each difficult moment is building your teaching expertise.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Add accessibility demonstration
    st.markdown("---")
    st.subheader("♿ Accessibility Features")
    from accessibility_charts import show_accessibility_examples
    show_accessibility_examples()
    
    # Add accessibility demonstration
    st.markdown("---")
    st.subheader("♿ Accessibility Features")
    from accessibility_charts import show_accessibility_examples
    show_accessibility_examples()

if __name__ == "__main__":
    show_enhanced_mockups()