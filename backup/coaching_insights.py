"""
Elena Aguilar-inspired coaching insights for teacher stress management.
This module provides thoughtful coaching questions and strategies based on
reflective coaching principles and specific journal analysis.
"""

import re
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import random

def load_coaching_state():
    """Load coaching state including reminder schedules"""
    try:
        with open('coaching_state.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            "last_wearable_reminder": None,
            "reminder_count": 0,
            "coaching_sessions": [],
            "user_responses": {}
        }

def save_coaching_state(state):
    """Save coaching state"""
    with open('coaching_state.json', 'w') as f:
        json.dump(state, f, indent=2)

def should_show_wearable_reminder(user_has_wearable=False, manual_mode=False):
    """
    Determine if we should show a wearable reminder based on timing and context
    
    Args:
        user_has_wearable (bool): Whether user has connected wearable
        manual_mode (bool): Whether user is in manual entry mode
        
    Returns:
        bool: True if reminder should be shown
    """
    if user_has_wearable or not manual_mode:
        return False
        
    state = load_coaching_state()
    last_reminder = state.get("last_wearable_reminder")
    
    if not last_reminder:
        # First time - show after 1 week of usage
        return state.get("reminder_count", 0) == 0
    
    last_date = datetime.fromisoformat(last_reminder)
    weeks_since = (datetime.now() - last_date).days / 7
    
    # Random reminder between 2-5 weeks, weighted toward 3-4 weeks
    reminder_weeks = random.choices([2, 3, 4, 5], weights=[10, 30, 40, 20])[0]
    
    return weeks_since >= reminder_weeks

def generate_wearable_reminder():
    """Generate a contextual wearable reminder message"""
    reminders = [
        "A wearable device could help detect stress patterns before they become overwhelming. Consider an OURA Ring, Apple Watch, or Fitbit for deeper insights.",
        "Your stress patterns show interesting trends. Real-time biometric data could help you catch stress earlier and respond more effectively.",
        "Many teachers find that wearable devices help them recognize stress signals they might otherwise miss during busy school days.",
        "Biometric tracking can reveal how your body responds to different teaching situations, helping you build more effective coping strategies."
    ]
    
    state = load_coaching_state()
    state["last_wearable_reminder"] = datetime.now().isoformat()
    state["reminder_count"] = state.get("reminder_count", 0) + 1
    save_coaching_state(state)
    
    return random.choice(reminders)

def extract_specific_details(journal_entries):
    """
    Extract specific details from journal entries for targeted coaching
    
    Args:
        journal_entries (list): List of journal entries
        
    Returns:
        dict: Extracted details including names, times, classes, etc.
    """
    details = {
        "student_names": set(),
        "class_periods": set(),
        "time_patterns": {},
        "recurring_issues": {},
        "specific_locations": set(),
        "parent_mentions": set(),
        "admin_mentions": set()
    }
    
    for entry in journal_entries:
        text = entry.get("content", "").lower()
        
        # Extract potential student names (capitalized words that aren't common words)
        common_words = {"the", "and", "but", "for", "with", "from", "they", "this", "that", "have", "been", "were", "said", "what", "when", "where", "how", "why"}
        words = re.findall(r'\b[A-Z][a-z]+\b', entry.get("content", ""))
        for word in words:
            if word.lower() not in common_words and len(word) > 2:
                details["student_names"].add(word)
        
        # Extract class periods
        periods = re.findall(r'(\d+(?:st|nd|rd|th)?\s*period)', text)
        details["class_periods"].update(periods)
        
        # Extract time mentions
        times = re.findall(r'(\d{1,2}:\d{2}|\d{1,2}\s*(?:am|pm))', text)
        for time in times:
            hour = int(re.findall(r'\d+', time)[0])
            if hour in details["time_patterns"]:
                details["time_patterns"][hour] += 1
            else:
                details["time_patterns"][hour] = 1
        
        # Extract recurring themes
        themes = ["homework", "behavior", "parent", "meeting", "lesson", "grading", "planning"]
        for theme in themes:
            if theme in text:
                if theme in details["recurring_issues"]:
                    details["recurring_issues"][theme] += 1
                else:
                    details["recurring_issues"][theme] = 1
        
        # Extract parent mentions
        parent_patterns = ["parent", "mom", "dad", "guardian", "family"]
        for pattern in parent_patterns:
            if pattern in text:
                details["parent_mentions"].add(pattern)
        
        # Extract admin mentions
        admin_patterns = ["principal", "administrator", "supervisor", "meeting", "evaluation"]
        for pattern in admin_patterns:
            if pattern in text:
                details["admin_mentions"].add(pattern)
    
    return details

def generate_elena_aguilar_questions(stressors, journal_details):
    """
    Generate coaching questions based on Elena Aguilar's reflective coaching model
    
    Args:
        stressors (list): List of identified stressors
        journal_details (dict): Extracted specific details from journals
        
    Returns:
        list: List of coaching questions and strategies
    """
    questions = []
    
    # Core Elena Aguilar question stems
    reflection_stems = [
        "What do you notice about",
        "What would it look like if",
        "What's one small step you could take toward",
        "What support would help you with",
        "What's working well when you handle",
        "What would you tell a colleague facing"
    ]
    
    # Address specific stressors with targeted questions
    for stressor in stressors[:3]:  # Top 3 stressors
        stressor_name = stressor.get('name', '') if isinstance(stressor, dict) else str(stressor)
        
        if "student" in stressor_name.lower() or "behavior" in stressor_name.lower():
            if journal_details.get("student_names"):
                names = list(journal_details["student_names"])[:2]  # Don't overwhelm
                questions.append({
                    "category": "Student Relationships",
                    "question": f"You've mentioned challenges with specific students. What patterns do you notice in your most successful interactions with students who may be struggling or acting out?",
                    "follow_up": "What would it look like to apply those successful strategies more consistently?"
                })
            
            questions.append({
                "category": "Classroom Management",
                "question": "What would it look like if you felt completely confident supporting students through difficult moments?",
                "follow_up": "What's one small step you could take this week toward that vision?"
            })
        
        elif "workload" in stressor_name.lower() or "time" in stressor_name.lower():
            questions.append({
                "category": "Time Management",
                "question": "What do you notice about the times when you feel most in control of your workload?",
                "follow_up": "How might you create more of those conditions?"
            })
        
        elif "parent" in stressor_name.lower():
            questions.append({
                "category": "Parent Communication",
                "question": "What would you tell a new teacher about building positive relationships with challenging parents?",
                "follow_up": "How might you apply that wisdom to your current situation?"
            })
        
        elif "admin" in stressor_name.lower():
            questions.append({
                "category": "Administrative Relations",
                "question": "What support would help you feel more confident in interactions with administration?",
                "follow_up": "What's one way you could advocate for that support?"
            })
    
    # Add time-based insights if available
    if journal_details.get("time_patterns"):
        peak_times = sorted(journal_details["time_patterns"].items(), key=lambda x: x[1], reverse=True)
        if peak_times:
            peak_hour = peak_times[0][0]
            questions.append({
                "category": "Daily Rhythms",
                "question": f"You've mentioned stress around {peak_hour}:00. What do you notice about your energy and mindset at that time?",
                "follow_up": "What would it look like to prepare differently for that part of your day?"
            })
    
    # Add strengths-based questions
    questions.append({
        "category": "Strengths Recognition",
        "question": "What's working well in your teaching right now that you might not be giving yourself credit for?",
        "follow_up": "How might you build on those strengths to address your current challenges?"
    })
    
    return questions[:5]  # Return top 5 most relevant questions

def generate_contextual_strategies(stressors, stress_level, journal_details):
    """
    Generate specific strategies based on identified patterns and details
    
    Args:
        stressors (list): List of identified stressors
        stress_level (float): Current stress level
        journal_details (dict): Extracted journal details
        
    Returns:
        list: List of specific, actionable strategies
    """
    strategies = []
    
    for stressor in stressors[:3]:
        stressor_name = stressor.get('name', '') if isinstance(stressor, dict) else str(stressor)
        
        if "student" in stressor_name.lower():
            if journal_details.get("class_periods"):
                periods = list(journal_details["class_periods"])
                strategies.append({
                    "title": "Period-Specific Preparation",
                    "strategy": f"Before your challenging periods ({', '.join(periods[:2])}), take 2 minutes for intentional breathing and set a positive intention.",
                    "implementation": "Write your intention on a sticky note and place it where you'll see it during class."
                })
            
            strategies.append({
                "title": "Relationship Building Micro-Moments",
                "strategy": "Identify one student who may be struggling each day for a 30-second positive interaction unrelated to academics or behavior.",
                "implementation": "Greet them by name, ask about their interests, or acknowledge something they did well."
            })
        
        elif "workload" in stressor_name.lower():
            strategies.append({
                "title": "The Good Enough Rule",
                "strategy": "Identify 3 tasks that you typically perfect but could be 'good enough' to free up 15 minutes daily.",
                "implementation": "List these tasks and set a timer for your 'good enough' limit."
            })
        
        elif "parent" in stressor_name.lower():
            strategies.append({
                "title": "Proactive Parent Communication",
                "strategy": "Send one positive message home each week before problems arise.",
                "implementation": "Friday afternoon: pick one student and send a 2-sentence positive note to parents."
            })
    
    # Add stress-level specific strategies
    if stress_level and stress_level > 7:
        strategies.append({
            "title": "Emergency Stress Reset",
            "strategy": "When stress hits 8+, use the 5-4-3-2-1 grounding technique immediately.",
            "implementation": "Name 5 things you see, 4 you hear, 3 you touch, 2 you smell, 1 you taste."
        })
    
    return strategies

def get_coaching_insights(journal_entries, stressors, stress_level, user_context):
    """
    Generate comprehensive coaching insights combining Elena Aguilar principles with specific analysis
    
    Args:
        journal_entries (list): List of journal entries
        stressors (list): Identified stressors
        stress_level (float): Current stress level
        user_context (dict): User context including device status
        
    Returns:
        dict: Comprehensive coaching insights
    """
    journal_details = extract_specific_details(journal_entries)
    coaching_questions = generate_elena_aguilar_questions(stressors, journal_details)
    strategies = generate_contextual_strategies(stressors, stress_level, journal_details)
    
    insights = {
        "coaching_questions": coaching_questions,
        "specific_strategies": strategies,
        "journal_patterns": journal_details,
        "wearable_reminder": None
    }
    
    # Add wearable reminder if appropriate
    manual_mode = user_context.get("manual_mode", False)
    has_wearable = user_context.get("has_wearable", False)
    
    if should_show_wearable_reminder(has_wearable, manual_mode):
        insights["wearable_reminder"] = generate_wearable_reminder()
    
    return insights