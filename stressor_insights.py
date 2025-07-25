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

def get_analytics_manager():
    """Get analytics manager instance for stressor tracking"""
    try:
        from analytics_manager import get_analytics_manager
        return get_analytics_manager()
    except ImportError:
        return None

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
        # Use a fixed key to prevent duplicates
        analyze_button = st.button("🔍 Analyze Now", help="Run AI analysis on your journal entries", key="stressor_analyze_button")
    
    # Only run analysis when button is clicked
    if analyze_button:
        # Import AI analysis functions
        analysis_functions = import_ai_analysis()
        
        with st.spinner("Analyzing your stress patterns..."):
            # Always use smart analysis (no AI calls) to preserve quota
            from smart_analysis import smart_journal_analysis
            insights = smart_journal_analysis(journal_entries)
            
            # Show efficiency message
            if len(insights.get("stressors", [])) > 0:
                st.success(f"Analysis complete: Found {len(insights['stressors'])} stress patterns using keyword analysis")
            else:
                st.info("Using enhanced keyword-based analysis to preserve OpenAI quota")
            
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
    if isinstance(insights, dict) and (insights.get("error") == True or "OpenAI API error" in str(insights) or "insufficient_quota" in str(insights)):
        error_msg = insights.get("error_message", "AI analysis temporarily unavailable")
        st.warning(f"💡 {error_msg}")
        
        # Show keyword-based analysis instead
        st.info("Using keyword-based analysis as backup:")
        insights = get_keyword_fallback_analysis(journal_entries)
        insights["fallback_mode"] = True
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
        if st.button("Process Entries Now", key="process_entries_button"):
            with st.spinner("Analyzing your journal entries..."):
                # Use smart analysis to avoid API calls
                from smart_analysis import smart_journal_analysis
                insights = smart_journal_analysis(journal_entries)
                st.session_state.stressor_insights = insights
                st.session_state.insights_timestamp = datetime.datetime.now().isoformat()
                st.success("Enhanced keyword analysis complete!")
                st.rerun()
        
        return
    
    # Create DataFrame from stressors for visualization
    if insights.get("stressors"):
        stressor_list = []
        for stressor in insights["stressors"]:
            if isinstance(stressor, dict):
                stressor_list.append({
                    "name": stressor.get("name", "Unknown"),
                    "frequency": stressor.get("frequency", 1),
                    "category": stressor.get("category", "General"),
                    "impact_score": stressor.get("impact_score", 5)
                })
        
        df_insights = pd.DataFrame(stressor_list)
    else:
        df_insights = pd.DataFrame()
    
    # Display stressor insights if we have data
    if not df_insights.empty:
        # Log stressors for analytics
        analytics = get_analytics_manager()
        if analytics:
            for stressor in insights.get("stressors", []):
                if isinstance(stressor, dict):
                    analytics.log_stressor_identified(
                        stressor_name=stressor.get("name", "Unknown"),
                        category=stressor.get("category", "General"), 
                        impact_score=stressor.get("impact_score", 5)
                    )
        
        # Display top stressors in wellness-themed cards first
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, rgba(52, 168, 83, 0.1) 0%, rgba(52, 168, 83, 0.05) 100%);
            border-radius: 16px;
            padding: 20px;
            margin: 15px 0;
            border: 1px solid rgba(52, 168, 83, 0.2);
        ">
            <h4 style="margin: 0 0 15px 0; color: #34a853; font-weight: 600;">🎯 Your Growth Opportunities</h4>
            <p style="color: #1a5928; margin: 0 0 15px 0; font-size: 14px;">
                These patterns show areas where you're building resilience and expertise
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Create wellness-themed cards for top 5 stressors
        top_stressors = df_insights.nlargest(5, 'impact_score')
        
        for i, (_, stressor) in enumerate(top_stressors.iterrows()):
            # Wellness-focused reframing
            stressor_name_lower = str(stressor['name']).lower()
            if "student" in stressor_name_lower or "behavior" in stressor_name_lower:
                growth_message = "Building classroom management expertise"
                icon = "🎭"
            elif "workload" in stressor_name_lower or "time" in stressor_name_lower:
                growth_message = "Developing time mastery skills"
                icon = "⏰"
            elif "admin" in stressor_name_lower or "meeting" in stressor_name_lower:
                growth_message = "Strengthening professional communication"
                icon = "🏢"
            elif "parent" in stressor_name_lower:
                growth_message = "Enhancing collaboration abilities"
                icon = "👨‍👩‍👧‍👦"
            elif "curriculum" in stressor_name_lower or "lesson" in stressor_name_lower or "teaching" in stressor_name_lower:
                growth_message = "Developing curriculum expertise"
                icon = "📚"
            else:
                growth_message = "Growing through this challenge"
                icon = "🌱"
            
            # Calculate progress bar percentage
            progress_width = min(100, (float(stressor['impact_score']) / 10) * 100)
            
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, rgba(52, 168, 83, 0.08) 0%, rgba(52, 168, 83, 0.02) 100%);
                border-radius: 12px;
                padding: 16px;
                margin: 10px 0;
                border: 1px solid rgba(52, 168, 83, 0.15);
                position: relative;
            ">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <span style="font-size: 18px;">{icon}</span>
                        <strong style="color: #1a5928;">{stressor['name']}</strong>
                    </div>
                    <div style="
                        background: rgba(52, 168, 83, 0.2);
                        color: #1a5928;
                        padding: 4px 12px;
                        border-radius: 16px;
                        font-size: 12px;
                        font-weight: 600;
                    ">{stressor['frequency']} times</div>
                </div>
                <p style="color: #1a5928; margin: 0 0 10px 0; font-size: 13px; opacity: 0.8;">{growth_message}</p>
                <div style="width: 100%; height: 6px; background: rgba(52, 168, 83, 0.2); border-radius: 3px;">
                    <div style="width: {progress_width}%; height: 100%; background: #34a853; border-radius: 3px;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Optional: Keep the chart but style it with wellness theme
        if st.checkbox("Show detailed impact chart", key="show_impact_chart"):
            impact_fig = px.bar(
                df_insights,
                y="name",
                x="impact_score",
                color="category",
                color_discrete_map={
                    "Teaching": "#34a853",
                    "Student": "#2d8f3f", 
                    "Administrative": "#267a32",
                    "Personal": "#1f6629",
                    "General": "#52c263"
                },
                labels={"name": "Growth Area", "impact_score": "Growth Impact", "category": "Category"},
                title="Growth Areas by Development Potential",
                orientation='h'
            )
            
            impact_fig.update_layout(
                height=300,
                margin=dict(l=20, r=20, t=30, b=20),
                xaxis_title="Development Impact Score",
                plot_bgcolor='rgba(52, 168, 83, 0.05)',
                paper_bgcolor='rgba(0,0,0,0)'
            )
            
            st.plotly_chart(impact_fig, use_container_width=True)
        
        # Display insights in wellness-themed cards
        if insights.get("insights"):
            st.markdown("""
            <div style="
                background: linear-gradient(135deg, rgba(52, 168, 83, 0.1) 0%, rgba(52, 168, 83, 0.05) 100%);
                border-radius: 16px;
                padding: 20px;
                margin: 20px 0;
                border: 1px solid rgba(52, 168, 83, 0.2);
            ">
                <h4 style="margin: 0 0 15px 0; color: #34a853; font-weight: 600;">💡 Growth Insights</h4>
            """, unsafe_allow_html=True)
            
            for insight in insights["insights"]:
                # Reframe insights with growth language
                growth_insight = str(insight).replace("stress", "growth opportunity").replace("problem", "challenge").replace("issue", "development area")
                st.markdown(f"""
                <p style="color: #1a5928; margin: 8px 0; font-size: 14px; line-height: 1.5;">
                    🌱 {growth_insight}
                </p>
                """, unsafe_allow_html=True)
            
            st.markdown("</div>", unsafe_allow_html=True)
        
        # Display patterns in wellness format
        if insights.get("patterns"):
            st.markdown("""
            <div style="
                background: linear-gradient(135deg, rgba(52, 168, 83, 0.08) 0%, rgba(52, 168, 83, 0.03) 100%);
                border-radius: 16px;
                padding: 20px;
                margin: 20px 0;
                border: 1px solid rgba(52, 168, 83, 0.15);
            ">
                <h4 style="margin: 0 0 15px 0; color: #34a853; font-weight: 600;">🔍 Learning Patterns</h4>
            """, unsafe_allow_html=True)
            
            for pattern in insights["patterns"]:
                # Reframe patterns positively
                growth_pattern = str(pattern).replace("stress increases", "growth opportunities arise").replace("difficult", "challenging").replace("problems", "learning moments")
                st.markdown(f"""
                <p style="color: #1a5928; margin: 8px 0; font-size: 14px; line-height: 1.5;">
                    📊 {growth_pattern}
                </p>
                """, unsafe_allow_html=True)
            
            st.markdown("</div>", unsafe_allow_html=True)
        
        # Generate and display highest leverage coaching questions
        if not df_insights.empty:
            coaching_questions = generate_contextual_coaching_questions(df_insights, journal_entries or [])
            if coaching_questions:
                st.markdown("---")
                st.subheader("Reflective Questions")
                st.caption("*Based on your stress patterns - consider these questions for deeper insight*")
                
                # Show only the top 2 highest leverage questions directly
                for i, question in enumerate(coaching_questions[:2]):
                    st.write(f"**{question['question']}**")
                    if question.get('follow_up'):
                        st.write(f"*{question['follow_up']}*")
                    
                    # Add space for reflection
                    response_key = f"reflection_{hash(question['question'])}"
                    user_response = st.text_area(
                        "Your thoughts:", 
                        key=response_key, 
                        height=80,
                        placeholder="Take a moment to reflect...",
                        label_visibility="collapsed"
                    )
                    
                    if user_response and len(user_response.strip()) > 10:
                        st.success("Reflection noted.")
                    
                    if i < len(coaching_questions[:2]) - 1:  # Add space between questions
                        st.write("")
    else:
        st.info("No specific stressors identified in your journal entries yet. Continue journaling to build insights.")
    
    # Show efficiency information for smart analysis
    if insights.get("analysis_type") == "smart_cached" and insights.get("efficiency_note"):
        st.success(f"Smart Analysis: {insights['efficiency_note']}")

def display_personalized_recommendations(stress_level, journal_entries=None):
    """
    Display personalized recommendations with Elena Aguilar-inspired coaching
    
    Args:
        stress_level (float): Current stress level
        journal_entries (list, optional): List of journal entries
    """
    st.subheader("🎯 Personalized Coaching & Recommendations")
    
    # Determine user context for appropriate messaging
    manual_mode = st.session_state.get('manual_mode', False)
    has_wearable = st.session_state.get('oura_token') is not None
    
    # Context-aware messaging based on user setup
    if stress_level is None and not journal_entries:
        if manual_mode:
            st.info("Record your stress levels and create journal entries to receive personalized coaching insights.")
        else:
            st.info("Connect your wearable device or use manual entry to get personalized recommendations based on your stress patterns.")
        return
    elif stress_level is None and journal_entries:
        # Can still provide coaching based on journal entries alone
        st.info("Creating coaching insights based on your journal entries. Connect a wearable device for stress-level specific recommendations.")
    
    # Import coaching insights
    try:
        from coaching_insights import get_coaching_insights
        
        # Get stressor insights if available
        stressors = []
        if hasattr(st.session_state, 'stressor_insights') and st.session_state.stressor_insights:
            stressors = st.session_state.stressor_insights.get('stressors', [])
        
        # Generate coaching insights
        user_context = {
            "manual_mode": manual_mode,
            "has_wearable": has_wearable
        }
        
        coaching_insights = get_coaching_insights(
            journal_entries or [], 
            stressors, 
            stress_level, 
            user_context
        )
        
        # Display wearable reminder if appropriate
        if coaching_insights.get("wearable_reminder"):
            st.info(coaching_insights["wearable_reminder"])
        
        # Coaching questions are now integrated into the insights section above
        
        # Display specific strategies
        if coaching_insights.get("specific_strategies"):
            st.subheader("🎯 Targeted Strategies")
            
            for strategy in coaching_insights["specific_strategies"]:
                with st.expander(f"📋 {strategy['title']}"):
                    st.write(f"**Strategy:** {strategy['strategy']}")
                    st.write(f"**How to implement:** {strategy['implementation']}")
                    
                    if st.button(f"I'll try this approach", key=f"strategy_{hash(strategy['title'])}"):
                        st.success("Great choice! Small, consistent actions create lasting change.")
        
        # Show contextual wearable reminders based on usage patterns
        try:
            from coaching_insights import should_show_wearable_reminder, generate_wearable_reminder
            
            if should_show_wearable_reminder(user_has_wearable=has_wearable, manual_mode=manual_mode):
                reminder_msg = generate_wearable_reminder()
                st.info(f"💡 {reminder_msg}")
        except ImportError:
            # Only show sync reminder if user has wearable but data seems stale
            if has_wearable and not manual_mode:
                # Check if data is recent (within last 24 hours)
                if 'stress_history' in st.session_state and st.session_state.stress_history:
                    from datetime import datetime, timedelta
                    latest_entry = st.session_state.stress_history[-1]
                    if isinstance(latest_entry, dict) and 'timestamp' in latest_entry:
                        last_update = datetime.fromisoformat(latest_entry['timestamp'].replace('Z', '+00:00'))
                        if datetime.now() - last_update.replace(tzinfo=None) > timedelta(hours=24):
                            st.info("💡 Sync your wearable data for the most current stress insights.")
    
    except ImportError:
        # Fallback to basic recommendations
        display_basic_recommendations(stress_level, stressors)

def generate_contextual_coaching_questions(stressor_df, journal_entries):
    """
    Generate Elena Aguilar-inspired coaching questions based on identified stressors
    
    Args:
        stressor_df (DataFrame): DataFrame of identified stressors
        journal_entries (list): List of journal entries for context
        
    Returns:
        list: List of coaching questions with priority scoring
    """
    questions = []
    
    # Get top 3 stressors by impact
    top_stressors = stressor_df.nlargest(3, 'impact_score')
    
    for _, stressor in top_stressors.iterrows():
        stressor_name = stressor['name'].lower()
        category = stressor['category'].lower()
        frequency = stressor['frequency']
        impact_score = stressor['impact_score']
        
        # Student behavior stressors - using person-first language
        if 'student' in stressor_name or 'behavior' in stressor_name:
            questions.append({
                'priority': impact_score * 2,  # High leverage area
                'question': f"You've mentioned student interactions {frequency} times. What patterns do you notice in your most successful moments with students who may be struggling or acting out?",
                'follow_up': "How might you create more opportunities for those successful patterns to emerge?"
            })
            
            # Check for specific details in journal entries
            specific_details = extract_student_details(journal_entries)
            if specific_details['has_specific_students']:
                questions.append({
                    'priority': impact_score * 1.8,
                    'question': "When you think about the specific students you've written about, what would thriving relationships with each of them look like?",
                    'follow_up': "What's one small step you could take this week toward building that connection with one student?"
                })
        
        # Workload and time management
        elif 'workload' in stressor_name or 'time' in stressor_name or 'planning' in stressor_name:
            questions.append({
                'priority': impact_score * 1.7,
                'question': "Workload appears to be a recurring theme. What do you notice about the times when you feel most in control of your responsibilities?",
                'follow_up': "What conditions or practices from those successful times could you replicate more consistently?"
            })
        
        # Administrative or evaluation stress
        elif 'admin' in stressor_name or 'evaluation' in stressor_name or 'meeting' in stressor_name:
            questions.append({
                'priority': impact_score * 1.5,
                'question': "What support would help you feel more confident and empowered in your interactions with administration?",
                'follow_up': "How might you advocate for that support or create it for yourself?"
            })
        
        # Parent communication
        elif 'parent' in stressor_name or 'family' in stressor_name:
            questions.append({
                'priority': impact_score * 1.6,
                'question': "When you imagine your ideal partnership with families, what would that look like in practice?",
                'follow_up': "What's one thing you could do to move toward that ideal, even when families have concerns?"
            })
        
        # Teaching and curriculum stress
        elif 'lesson' in stressor_name or 'curriculum' in stressor_name or 'teaching' in stressor_name:
            questions.append({
                'priority': impact_score * 1.4,
                'question': "What aspects of your teaching bring you the most energy and satisfaction?",
                'follow_up': "How might you bring more of those energizing elements into the areas that feel most challenging?"
            })
    
    # Add high-leverage universal questions
    if len(top_stressors) > 1:
        questions.append({
            'priority': 8.0,  # Always high priority
            'question': "Looking at these patterns in your stress, what strengths and resources do you already possess that could help address them?",
            'follow_up': "How might you more intentionally draw on these strengths in your daily practice?"
        })
    
    # Sort by priority and return top 2
    questions.sort(key=lambda x: x['priority'], reverse=True)
    return questions[:2]  # Return only top 2 highest leverage questions

def extract_student_details(journal_entries):
    """Extract specific student-related details from journal entries"""
    details = {'has_specific_students': False, 'has_time_patterns': False}
    
    for entry in journal_entries:
        content = entry.get('content', '').lower()
        
        # Check for specific student mentions (names, pronouns)
        student_indicators = ['he ', 'she ', 'they ', 'this student', 'one student']
        if any(indicator in content for indicator in student_indicators):
            details['has_specific_students'] = True
        
        # Check for time-based patterns
        time_indicators = ['period', 'class', 'morning', 'afternoon', 'end of day']
        if any(indicator in content for indicator in time_indicators):
            details['has_time_patterns'] = True
    
    return details

def display_basic_recommendations(stress_level, stressors):
    """Fallback recommendations when coaching insights aren't available"""
    st.subheader("Basic Recommendations")
    
    if stress_level:
        if stress_level <= 3:
            st.write("- Continue your current stress management practices")
            st.write("- Consider preventive wellness activities")
        elif stress_level <= 6:
            st.write("- Practice deep breathing during stressful moments")
            st.write("- Take short breaks between classes")
            st.write("- Connect with supportive colleagues")
        else:
            st.write("- Use immediate stress relief techniques")
            st.write("- Focus on essential tasks only")
            st.write("- Consider talking to a counselor")
    
    if stressors:
        st.write("**Based on your identified stressors:**")
        for stressor in stressors[:3]:
            stressor_name = stressor.get('name', '') if isinstance(stressor, dict) else str(stressor)
            st.write(f"- Address {stressor_name} with targeted strategies")
    
    # Import AI analysis functions
    analysis_functions = import_ai_analysis()
    
    # Get personalized recommendations - safe call
    try:
        if analysis_functions and 'get_personalized_recommendations' in analysis_functions:
            recommendations = analysis_functions['get_personalized_recommendations'](stress_level, journal_entries)
        else:
            recommendations = {"error": True, "error_message": "Analysis functions not available"}
    except NameError:
        recommendations = {"error": True, "error_message": "Journal entries not available for analysis"}
    
    # Check for API errors
    if isinstance(recommendations, dict) and recommendations.get("error") == True:
        st.warning(recommendations.get("error_message", "Unable to generate recommendations. Please try again later."))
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
                    if st.button("I've tried this", key=f"applied_rec_{rec['id']}"):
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