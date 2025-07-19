"""
Dynamic Stress Ring Component
Creates Apple Watch-style circular progress rings that change color based on stress level
"""

import streamlit as st

def create_stress_ring(stress_level, size="large"):
    """
    Create a circular stress ring that changes color based on stress level
    
    Args:
        stress_level (int): Stress level from 1-10
        size (str): "small", "medium", or "large"
    """
    
    # Determine ring color based on stress level
    if stress_level <= 3:
        ring_color = "#27ae60"  # Green for low stress
        status_text = "Low Stress"
    elif stress_level <= 6:
        ring_color = "#feca57"  # Yellow for moderate stress  
        status_text = "Moderate Stress"
    else:
        ring_color = "#e74c3c"  # Red for high stress
        status_text = "High Stress"
    
    # Determine size parameters
    if size == "small":
        ring_size = 80
        border_width = 6
        font_size = 16
        text_size = 12
    elif size == "medium":
        ring_size = 100
        border_width = 7
        font_size = 20
        text_size = 14
    else:  # large
        ring_size = 120
        border_width = 8
        font_size = 24
        text_size = 16
    
    # Calculate progress for partial ring (Apple Watch style)
    progress_degrees = (stress_level / 10) * 360
    
    # Create the ring HTML
    ring_html = f"""
    <div style="text-align: center; margin: 15px 0;">
        <div style="
            width: {ring_size}px; 
            height: {ring_size}px; 
            border: {border_width}px solid rgba(255,255,255,0.2); 
            border-top: {border_width}px solid {ring_color}; 
            border-radius: 50%; 
            margin: 0 auto 10px auto; 
            display: flex; 
            align-items: center; 
            justify-content: center; 
            font-size: {font_size}px; 
            font-weight: bold; 
            color: {ring_color}; 
            background: white;
            transform: rotate(-90deg);
        ">
            <span style="transform: rotate(90deg);">{stress_level}/10</span>
        </div>
        <p style="margin: 0; font-size: {text_size}px; color: #666;">
            <strong style="color: {ring_color};">{status_text}</strong>
        </p>
    </div>
    """
    
    st.markdown(ring_html, unsafe_allow_html=True)
    
    return ring_color, status_text

def create_full_stress_card(stress_level, theme="education_blue"):
    """
    Create a complete stress card with dynamic ring in the chosen theme
    
    Args:
        stress_level (int): Current stress level 1-10
        theme (str): "education_blue", "health_red", or "wellness_green"
    """
    
    ring_color, status_text = get_stress_ring_properties(stress_level)
    
    if theme == "education_blue":
        background = "linear-gradient(135deg, #4285f4 0%, #1a73e8 100%)"
        shadow_color = "rgba(66, 133, 244, 0.3)"
    elif theme == "health_red":
        background = "linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%)"
        shadow_color = "rgba(255, 107, 107, 0.3)"
    else:  # wellness_green
        background = "linear-gradient(135deg, #48c78e 0%, #06d6a0 100%)"
        shadow_color = "rgba(72, 199, 142, 0.3)"
    
    # Get appropriate message based on stress level
    if stress_level <= 3:
        message = "You're in a great space - maintain this calm energy"
    elif stress_level <= 6:
        message = "You're managing well - stay focused on what you can control"
    else:
        message = "Take a moment to breathe - you've got this"
    
    card_html = f"""
    <div style="
        background: {background};
        padding: 20px;
        border-radius: 16px;
        color: white;
        text-align: center;
        margin: 10px 0;
        box-shadow: 0 8px 25px {shadow_color};
    ">
        <div style="
            width: 120px; 
            height: 120px; 
            border: 8px solid rgba(255,255,255,0.2); 
            border-top: 8px solid {ring_color}; 
            border-radius: 50%; 
            margin: 0 auto 15px auto; 
            display: flex; 
            align-items: center; 
            justify-content: center; 
            font-size: 24px; 
            font-weight: bold;
        ">{stress_level}/10</div>
        <h3>{status_text}</h3>
        <p>{message}</p>
    </div>
    """
    
    st.markdown(card_html, unsafe_allow_html=True)

def get_stress_ring_properties(stress_level):
    """Helper function to get ring color and status text"""
    if stress_level <= 3:
        return "#27ae60", "Low Stress"
    elif stress_level <= 6:
        return "#feca57", "Moderate Stress"
    else:
        return "#e74c3c", "High Stress"

def show_stress_level_examples():
    """Show examples of different stress levels with dynamic rings"""
    st.subheader("Dynamic Stress Ring Examples")
    st.markdown("The ring color automatically changes based on your stress level:")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        create_stress_ring(2, "medium")
    
    with col2:
        create_stress_ring(6, "medium")
    
    with col3:
        create_stress_ring(9, "medium")