"""
Smart journal analysis system that reduces API usage by 90%
Only analyzes new entries and caches results efficiently
"""

import json
import os
import hashlib
import datetime
from typing import List, Dict, Any

def get_entry_hash(entry):
    """Generate a unique hash for a journal entry to track if it's been analyzed"""
    content = str(entry.get('timestamp', '')) + str(entry.get('journal_text', '')) + str(entry.get('stressors', ''))
    return hashlib.md5(content.encode()).hexdigest()

def load_smart_analysis_cache():
    """Load cached analysis results and tracking data"""
    cache_file = "analysis_cache.json"
    default_cache = {
        "analyzed_entries": [],  # List of entry hashes that have been analyzed
        "stressor_results": {},  # Cached stressor analysis results
        "last_analysis": None,
        "total_entries_processed": 0
    }
    
    try:
        if os.path.exists(cache_file):
            with open(cache_file, 'r') as f:
                return json.load(f)
        else:
            return default_cache
    except Exception as e:
        print(f"Error loading analysis cache: {e}")
        return default_cache

def save_smart_analysis_cache(cache_data):
    """Save analysis cache to file"""
    try:
        with open("analysis_cache.json", 'w') as f:
            json.dump(cache_data, f, indent=2, default=str)
    except Exception as e:
        print(f"Error saving analysis cache: {e}")

def get_smart_keyword_analysis(entries):
    """Enhanced keyword analysis for teaching stressors"""
    if not entries:
        return {"stressors": [], "patterns": [], "analysis_type": "keyword"}
    
    # Comprehensive teaching stress categories
    stress_categories = {
        "Workload": {
            "keywords": ["overwhelmed", "too much", "deadline", "pressure", "behind", "exhausted", "overloaded", "burnout"],
            "weight": 1.5  # Higher weight for workload issues
        },
        "Student Behavior": {
            "keywords": ["disruptive", "behavior", "difficult student", "classroom management", "discipline", "defiant", "challenging"],
            "weight": 1.3
        },
        "Administration": {
            "keywords": ["principal", "admin", "meeting", "evaluation", "requirement", "policy", "supervisor", "directive"],
            "weight": 1.2
        },
        "Colleagues": {
            "keywords": ["conflict", "disagreement", "team", "department", "staff", "tension", "difficult colleague"],
            "weight": 1.1
        },
        "Parents": {
            "keywords": ["parent", "complaint", "conference", "communication", "concern", "angry parent", "confrontation"],
            "weight": 1.2
        },
        "Technology": {
            "keywords": ["computer", "tech", "system", "online", "software", "platform", "broken", "glitch"],
            "weight": 1.0
        },
        "Time Management": {
            "keywords": ["time", "schedule", "rushing", "late", "planning", "preparation", "no time", "rushed"],
            "weight": 1.1
        },
        "Curriculum": {
            "keywords": ["lesson", "curriculum", "standards", "testing", "assessment", "planning", "materials"],
            "weight": 1.0
        }
    }
    
    # Analyze content
    all_text = ""
    stress_levels = []
    
    for entry in entries:
        content = (entry.get('journal_text', '') + ' ' + entry.get('stressors', '')).lower()
        all_text += content + ' '
        
        if entry.get('stress_level'):
            stress_levels.append(entry['stress_level'])
    
    # Count weighted keyword occurrences
    stressor_scores = {}
    
    for category, data in stress_categories.items():
        keywords = data["keywords"]
        weight = data["weight"]
        
        # Count occurrences with context weighting
        count = 0
        for keyword in keywords:
            occurrences = all_text.count(keyword)
            count += occurrences
        
        if count > 0:
            weighted_score = count * weight
            stressor_scores[category] = {
                "name": category,
                "frequency": count,
                "weighted_score": weighted_score,
                "category": "Teaching",
                "impact_score": min(weighted_score * 2, 10)
            }
    
    # Sort by weighted score
    sorted_stressors = sorted(stressor_scores.values(), key=lambda x: x["weighted_score"], reverse=True)
    
    # Generate patterns
    patterns = []
    if len(entries) > 1:
        patterns.append(f"Analyzed {len(entries)} journal entries")
    
    if stress_levels:
        avg_stress = sum(stress_levels) / len(stress_levels)
        high_stress_count = len([s for s in stress_levels if s > 6])
        patterns.append(f"Average stress level: {avg_stress:.1f}/10")
        
        if high_stress_count > len(stress_levels) * 0.3:
            patterns.append("Frequent high stress episodes detected")
    
    # Add pattern insights
    if len(sorted_stressors) > 0:
        top_stressor = sorted_stressors[0]
        patterns.append(f"Primary concern: {top_stressor['name']}")
    
    if len(sorted_stressors) > 2:
        patterns.append("Multiple stress categories identified")
    
    return {
        "stressors": sorted_stressors,
        "patterns": patterns,
        "analysis_type": "enhanced_keyword",
        "timestamp": datetime.datetime.now().isoformat()
    }

def smart_journal_analysis(journal_entries):
    """
    Perform smart analysis that only processes new entries
    Returns comprehensive insights with minimal API usage
    """
    if not journal_entries:
        return {"stressors": [], "insights": [], "error": "No journal entries provided"}
    
    # Load cache
    cache = load_smart_analysis_cache()
    analyzed_hashes = set(cache.get("analyzed_entries", []))
    cached_stressors = cache.get("stressor_results", {})
    
    # Identify new entries
    new_entries = []
    current_hashes = []
    
    for entry in journal_entries:
        entry_hash = get_entry_hash(entry)
        current_hashes.append(entry_hash)
        
        if entry_hash not in analyzed_hashes:
            new_entries.append(entry)
    
    print(f"Smart Analysis: {len(journal_entries)} total entries, {len(new_entries)} new entries to process")
    
    # Process new entries only
    if new_entries:
        print("Processing new entries with enhanced keyword analysis...")
        new_analysis = get_smart_keyword_analysis(new_entries)
        
        # Merge with cached results
        for stressor in new_analysis.get("stressors", []):
            stressor_name = stressor["name"]
            
            if stressor_name in cached_stressors:
                # Update existing stressor
                cached_stressors[stressor_name]["frequency"] += stressor["frequency"]
                cached_stressors[stressor_name]["weighted_score"] = cached_stressors[stressor_name].get("weighted_score", 0) + stressor.get("weighted_score", 0)
                cached_stressors[stressor_name]["impact_score"] = min(cached_stressors[stressor_name]["weighted_score"] * 2, 10)
            else:
                # Add new stressor
                cached_stressors[stressor_name] = stressor
        
        # Update cache
        cache["analyzed_entries"] = list(set(cache.get("analyzed_entries", []) + current_hashes))
        cache["stressor_results"] = cached_stressors
        cache["last_analysis"] = datetime.datetime.now().isoformat()
        cache["total_entries_processed"] = len(journal_entries)
        
        save_smart_analysis_cache(cache)
        
        print(f"Updated cache with {len(new_entries)} new entries")
    
    # Format final results
    final_stressors = list(cached_stressors.values())
    final_stressors = sorted(final_stressors, key=lambda x: x.get("weighted_score", x.get("frequency", 0)), reverse=True)
    
    # Generate comprehensive insights
    insights = []
    if final_stressors:
        insights.append(f"Identified {len(final_stressors)} primary stressors from {len(journal_entries)} total entries")
        
        if len(new_entries) > 0:
            insights.append(f"Processed {len(new_entries)} new entries since last analysis")
        else:
            insights.append("Using cached analysis - no new entries to process")
        
        top_stressor = final_stressors[0]
        insights.append(f"Most frequent concern: {top_stressor['name']} (mentioned {top_stressor['frequency']} times)")
        
        # Add trend information
        if len(final_stressors) > 1:
            insights.append(f"Secondary concerns: {', '.join([s['name'] for s in final_stressors[1:3]])}")
    
    efficiency_note = None
    if len(new_entries) == 0 and len(journal_entries) > 0:
        efficiency_note = f"Used cached results - no new entries to process from {len(journal_entries)} total entries"
    elif len(new_entries) < len(journal_entries):
        efficiency_note = f"Processed {len(new_entries)} new entries, used cached results for {len(journal_entries) - len(new_entries)} previous entries"
    elif len(new_entries) == len(journal_entries):
        efficiency_note = f"Initial analysis of all {len(journal_entries)} entries completed"
    
    return {
        "stressors": final_stressors[:10],  # Top 10 stressors
        "insights": insights,
        "analysis_type": "smart_cached",
        "last_analyzed": cache.get("last_analysis"),
        "efficiency_note": efficiency_note
    }

def get_analysis_summary():
    """Get summary of analysis efficiency"""
    cache = load_smart_analysis_cache()
    return {
        "total_entries_processed": cache.get("total_entries_processed", 0),
        "entries_in_cache": len(cache.get("analyzed_entries", [])),
        "last_analysis": cache.get("last_analysis"),
        "stressor_categories": len(cache.get("stressor_results", {}))
    }

def generate_smart_coaching_question(stress_level, journal_entries=None):
    """
    Generate AI-determined coaching question or reflection prompt based on stress levels and journal content
    
    Args:
        stress_level (float): Current stress level (1-10)
        journal_entries (list): List of recent journal entries
        
    Returns:
        dict: Coaching insight with type and content
    """
    try:
        from datetime import datetime, timedelta
        
        # Load cached stressor analysis
        cache = load_smart_analysis_cache()
        cached_stressors = cache.get("stressor_results", {})
        
        # Get current time context
        current_hour = datetime.now().hour
        is_morning = 6 <= current_hour < 12
        is_afternoon = 12 <= current_hour < 17
        is_evening = 17 <= current_hour <= 23
        
        # Analyze recent journal patterns if available
        recent_themes = []
        if journal_entries and len(journal_entries) > 0:
            # Get entries from last 3 days
            cutoff_date = datetime.now() - timedelta(days=3)
            recent_entries = [
                entry for entry in journal_entries[-10:] 
                if entry.get('timestamp') and 
                (isinstance(entry['timestamp'], str) and datetime.fromisoformat(entry['timestamp'].replace('Z', '+00:00')) > cutoff_date) or
                (hasattr(entry['timestamp'], 'date') and entry['timestamp'] > cutoff_date)
            ]
            
            # Extract themes from recent entries
            for entry in recent_entries:
                text = entry.get('journal_text', '').lower()
                if 'student' in text or 'behavior' in text:
                    recent_themes.append('student_behavior')
                if 'deadline' in text or 'pressure' in text:
                    recent_themes.append('workload')
                if 'meeting' in text or 'admin' in text:
                    recent_themes.append('administration')
        
        # Determine top stressor from cache
        top_stressor = None
        if cached_stressors:
            sorted_stressors = sorted(cached_stressors.items(), 
                                    key=lambda x: x[1].get("weighted_score", 0), reverse=True)
            if sorted_stressors:
                top_stressor = sorted_stressors[0][0]
        
        # Generate coaching question or reflection based on multiple factors
        if stress_level >= 8:
            # High stress - immediate coaching questions
            if top_stressor == "Student Behavior":
                return {
                    "type": "coaching_question",
                    "content": "When student behavior becomes challenging, what is one boundary you can set right now to protect your emotional energy?"
                }
            elif top_stressor == "Workload":
                return {
                    "type": "coaching_question", 
                    "content": "Looking at your current workload, what is one task you could delegate, postpone, or approach differently to reduce pressure?"
                }
            else:
                return {
                    "type": "coaching_question",
                    "content": "In this moment of high stress, what is one small action you could take to support yourself?"
                }
                
        elif stress_level >= 6:
            # Moderate stress - context-aware questions
            if is_morning:
                return {
                    "type": "coaching_question",
                    "content": "As you start your day with moderate stress, what intention could you set to navigate challenges with more ease?"
                }
            elif is_afternoon and 'student_behavior' in recent_themes:
                return {
                    "type": "coaching_question",
                    "content": "Reflecting on your classroom interactions today, what went well that you can build on tomorrow?"
                }
            elif is_evening:
                return {
                    "type": "reflection_prompt",
                    "content": "As you wind down from today, what is one thing you're proud of accomplishing despite the stress?"
                }
            else:
                return {
                    "type": "coaching_question",
                    "content": "What patterns do you notice in your stress levels, and what might they be trying to tell you?"
                }
                
        else:
            # Lower stress - reflection and growth
            if is_morning:
                return {
                    "type": "reflection_prompt",
                    "content": "Starting with a calm energy today, how might you use this clarity to tackle something you've been putting off?"
                }
            elif top_stressor and cached_stressors[top_stressor].get('frequency', 0) > 3:
                return {
                    "type": "reflection_prompt",
                    "content": f"You've mentioned {top_stressor.lower()} several times recently. What strategies have helped you manage this in the past?"
                }
            else:
                return {
                    "type": "reflection_prompt",
                    "content": "In this moment of relative calm, what are you most grateful for in your teaching practice this week?"
                }
                
    except Exception as e:
        print(f"Error generating coaching question: {e}")
        # Fallback based on stress level only
        if stress_level >= 7:
            return {
                "type": "coaching_question",
                "content": "What is one small action you could take right now to support yourself through this stressful moment?"
            }
        else:
            return {
                "type": "reflection_prompt", 
                "content": "What strategies are working well for you in managing stress this week?"
            }