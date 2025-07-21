"""
OURA + Apple Watch Health Suite Design Mockup
Combines the encouraging wellness content with authentic health device aesthetics
"""

import streamlit as st

def show_oura_apple_design():
    """Show OURA + Apple Watch inspired design with wellness messaging"""
    
    st.title("🍃 OURA + Apple Watch Health Design")
    st.markdown("**Encouraging wellness content with authentic health device aesthetics**")
    
    # Add OURA + Apple Watch inspired CSS
    st.markdown("""
    <style>
    .health-card {
        background: linear-gradient(135deg, #000000 0%, #1c1c1e 100%);
        border-radius: 20px;
        padding: 24px;
        color: white;
        text-align: center;
        margin: 16px 0;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    .oura-metric {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 20px;
        margin: 12px 0;
        text-align: center;
    }
    .wellness-insight {
        background: linear-gradient(135deg, rgba(52, 168, 83, 0.15) 0%, rgba(52, 168, 83, 0.05) 100%);
        border: 1px solid rgba(52, 168, 83, 0.2);
        border-radius: 16px;
        padding: 24px;
        margin: 20px 0;
        backdrop-filter: blur(10px);
    }
    .growth-tag {
        background: rgba(52, 168, 83, 0.2);
        color: #1a5928;
        padding: 8px 16px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
        margin: 4px;
        display: inline-block;
        border: 1px solid rgba(52, 168, 83, 0.4);
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Main health card with OURA-style circular progress
    st.markdown("""
    <div class="health-card">
        <div style="
            width: 140px; 
            height: 140px; 
            border: 8px solid rgba(255, 255, 255, 0.1); 
            border-top: 8px solid #34a853; 
            border-radius: 50%; 
            margin: 0 auto 20px auto; 
            display: flex; 
            align-items: center; 
            justify-content: center; 
            font-size: 28px; 
            font-weight: 600;
            position: relative;
            background: radial-gradient(circle, rgba(52, 168, 83, 0.1) 0%, transparent 70%);
        ">
            6<span style="font-size: 18px; opacity: 0.7;">/10</span>
        </div>
        <h2 style="margin: 0 0 12px 0; font-weight: 600;">Growing Through Challenge</h2>
        <p style="margin: 0; font-size: 16px; opacity: 0.8; line-height: 1.4;">Your body is responding to stress - this is normal and manageable</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Apple Watch style metrics row
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="oura-metric">
            <div style="font-size: 32px; margin-bottom: 8px;">💚</div>
            <h3 style="margin: 8px 0 4px 0; font-weight: 600;">Heart Rate</h3>
            <h2 style="margin: 0; color: #34a853;">78</h2>
            <p style="margin: 4px 0 0 0; font-size: 12px; opacity: 0.7;">Active but controlled</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="oura-metric">
            <div style="font-size: 32px; margin-bottom: 8px;">🌱</div>
            <h3 style="margin: 8px 0 4px 0; font-weight: 600;">Recovery</h3>
            <h2 style="margin: 0; color: #34a853;">85%</h2>
            <p style="margin: 4px 0 0 0; font-size: 12px; opacity: 0.7;">Building resilience</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="oura-metric">
            <div style="font-size: 32px; margin-bottom: 8px;">⚖️</div>
            <h3 style="margin: 8px 0 4px 0; font-weight: 600;">Balance</h3>
            <h2 style="margin: 0; color: #34a853;">68</h2>
            <p style="margin: 4px 0 0 0; font-size: 12px; opacity: 0.7;">Growth opportunity</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Wellness-focused growth insights
    st.markdown("""
    <div class="wellness-insight">
        <h3 style="margin: 0 0 20px 0; color: #34a853; font-weight: 600;">🌱 Your Growth Journey</h3>
        <p style="margin: 0 0 20px 0; line-height: 1.6; color: #333;">
            <strong>Today's Insight:</strong> Your student relationship challenges are actually opportunities to develop stronger classroom management skills. Each difficult moment is building your teaching expertise and resilience.
        </p>
        <div style="margin: 20px 0;">
            <span class="growth-tag">🎭 Student Relationships (12 growth moments)</span>
            <span class="growth-tag">⚖️ Work Balance (8 learning experiences)</span>
            <span class="growth-tag">🤝 Leadership Skills (5 opportunities)</span>
            <span class="growth-tag">⏳ Time Mastery (4 practice moments)</span>
            <span class="growth-tag">💬 Communication (3 improvements)</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Apple Watch style recommendations
    st.markdown("### 🎯 Personalized For You")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div style="
            background: rgba(52, 168, 83, 0.1);
            border: 1px solid rgba(52, 168, 83, 0.3);
            border-radius: 16px;
            padding: 20px;
            margin: 10px 0;
        ">
            <h4 style="margin: 0 0 12px 0; color: #34a853;">🫁 Mindful Moment</h4>
            <p style="margin: 0; line-height: 1.5;">Take three deep breaths and remind yourself: "I am capable of handling this challenge, and each experience is helping me grow stronger."</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="
            background: rgba(52, 168, 83, 0.1);
            border: 1px solid rgba(52, 168, 83, 0.3);
            border-radius: 16px;
            padding: 20px;
            margin: 10px 0;
        ">
            <h4 style="margin: 0 0 12px 0; color: #34a853;">💪 Strength Building</h4>
            <p style="margin: 0; line-height: 1.5;">Consider how today's classroom challenges are developing your teaching expertise. You're not just surviving - you're thriving and learning.</p>
        </div>
        """, unsafe_allow_html=True)
    
    # OURA-style daily summary
    st.markdown("---")
    st.markdown("### 📊 Your Wellness Summary")
    
    # Create columns for better visual layout
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, rgba(52, 168, 83, 0.15) 0%, rgba(52, 168, 83, 0.05) 100%);
            border-radius: 16px;
            padding: 20px;
            text-align: center;
            border: 1px solid rgba(52, 168, 83, 0.2);
        ">
            <div style="color: #34a853; font-size: 32px; font-weight: 700; margin-bottom: 8px;">6/10</div>
            <div style="color: #1a5928; font-weight: 600; margin-bottom: 8px;">Stress Level</div>
            <div style="width: 100%; height: 6px; background: rgba(52, 168, 83, 0.2); border-radius: 3px; margin: 12px 0;">
                <div style="width: 60%; height: 100%; background: #34a853; border-radius: 3px;"></div>
            </div>
            <div style="color: #1a5928; font-size: 12px; opacity: 0.8;">Manageable range</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, rgba(52, 168, 83, 0.15) 0%, rgba(52, 168, 83, 0.05) 100%);
            border-radius: 16px;
            padding: 20px;
            text-align: center;
            border: 1px solid rgba(52, 168, 83, 0.2);
        ">
            <div style="color: #34a853; font-size: 32px; font-weight: 700; margin-bottom: 8px;">85%</div>
            <div style="color: #1a5928; font-weight: 600; margin-bottom: 8px;">Recovery Score</div>
            <div style="width: 100%; height: 6px; background: rgba(52, 168, 83, 0.2); border-radius: 3px; margin: 12px 0;">
                <div style="width: 85%; height: 100%; background: #34a853; border-radius: 3px;"></div>
            </div>
            <div style="color: #1a5928; font-size: 12px; opacity: 0.8;">Strong resilience</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, rgba(52, 168, 83, 0.15) 0%, rgba(52, 168, 83, 0.05) 100%);
            border-radius: 16px;
            padding: 20px;
            text-align: center;
            border: 1px solid rgba(52, 168, 83, 0.2);
        ">
            <div style="color: #34a853; font-size: 32px; font-weight: 700; margin-bottom: 8px;">12</div>
            <div style="color: #1a5928; font-weight: 600; margin-bottom: 8px;">Growth Moments</div>
            <div style="width: 100%; height: 6px; background: rgba(52, 168, 83, 0.2); border-radius: 3px; margin: 12px 0;">
                <div style="width: 80%; height: 100%; background: #34a853; border-radius: 3px;"></div>
            </div>
            <div style="color: #1a5928; font-size: 12px; opacity: 0.8;">Building expertise</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Key insight below the metrics
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, rgba(52, 168, 83, 0.1) 0%, rgba(52, 168, 83, 0.05) 100%);
        border-radius: 16px;
        padding: 20px;
        margin: 20px 0;
        text-align: center;
        border: 1px solid rgba(52, 168, 83, 0.2);
    ">
        <span style="background: rgba(52, 168, 83, 0.2); color: #1a5928; padding: 6px 16px; border-radius: 20px; font-size: 12px; font-weight: 600;">TODAY'S PROGRESS</span>
        <p style="margin: 16px 0 0 0; color: #1a5928; font-size: 16px; line-height: 1.5; font-weight: 500;">
            <strong>Key insight:</strong> You're in a growth phase. Your body and mind are adapting to teaching challenges, building resilience and expertise. Trust the process.
        </p>
    </div>
    """, unsafe_allow_html=True)

def show_comparison_with_current():
    """Show side-by-side comparison with current design"""
    
    st.subheader("Design Comparison")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Current Design")
        st.markdown("""
        <div style="background-color: #f9c74f; padding: 6px; border-radius: 4px; text-align: center; margin-bottom: 8px; max-width: 120px;">
            <h4 style="margin:0; color: white; font-size: 18px;">6/10</h4>
            <p style="margin:0; color: white; font-size: 10px;">Stress Level</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("**Current messaging:**")
        st.info("Your stress level is moderate.")
    
    with col2:
        st.markdown("### OURA + Apple Watch Design")
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #000000 0%, #1c1c1e 100%);
            border-radius: 20px;
            padding: 20px;
            color: white;
            text-align: center;
            margin: 16px 0;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
            border: 1px solid rgba(255, 255, 255, 0.1);
            max-width: 280px;
        ">
            <div style="
                width: 100px; 
                height: 100px; 
                border: 6px solid rgba(255, 255, 255, 0.1); 
                border-top: 6px solid #34a853; 
                border-radius: 50%; 
                margin: 0 auto 16px auto; 
                display: flex; 
                align-items: center; 
                justify-content: center; 
                font-size: 20px; 
                font-weight: 600;
                background: radial-gradient(circle, rgba(52, 168, 83, 0.1) 0%, transparent 70%);
            ">6/10</div>
            <h4 style="margin: 0 0 8px 0; font-weight: 600;">Growing Through Challenge</h4>
            <p style="margin: 0; font-size: 12px; opacity: 0.8;">Your body is responding to stress - this is normal and manageable</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("**New encouraging messaging:**")
        st.success("Growing Through Challenge - Your body is responding to stress - this is normal and manageable")

if __name__ == "__main__":
    show_oura_apple_design()