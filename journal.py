import streamlit as st
import datetime
import os
import json
import pandas as pd
import time
import random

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
    
    tab1, tab2 = st.tabs(["New Entry", "View Past Entries"])
    
    with tab1:
        st.write("Use this space to reflect on your teaching experiences and stress levels.")
        
        # Date and time for entry
        entry_date = st.date_input("Date", value=datetime.date.today())
        entry_time = st.time_input("Time", value=datetime.datetime.now().time())
        
        # Journal prompts based on stress level
        if stress_level is not None:
            prompts = get_journal_prompts(stress_level)
            
            st.write("### Journal Prompts")
            st.write("Choose a prompt to reflect on or write freely in the text area below.")
            
            # Display prompts by category
            for category, category_prompts in prompts.items():
                with st.expander(f"{category} Prompts"):
                    for prompt in category_prompts:
                        st.write(f"• {prompt}")
        
        # Journal entry field
        st.write("### Your Reflection")
        journal_text = st.text_area("Write your reflection here:", height=300)
        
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
        
        # Submit button
        if st.button("Save Journal Entry"):
            if journal_text.strip():
                # Create entry dictionary
                entry = {
                    "timestamp": datetime.datetime.combine(entry_date, entry_time).isoformat(),
                    "stress_level": stress_level if stress_level is not None else 0,
                    "journal_text": journal_text,
                    "stressors": stressors,
                    "strategies_used": strategies_used,
                    "strategies_effectiveness": effectiveness
                }
                
                # Save entry
                save_journal_entry(entry)
                
                st.success("Journal entry saved successfully!")
                
                # Clear form
                st.experimental_rerun()
            else:
                st.error("Please write something in your journal entry before saving.")
    
    with tab2:
        # Load and display past entries
        entries = load_journal_entries()
        
        if entries:
            # Convert to pandas DataFrame for easier manipulation
            df_entries = pd.DataFrame(entries)
            
            # Convert timestamps to datetime
            df_entries['timestamp'] = pd.to_datetime(df_entries['timestamp'])
            
            # Sort by timestamp (newest first)
            df_entries = df_entries.sort_values('timestamp', ascending=False)
            
            # Display entries
            for i, entry in df_entries.iterrows():
                with st.expander(f"Entry: {entry['timestamp'].strftime('%Y-%m-%d %H:%M')}"):
                    st.write(f"**Stress Level:** {entry['stress_level']}/10")
                    st.write(f"**Journal Entry:**")
                    st.write(entry['journal_text'])
                    
                    if 'stressors' in entry and entry['stressors']:
                        st.write(f"**Stressors:** {entry['stressors']}")
                    
                    if 'strategies_used' in entry and entry['strategies_used']:
                        st.write(f"**Strategies Used:** {', '.join(entry['strategies_used'])}")
                    
                    if 'strategies_effectiveness' in entry:
                        st.write(f"**Effectiveness:** {entry['strategies_effectiveness']}/10")
        else:
            st.info("No journal entries yet. Create your first entry to see it here.")
