"""
Stressor insights module for visualizing and interacting with AI-identified stressors.
This module connects the AI analysis with the Streamlit UI.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import datetime
import os
import json
from typing import List, Dict, Any, Optional

# Import AI analysis functions directly here to avoid circular imports
# These imports will be resolved when the functions are actually called
ai_analysis_functions = None

def get_keyword_fallback_analysis(journal_entries):
    """
    Provide keyword-based analysis when AI is unavailable
    
    Args:
        journal_entries (list): List of journal entries
        
    Returns:
        dict: Basic analysis results
    """
    if not journal_entries:
        return {"stressors": [], "insights": [], "error": False}
    
    # Teaching-specific stress keywords
    stress_keywords = {
        "Workload": ["overwhelmed", "too much", "deadline", "pressure", "behind", "exhausted"],
        "Student Behavior": ["disruptive", "behavior", "difficult student", "classroom management", "discipline"],
        "Administration": ["principal", "admin", "meeting", "evaluation", "requirement", "policy"],
        "Colleagues": ["conflict", "disagreement", "team", "department", "staff"],
        "Parents": ["parent", "complaint", "conference", "communication", "concern"],
        "Technology": ["computer", "tech", "system", "online", "software", "platform"],
        "Time Management": ["time", "schedule", "rushing", "late", "planning", "preparation"]
    }
    
    # Analyze all journal content
    all_text = ""
    stress_levels = []
    entry_count = len(journal_entries)
    
    for entry in journal_entries:
        content = (entry.get('journal_text', '') + ' ' + entry.get('stressors', '')).lower()
        all_text += content + ' '
        
        if entry.get('stress_level'):
            stress_levels.append(entry['stress_level'])
    
    # Count keyword occurrences
    identified_stressors = []
    for category, keywords in stress_keywords.items():
        count = sum(all_text.count(keyword) for keyword in keywords)
        if count > 0:
            identified_stressors.append({
                "name": category,
                "frequency": count,
                "category": "Teaching",
                "impact_score": min(count * 2, 10)
            })
    
    # Generate insights
    insights = []
    if entry_count > 0:
        insights.append(f"Analyzed {entry_count} journal entries")
    
    if stress_levels:
        avg_stress = sum(stress_levels) / len(stress_levels)
        high_stress_days = len([s for s in stress_levels if s > 6])
        insights.append(f"Average stress level: {avg_stress:.1f}/10")
        if high_stress_days > 0:
            insights.append(f"High stress days: {high_stress_days}")
    
    if identified_stressors:
        top_stressor = max(identified_stressors, key=lambda x: x['frequency'])
        insights.append(f"Most frequent concern: {top_stressor['name']}")
    
    return {
        "stressors": identified_stressors,
        "insights": insights,
        "analysis_type": "keyword_based",
        "error": False,
        "last_analyzed": datetime.datetime.now().isoformat()
    }

def import_ai_analysis():
    """Import AI analysis functions only when needed to avoid circular imports"""
    global ai_analysis_functions
    if ai_analysis_functions is None:
        from ai_analysis import get_stressor_insights, get_personalized_recommendations, mark_recommendation_applied
        ai_analysis_functions = {
            'get_stressor_insights': get_stressor_insights,
            'get_personalized_recommendations': get_personalized_recommendations,
            'mark_recommendation_applied': mark_recommendation_applied
        }
    return ai_analysis_functions

def display_stressor_insights(stress_history, journal_entries):
    """
    Display insights about identified stressors
    
    Args:
        stress_history (list): List of stress history entries
        journal_entries (list): List of journal entries
    """
    st.subheader("🎯 AI-Identified Stress Patterns")
    
    if not journal_entries:
        st.info("Create journal entries to get personalized insights about your stress patterns.")
        return
    
    # Add on-demand analysis button
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.write("Get AI-powered insights about your stress patterns and teaching challenges.")
    
    with col2:
        analyze_button = st.button("🔍 Analyze Now", help="Run AI analysis on your journal entries")
    
    # Only run analysis when button is clicked
    if analyze_button:
        # Import AI analysis functions
        analysis_functions = import_ai_analysis()
        
        with st.spinner("Analyzing your stress patterns..."):
            try:
                # Get insights about stressors
                insights = analysis_functions['get_stressor_insights'](stress_history, journal_entries)
                
                # Check if API failed and provide keyword analysis instead
                if isinstance(insights, dict) and ("insufficient_quota" in str(insights) or "OpenAI API error" in str(insights)):
                    st.warning("AI analysis temporarily unavailable. Using keyword-based analysis instead.")
                    insights = get_keyword_fallback_analysis(journal_entries)
                
            except Exception as e:
                if "insufficient_quota" in str(e) or "429" in str(e):
                    st.warning("AI analysis temporarily unavailable. Using keyword-based analysis instead.")
                    insights = get_keyword_fallback_analysis(journal_entries)
                else:
                    st.error(f"Analysis error: {e}")
                    insights = {"stressors": [], "error": True}
            
            # Store results in session state
            st.session_state.stressor_insights = insights
            st.session_state.insights_timestamp = datetime.datetime.now().isoformat()
    
    # Display cached results if available
    if hasattr(st.session_state, 'stressor_insights') and st.session_state.stressor_insights:
        insights = st.session_state.stressor_insights
    else:
        st.info("Click 'Analyze Now' to get AI insights about your stress patterns.")
        return
    
    # Check for API errors and provide fallback analysis
    if isinstance(insights, dict) and (insights.get("error") == True or "OpenAI API error" in str(insights)):
        st.warning("AI analysis temporarily unavailable due to quota limits. Showing keyword-based analysis instead.")
        
        # Provide basic keyword analysis as fallback
        insights = get_keyword_fallback_analysis(journal_entries)
        st.session_state.stressor_insights = insights
    
    # Display last analyzed time if available
    if insights.get("last_analyzed"):
        try:
            last_analyzed = datetime.datetime.fromisoformat(insights["last_analyzed"])
            st.caption(f"Last analyzed: {last_analyzed.strftime('%Y-%m-%d %H:%M')}")
        except (ValueError, TypeError) as e:
            st.caption("Last analyzed: Recently")
    
    # If no insights, show helpful guidance
    if not insights.get("insights"):
        st.info("We're still learning about your teaching experiences.")
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### For better insights:")
            st.markdown("""
            - Write about specific classroom situations
            - Describe your emotions during teaching
            - Mention interactions with students or colleagues
            - Journal regularly to build patterns
            """)
        
        with col2:
            st.markdown("#### Analysis details:")
            st.markdown("""
            - Journal entries are analyzed within 24 hours
            - AI processing may take time for quality results
            - More detailed entries lead to better insights
            - Your most recent entry needs processing
            """)
            
        # Add manual analysis button for immediate insights
        if st.button("Process Entries Now"):
            with st.spinner("Analyzing your journal entries..."):
                try:
                    from ai_analysis import run_scheduled_analysis
                    result = run_scheduled_analysis(journal_entries)
                    if result.get("status") == "success":
                        st.success("Analysis complete! Refresh this page to see your insights.")
                        st.rerun()
                    else:
                        st.warning("Analysis is currently unavailable. Please try again later.")
                except Exception as e:
                    st.error(f"Error during analysis: {str(e)}")
        
        return
    
    # Create DataFrame from insights
    df_insights = pd.DataFrame(insights["insights"])
    
    # Create a stressor impact score for visualization (impact × frequency)
    df_insights["impact_score"] = df_insights["stress_impact"] * df_insights["frequency"]
    
    # Display top stressors in a bar chart
    impact_fig = px.bar(
        df_insights,
        y="name",
        x="impact_score",
        color="category",
        color_discrete_map={
            "student": "#1C7293",
            "colleague": "#F19C79",
            "administrative": "#A97C73",
            "personal": "#8A817C",
            "other": "#B4E3D4"
        },
        labels={"name": "Stressor", "impact_score": "Impact Score", "category": "Category"},
        title="Top Stressors by Impact",
        orientation='h'
    )
    
    impact_fig.update_layout(
        height=300,
        margin=dict(l=20, r=20, t=30, b=20),
        xaxis_title="Impact Score (Stress Impact × Frequency)"
    )
    
    st.plotly_chart(impact_fig, use_container_width=True)
    
    # Create horizontal tabs for different stressor categories
    categories = df_insights["category"].unique().tolist()
    if len(categories) > 1:
        cat_tabs = st.tabs(categories)
        
        for i, category in enumerate(categories):
            with cat_tabs[i]:
                # Filter insights by category
                cat_insights = df_insights[df_insights["category"] == category]
                
                # Display stressors in this category
                for _, row in cat_insights.iterrows():
                    with st.expander(f"{row['name']} (Impact: {row['stress_impact']:.1f}/10)"):
                        st.write(f"**Category:** {row['category']}")
                        st.write(f"**Frequency:** Identified {row['frequency']} times")
                        st.write(f"**Related Keywords:** {', '.join(row['keywords'])}")
    else:
        # Just display all stressors if only one category
        for _, row in df_insights.iterrows():
            with st.expander(f"{row['name']} (Impact: {row['stress_impact']:.1f}/10)"):
                st.write(f"**Category:** {row['category']}")
                st.write(f"**Frequency:** Identified {row['frequency']} times")
                st.write(f"**Related Keywords:** {', '.join(row['keywords'])}")

def display_personalized_recommendations(stress_level, journal_entries=None):
    """
    Display personalized recommendations based on identified stressors
    
    Args:
        stress_level (float): Current stress level
        journal_entries (list, optional): List of journal entries
    """
    st.subheader("Personalized Recommendations")
    
    if stress_level is None:
        st.info("Connect your OURA Ring to get personalized recommendations based on your stress level.")
        return
    
    # Import AI analysis functions
    analysis_functions = import_ai_analysis()
    
    # Get personalized recommendations
    recommendations = analysis_functions['get_personalized_recommendations'](stress_level, journal_entries)
    
    # Check for API errors
    if isinstance(recommendations, dict) and recommendations.get("error") == True:
        st.warning(recommendations.get("error_message", "Unable to generate recommendations. Please try again later."))
        st.info("The system will attempt to provide recommendations when the AI service is available.")
        return
    
    if not recommendations:
        st.info("We're preparing personalized strategies based on your experiences.")
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### Why recommendations matter:")
            st.markdown("""
            - Tailored to your unique teaching challenges
            - Based on evidence-based stress management approaches
            - Designed specifically for classroom environments
            - Adaptive to your current stress level
            """)
        
        with col2:
            st.markdown("#### Getting better recommendations:")
            st.markdown("""
            - Mention specific challenges in your journal
            - Rate which strategies have worked for you before
            - Be specific about classroom situations
            - Share which self-regulation techniques you prefer
            """)
            
        # Add general strategies that could be helpful
        st.markdown("#### In the meantime, try these evidence-based approaches:")
        
        general_strategies = [
            {
                "title": "Two-Minute Mindful Breathing",
                "description": "Take just two minutes between classes to focus on your breathing. Inhale for 4 counts, hold for 2, exhale for 6. This activates your parasympathetic nervous system."
            },
            {
                "title": "Teaching Boundary Setting",
                "description": "Identify one area where you can set a clearer boundary this week. This might be email hours, planning periods, or after-school availability."
            },
            {
                "title": "Micro-Transition Moments",
                "description": "Create a brief ritual when transitioning between teaching tasks. This could be stretching, drinking water, or a quick affirmation."
            }
        ]
        
        # Display general strategies in expandable cards
        for i, strategy in enumerate(general_strategies):
            with st.expander(f"{strategy['title']}"):
                st.write(strategy['description'])
                
        return
    
    # Group recommendations by type
    rec_types = {
        "individual": "Individual Interactions",
        "context": "Context-Specific Strategies",
        "systemic": "Systemic Approaches"
    }
    
    # Create tabs for different recommendation types
    rec_tabs = st.tabs(list(rec_types.values()))
    
    # Display recommendations by type
    for i, (rec_type, type_name) in enumerate(rec_types.items()):
        with rec_tabs[i]:
            # Filter recommendations by type
            type_recs = [r for r in recommendations if r.get("type") == rec_type]
            
            if not type_recs:
                st.info(f"No {type_name.lower()} recommendations available yet.")
                continue
            
            # Display each recommendation
            for rec in type_recs:
                with st.expander(rec["title"]):
                    st.write(rec["description"])
                    
                    st.divider()
                    
                    # Quick implementation in highlighted box
                    st.markdown(
                        f"""
                        <div style="background-color: #e6f2ff; padding: 10px; border-radius: 5px;">
                            <strong>Quick Implementation:</strong> {rec["quick_implementation"]}
                        </div>
                        """, 
                        unsafe_allow_html=True
                    )
                    
                    st.write(f"**Expected Benefit:** {rec['expected_benefit']}")
                    
                    # Mark as applied button with effectiveness rating
                    if st.button("I've tried this", key=f"applied_{rec['id']}"):
                        effectiveness = st.slider(
                            "How effective was this recommendation? (1-10)", 
                            1, 10, 5,
                            key=f"effect_{rec['id']}"
                        )
                        # Import AI analysis functions
                        analysis_functions = import_ai_analysis()
                        
                        if analysis_functions['mark_recommendation_applied'](rec["id"], effectiveness):
                            st.success("Thank you for your feedback! This helps improve future recommendations.")
                            st.rerun()