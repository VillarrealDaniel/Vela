import streamlit as st
import datetime
import os
import json
import pandas as pd
import time
import random
from timezone_utils import (
    get_current_time_user_tz, 
    parse_user_datetime_input, 
    format_datetime_us, 
    format_date_us,
    datetime_to_iso_string,
    iso_string_to_datetime
)

# Define the path for journal entries
JOURNAL_PATH = "journal_entries.json"

def load_journal_entries():
    """
    Load existing journal entries from the JSON file
    
    Returns:
        list: List of journal entries
    """
    if os.path.exists(JOURNAL_PATH):
        try:
            with open(JOURNAL_PATH, 'r') as f:
                return json.load(f)
        except:
            return []
    else:
        return []

def save_journal_entry(entry):
    """
    Save a new journal entry to the JSON file
    
    Args:
        entry (dict): Journal entry to save
    """
    # Load existing entries
    entries = load_journal_entries()
    
    # Add new entry
    entries.append(entry)
    
    # Save back to file
    with open(JOURNAL_PATH, 'w') as f:
        json.dump(entries, f, indent=4)
    
    # Log journal insights for analytics if we have them
    try:
        from analytics_manager import get_analytics_manager
        analytics = get_analytics_manager()
        if analytics and entry.get('stress_level'):
            # Extract basic insight data from the entry
            entry_date = datetime.datetime.fromisoformat(entry['timestamp']).date()
            stress_level = entry.get('stress_level', 5)
            
            # Simple keyword analysis for mood indicators and growth areas
            journal_text = entry.get('journal_text', '').lower()
            
            mood_indicators = []
            if any(word in journal_text for word in ['happy', 'good', 'positive', 'satisfied']):
                mood_indicators.append('positive')
            if any(word in journal_text for word in ['stressed', 'anxious', 'overwhelmed', 'tired']):
                mood_indicators.append('challenging')
            if any(word in journal_text for word in ['calm', 'peaceful', 'relaxed']):
                mood_indicators.append('calm')
                
            growth_areas = []
            if any(word in journal_text for word in ['learned', 'improved', 'better', 'progress']):
                growth_areas.append('learning')
            if any(word in journal_text for word in ['strategy', 'technique', 'approach']):
                growth_areas.append('strategies')
                
            # Simple stressor extraction
            stressors = []
            if 'workload' in journal_text or 'too much' in journal_text:
                stressors.append('Workload')
            if 'student' in journal_text and any(word in journal_text for word in ['behavior', 'difficult']):
                stressors.append('Student Behavior')
            if 'admin' in journal_text or 'principal' in journal_text:
                stressors.append('Administration')
                
            # Log the insights
            analytics.log_journal_insights(
                entry_date=entry_date,
                stress_level=stress_level,
                stressors=stressors,
                mood_indicators=mood_indicators,
                growth_areas=growth_areas
            )
    except Exception as e:
        # Silently continue if analytics fails
        pass

def get_weekly_reflection_prompts():
    """
    Get prompts specifically for weekly reflections
    
    Returns:
        dict: Dictionary of weekly reflection prompt categories
    """
    weekly_reflections = {
        "Teaching Assessment": [
            "What patterns did you notice in your stress levels this week?",
            "Which classes or activities consistently triggered higher stress?",
            "What was your biggest teaching victory this week?",
            "What would you consider your biggest teaching challenge this week?",
            "How did your stress management strategies work throughout the week?"
        ],
        "Work-Life Balance": [
            "How well did you maintain boundaries between work and personal life this week?",
            "What activities outside of teaching helped you recover from stress?",
            "How did your stress levels affect your home life or relationships?",
            "What could you delegate or eliminate to reduce stress next week?",
            "How might you better prepare for next week based on this week's experiences?"
        ],
        "Colleague Relations": [
            "How did interactions with colleagues affect your stress levels this week?",
            "What support from coworkers was most helpful?",
            "Were there any difficult workplace interactions that increased your stress?",
            "How might you improve communication with colleagues next week?",
            "What professional boundaries could help you manage workplace stress better?"
        ]
    }
    
    return weekly_reflections

def get_journal_prompts(stress_level):
    """
    Get journal prompts based on stress level
    
    Args:
        stress_level (int): Current stress level (1-10)
        
    Returns:
        dict: Dictionary of prompt categories and specific prompts
    """
    # Define prompt categories
    reflection_prompts = [
        "What physical sensations are you noticing in your body right now?",
        "What thoughts have been running through your mind today?",
        "How did your emotions affect your teaching today?",
        "Describe a moment today when you felt most present and engaged.",
        "What helped you get through difficult moments today?"
    ]
    
    teaching_specific_prompts = [
        "What aspect of teaching felt most challenging today?",
        "Describe an interaction with a student that was meaningful.",
        "What teaching strategy worked well today? Why do you think it was effective?",
        "How did your lesson planning align with what actually happened in class?",
        "What would you do differently if you could teach today over again?"
    ]
    
    self_efficacy_prompts = [
        "Describe a moment today when you felt competent and capable as a teacher.",
        "What teaching skills have you improved recently?",
        "What is one way you positively influenced a student today?",
        "How did you handle a challenge effectively today?",
        "What teaching accomplishment are you proud of this week?"
    ]
    
    values_affirmation_prompts = [
        "What core values did your teaching reflect today?",
        "How did you demonstrate what matters to you as an educator?",
        "What aspects of your teaching aligned with your personal mission?",
        "How did you make a difference in your classroom today?",
        "What part of your identity as a teacher brought you joy today?"
    ]
    
    growth_mindset_prompts = [
        "What did you learn from a challenging teaching moment today?",
        "How has your teaching evolved in the past month?",
        "What new teaching strategy would you like to try soon?",
        "What feedback did you receive that could help you grow?",
        "How did you model a growth mindset for your students today?"
    ]
    
    stress_management_prompts = [
        "What triggered stress for you today?",
        "What coping strategies did you use when feeling stressed?",
        "How did stress impact your teaching performance today?",
        "What boundary could you set to reduce your stress levels?",
        "What self-care activity would most help you right now?"
    ]
    
    # Select prompts based on stress level
    prompts = {}
    
    if stress_level <= 3:
        # Low stress - focus on reflection and growth
        prompts["Reflection"] = random.sample(reflection_prompts, 3)
        prompts["Teaching Insights"] = random.sample(teaching_specific_prompts, 2)
        prompts["Self-Efficacy"] = random.sample(self_efficacy_prompts, 2)
        prompts["Growth Mindset"] = random.sample(growth_mindset_prompts, 2)
        
    elif stress_level <= 6:
        # Moderate stress - mix of reflection and stress management
        prompts["Reflection"] = random.sample(reflection_prompts, 2)
        prompts["Teaching Insights"] = random.sample(teaching_specific_prompts, 2)
        prompts["Values Affirmation"] = random.sample(values_affirmation_prompts, 2)
        prompts["Stress Management"] = random.sample(stress_management_prompts, 3)
        
    else:
        # High stress - focus on stress management and coping
        prompts["Reflection"] = random.sample(reflection_prompts, 1)
        prompts["Stress Management"] = random.sample(stress_management_prompts, 4)
        prompts["Values Affirmation"] = random.sample(values_affirmation_prompts, 2)
        prompts["Self-Efficacy"] = random.sample(self_efficacy_prompts, 2)
    
    return prompts

def display_journal(stress_level):
    """
    Display the journaling interface
    
    Args:
        stress_level (int): Current stress level (1-10)
    """
    # Title is now handled in the main app
    
    tab1, tab2, tab3 = st.tabs(["Daily Entry", "Weekly Reflection", "View Past Entries"])
    
    with tab1:
        st.write("Use this space to reflect on your teaching experiences and stress levels.")
        
        # Journal prompts based on stress level
        prompts = get_journal_prompts(stress_level if stress_level is not None else 5)
        
        st.subheader("📝 Journal Prompts")
        
        # Date and time for entry (moved below header)
        col1, col2 = st.columns(2)
        with col1:
            # Use current date in user's timezone
            current_user_time = get_current_time_user_tz()
            entry_date = st.date_input("Date", value=current_user_time.date(), key="journal_entry_date", format="MM/DD/YYYY")
        with col2:
            entry_time = st.time_input("Time", value=current_user_time.time(), key="journal_entry_time", step=60)
            # Show the time in 12-hour format for clarity
            from timezone_utils import format_time_us
            st.caption(f"📅 Selected: {format_time_us(entry_time)}")
        st.write("Choose a prompt to reflect on or write freely in the text area below.")
        
        # Initialize session state variables
        if 'selected_prompts' not in st.session_state:
            st.session_state.selected_prompts = []
        if 'journal_text' not in st.session_state:
            st.session_state.journal_text = ""
            
        # Function to update journal text with selected prompt
        def add_prompt_to_journal(prompt):
            if st.session_state.journal_text:
                # If there's already text, add a new line
                st.session_state.journal_text += f"\n\n{prompt}\n"
            else:
                # If it's empty, just add the prompt
                st.session_state.journal_text = f"{prompt}\n"

        # Dictionary to hold all prompts for selection
        all_prompts_dict = {}
            
        # Display prompts by category with checkboxes for selection
        for category, category_prompts in prompts.items():
            with st.expander(f"{category} Prompts"):
                for prompt in category_prompts:
                    prompt_key = f"{category}_{prompt[:20]}".replace(" ", "_")
                    all_prompts_dict[prompt_key] = prompt
                    checkbox = st.checkbox(prompt, key=prompt_key)
                    
                    # Handle checkbox state changes
                    if checkbox and prompt not in st.session_state.selected_prompts:
                        st.session_state.selected_prompts.append(prompt)
                        add_prompt_to_journal(prompt)
                    elif not checkbox and prompt in st.session_state.selected_prompts:
                        st.session_state.selected_prompts.remove(prompt)
                        
        # Add some weekly prompts as options for daily entries
        weekly_prompts = get_weekly_reflection_prompts()
        with st.expander("Weekly Reflection Prompts (for daily use)"):
            for category, category_prompts in weekly_prompts.items():
                st.write(f"**{category}**")
                for prompt in category_prompts[:2]:  # Take just 2 prompts from each weekly category
                    prompt_key = f"weekly_{category}_{prompt[:20]}".replace(" ", "_")
                    all_prompts_dict[prompt_key] = prompt
                    checkbox = st.checkbox(prompt, key=prompt_key)
                    
                    # Handle checkbox state changes
                    if checkbox and prompt not in st.session_state.selected_prompts:
                        st.session_state.selected_prompts.append(prompt)
                        add_prompt_to_journal(prompt)
                    elif not checkbox and prompt in st.session_state.selected_prompts:
                        st.session_state.selected_prompts.remove(prompt)
        
        # Display selected prompts above the text area
        st.write("### Selected Prompts")
        if st.session_state.selected_prompts:
            for prompt in st.session_state.selected_prompts:
                st.info(prompt)
        else:
            st.write("No prompts selected. Choose from the categories above or write freely.")
            
        # Journal entry field
        st.write("### Your Reflection")
        journal_text = st.text_area("Write your reflection here:", 
                                   value=st.session_state.journal_text, 
                                   height=300, 
                                   key="journal_text_area")
        
        # Update session state journal text when text area changes
        if journal_text != st.session_state.journal_text:
            st.session_state.journal_text = journal_text
        
        # Stressors identification
        st.write("### Stressors")
        stressors = st.text_input("What factors caused stress today? (separate with commas)", 
                                  help="E.g., difficult student behavior, parent conference, administrative tasks")
        
        # Self-regulation strategies used
        st.write("### Self-Regulation")
        strategies_used = st.multiselect(
            "What self-regulation strategies did you use today?",
            options=[
                "Breathing exercises", 
                "Mindfulness practice", 
                "Physical activity", 
                "Talking with colleague",
                "Setting boundaries", 
                "Cognitive reframing", 
                "Taking a break",
                "Progressive muscle relaxation",
                "Sensory grounding",
                "None"
            ]
        )
        
        # Effectiveness rating
        effectiveness = st.slider(
            "How effective were your coping strategies? (1 = not effective, 10 = very effective)",
            min_value=1,
            max_value=10,
            value=5
        )
        
        # Initialize save status in session state if not exists
        if 'journal_saved' not in st.session_state:
            st.session_state.journal_saved = False
            
        if 'journal_entries_count' not in st.session_state:
            st.session_state.journal_entries_count = len(load_journal_entries())
            
        # Display persistent success message if entry was just saved
        if st.session_state.journal_saved:
            st.success("✅ Journal entry saved successfully! It will be automatically analyzed at midnight.")
            st.info("You can view your saved entries in the 'View Past Entries' tab.")
            
            # Add a "New Entry" button to clear the form completely
            if st.button("Create New Entry"):
                st.session_state.journal_saved = False
                st.session_state.selected_prompts = []
                st.rerun()
                
        # Submit button - only show if not in saved state
        elif st.button("Save Journal Entry"):
            if journal_text.strip():
                # Create entry dictionary with proper timezone handling
                entry_datetime = parse_user_datetime_input(entry_date, entry_time)
                entry = {
                    "timestamp": datetime_to_iso_string(entry_datetime),
                    "stress_level": stress_level if stress_level is not None else 0,
                    "journal_text": journal_text,
                    "stressors": stressors,
                    "strategies_used": strategies_used,
                    "strategies_effectiveness": effectiveness,
                    "selected_prompts": st.session_state.selected_prompts if hasattr(st.session_state, 'selected_prompts') else []
                }
                
                # Save entry
                save_journal_entry(entry)
                
                # Update session state to show saved
                st.session_state.journal_saved = True
                st.session_state.journal_entries_count = len(load_journal_entries())
                
                # Rerun to show success message and hide form
                st.rerun()
            else:
                st.error("Please write something in your journal entry before saving.")
    
    with tab2:
        st.write("## Weekly Teaching Reflection")
        st.write("Use this space to reflect on patterns across your teaching week, including stress triggers and effective coping strategies.")
        
        # Date range for the weekly reflection
        current_date = datetime.date.today()
        start_of_week = current_date - datetime.timedelta(days=current_date.weekday())
        end_of_week = start_of_week + datetime.timedelta(days=6)
        
        st.write(f"**Week of {start_of_week.strftime('%B %d')} - {end_of_week.strftime('%B %d, %Y')}**")
        
        # Weekly reflection prompts
        weekly_prompts = get_weekly_reflection_prompts()
        
        st.write("### Reflection Prompts")
        st.write("Choose prompts to guide your weekly reflection or write freely below.")
        
        # Display weekly prompts by category
        for category, prompts in weekly_prompts.items():
            with st.expander(f"{category} Prompts"):
                for prompt in prompts:
                    st.write(f"• {prompt}")
        
        # Journal entry field - larger for weekly reflection
        st.write("### Your Weekly Reflection")
        weekly_reflection_text = st.text_area("Review your teaching week:", height=400, key="weekly_reflection")
        
        # Weekly stressors with more comprehensive options
        st.write("### Weekly Stressors")
        st.write("What were your primary sources of stress this week? (select all that apply)")
        
        # Column layout for better organization of many options
        col1, col2 = st.columns(2)
        
        with col1:
            student_stressors = st.multiselect(
                "Student-related:",
                options=[
                    "Difficult student behaviors",
                    "Academic challenges",
                    "Special education needs",
                    "Student conflicts",
                    "Lack of student engagement",
                    "Student attendance issues"
                ],
                key="student_stressors"
            )
            
            colleague_stressors = st.multiselect(
                "Colleague-related:",
                options=[
                    "Disagreements with colleagues",
                    "Lack of support from staff",
                    "Department/team dynamics",
                    "Communication issues",
                    "Shared space conflicts",
                    "Collaboration challenges"
                ],
                key="colleague_stressors"
            )
        
        with col2:
            admin_stressors = st.multiselect(
                "Administration-related:",
                options=[
                    "Administrative deadlines",
                    "Evaluation anxiety",
                    "Policy changes",
                    "Paperwork/documentation",
                    "Meeting requirements",
                    "Lack of administrative support"
                ],
                key="admin_stressors"
            )
            
            personal_stressors = st.multiselect(
                "Personal/Other:",
                options=[
                    "Work-life balance",
                    "Health concerns",
                    "Financial stress",
                    "Time management",
                    "Technical difficulties",
                    "Resource limitations",
                    "Parent interactions"
                ],
                key="personal_stressors"
            )
        
        # Combine all stressors for storage
        all_weekly_stressors = student_stressors + colleague_stressors + admin_stressors + personal_stressors
        
        # Weekly coping strategies assessment
        st.write("### Weekly Coping Strategies")
        st.write("Rate the effectiveness of strategies you used this week:")
        
        strategy_ratings = {}
        strategies = [
            "Breathing exercises/meditation", 
            "Physical activity/exercise",
            "Time boundaries/saying no",
            "Colleague support/conversations",
            "Organization/planning techniques",
            "Professional development",
            "Personal hobbies/interests",
            "Sleep/rest prioritization"
        ]
        
        for strategy in strategies:
            if st.checkbox(f"I used {strategy} this week", key=f"used_{strategy}"):
                strategy_ratings[strategy] = st.slider(
                    f"How effective was {strategy}?",
                    1, 10, 5, key=f"rating_{strategy}"
                )
        
        # Overall weekly stress assessment
        st.write("### Overall Weekly Assessment")
        weekly_high_stress = st.slider(
            "What was your highest stress level this week? (1-10)",
            1, 10, 7, key="weekly_high"
        )
        
        weekly_avg_stress = st.slider(
            "What was your average stress level this week? (1-10)",
            1, 10, 5, key="weekly_avg"
        )
        
        weekly_stress_variation = st.slider(
            "How much did your stress vary day to day? (1=very stable, 10=extreme variation)",
            1, 10, 5, key="weekly_variation"
        )
        
        # Initialize weekly save status in session state if not exists
        if 'weekly_saved' not in st.session_state:
            st.session_state.weekly_saved = False
            
        # Display persistent success message if entry was just saved
        if st.session_state.weekly_saved:
            st.success("✅ Weekly reflection saved successfully! It will be automatically analyzed at midnight.")
            st.info("You can view your saved weekly reflections in the 'View Past Entries' tab.")
            
            # Add a "New Reflection" button to clear the form completely
            if st.button("Create New Weekly Reflection"):
                st.session_state.weekly_saved = False
                st.rerun()
                
        # Submit button - only show if not in saved state
        elif st.button("Save Weekly Reflection", key="save_weekly"):
            if weekly_reflection_text.strip():
                # Create entry dictionary with special flag for weekly reflection
                current_time = get_current_time_user_tz()
                entry = {
                    "timestamp": datetime_to_iso_string(current_time),
                    "stress_level": weekly_avg_stress,
                    "peak_stress": weekly_high_stress,
                    "stress_variation": weekly_stress_variation,
                    "journal_text": weekly_reflection_text,
                    "stressors": ", ".join(all_weekly_stressors),
                    "strategy_ratings": strategy_ratings,
                    "entry_type": "weekly_reflection",
                    "week_start": datetime_to_iso_string(localize_naive_datetime(start_of_week)),
                    "week_end": datetime_to_iso_string(localize_naive_datetime(end_of_week))
                }
                
                # Save entry
                save_journal_entry(entry)
                
                # Update session state to show saved
                st.session_state.weekly_saved = True
                
                # Rerun to show success message and hide form
                st.rerun()
            else:
                st.error("Please write something in your reflection before saving.")
    
    with tab3:
        # Load and display past entries
        entries = load_journal_entries()
        
        if entries:
            # Convert to pandas DataFrame for easier manipulation
            df_entries = pd.DataFrame(entries)
            
            # Convert timestamps to datetime and format in US style
            df_entries['timestamp'] = pd.to_datetime(df_entries['timestamp'])
            
            # Sort by timestamp (newest first)
            df_entries = df_entries.sort_values('timestamp', ascending=False)
            
            # Display entries
            for i, entry in df_entries.iterrows():
                # Format timestamp in US format using our utility function
                timestamp_dt = iso_string_to_datetime(entry['timestamp'])
                timestamp_str = format_datetime_us(timestamp_dt)
                    
                with st.expander(f"Entry: {timestamp_str}"):
                    st.write(f"**Stress Level:** {entry['stress_level']}/10")
                    
                    # Display selected prompts if available - safe check
                    prompts = entry.get('selected_prompts', [])
                    if prompts and isinstance(prompts, list) and len(prompts) > 0:
                        st.write("**Selected Prompts:**")
                        for prompt in prompts:
                            st.markdown(f"<div style='background-color:#f0f2f6;padding:8px;border-radius:5px;margin-bottom:5px'>• {prompt}</div>", unsafe_allow_html=True)
                    
                    st.write(f"**Journal Entry:**")
                    st.write(entry['journal_text'])
                    
                    # Safe stressor check
                    stressors = str(entry.get('stressors', '')).strip()
                    if stressors:
                        st.write(f"**Stressors:** {stressors}")
                    
                    # Safe strategies check
                    strategies = entry.get('strategies_used', [])
                    if strategies and isinstance(strategies, list) and len(strategies) > 0:
                        st.write(f"**Strategies Used:** {', '.join(strategies)}")
                    
                    if 'strategies_effectiveness' in entry:
                        st.write(f"**Effectiveness:** {entry['strategies_effectiveness']}/10")
        else:
            st.info("No journal entries yet. Create your first entry to see it here.")
