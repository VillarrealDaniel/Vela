"""
AI-powered analysis module for journal entries and stress patterns.
This module leverages OpenAI's GPT models to:
1. Identify stressors from journal entries
2. Categorize and tag recurring stressors
3. Generate personalized recommendations
"""

import os
import sys
import json
import datetime
import time
import threading
from typing import List, Dict, Any, Optional, Tuple

# Define token loading function directly to avoid circular imports
def load_api_token(token_name):
    """
    Load a specific API token from secure file
    
    Args:
        token_name (str): Name of the token to load
        
    Returns:
        str: API token, or None if not found
    """
    try:
        if os.path.exists(".api_token.json"):
            with open(".api_token.json", "r") as f:
                tokens = json.load(f)
                return tokens.get(token_name)
    except:
        pass
    return None

# Import OpenAI for AI analysis
from openai import OpenAI

# Set default provider and model
AI_PROVIDER = "none"
AI_MODEL = "none"
client = None

# Initialize OpenAI client
def initialize_openai_client():
    """Initialize the OpenAI client with the API key"""
    global client, AI_PROVIDER, AI_MODEL
    
    try:
        # Try to get the OpenAI key from saved tokens first
        openai_key = load_api_token("openai_key")
        
        # If not found in saved tokens, try environment variable
        if not openai_key:
            openai_key = os.environ.get("OPENAI_API_KEY")
            
        # If we have a key, use it
        if openai_key:
            # Also set it in environment for OpenAI library to use
            os.environ["OPENAI_API_KEY"] = openai_key
            client = OpenAI(api_key=openai_key)
            AI_PROVIDER = "openai"
            # the newest OpenAI model is "gpt-4o" which was released May 13, 2024
            AI_MODEL = "gpt-4o"
            print(f"Using OpenAI for AI analysis with model {AI_MODEL}")
            return True
        else:
            # No API key found
            print("No API key found for OpenAI")
            AI_PROVIDER = "none"
            return False
    except Exception as e:
        print(f"Error initializing AI client: {e}")
        AI_PROVIDER = "none"
        AI_MODEL = "none"
        client = None
        return False

# Initialize the OpenAI client
initialize_openai_client()

# Define paths for storing analysis results
STRESSOR_TAGS_PATH = "stressor_tags.json"
RECOMMENDATIONS_PATH = "recommendations.json"
ANALYSIS_STATE_PATH = "analysis_state.json"

# Analysis state tracking
analysis_thread = None
analysis_active = False

def load_stressor_tags() -> Dict[str, Any]:
    """
    Load existing stressor tags from JSON file
    
    Returns:
        dict: Dictionary of stressor tags and metadata
    """
    if os.path.exists(STRESSOR_TAGS_PATH):
        try:
            with open(STRESSOR_TAGS_PATH, 'r') as f:
                return json.load(f)
        except:
            return {"tags": {}, "last_updated": None}
    else:
        return {"tags": {}, "last_updated": None}

def save_stressor_tags(stressor_tags: Dict[str, Any]) -> None:
    """
    Save stressor tags to JSON file
    
    Args:
        stressor_tags (dict): Dictionary of stressor tags and metadata
    """
    stressor_tags["last_updated"] = datetime.datetime.now().isoformat()
    with open(STRESSOR_TAGS_PATH, 'w') as f:
        json.dump(stressor_tags, f, indent=4)

def load_recommendations() -> Dict[str, Any]:
    """
    Load existing recommendations from JSON file
    
    Returns:
        dict: Dictionary of recommendations and metadata
    """
    if os.path.exists(RECOMMENDATIONS_PATH):
        try:
            with open(RECOMMENDATIONS_PATH, 'r') as f:
                return json.load(f)
        except:
            return {"recommendations": {}, "last_updated": None}
    else:
        return {"recommendations": {}, "last_updated": None}

def save_recommendations(recommendations: Dict[str, Any]) -> None:
    """
    Save recommendations to JSON file
    
    Args:
        recommendations (dict): Dictionary of recommendations and metadata
    """
    recommendations["last_updated"] = datetime.datetime.now().isoformat()
    with open(RECOMMENDATIONS_PATH, 'w') as f:
        json.dump(recommendations, f, indent=4)

def analyze_journal_entries(entries: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyze journal entries to identify and tag stressors
    
    Args:
        entries (list): List of journal entry dictionaries
    
    Returns:
        dict: Dictionary containing identified stressors and tags
    """
    # If no entries, return empty results
    if not entries:
        return {"tags": {}, "stressors": []}
    
    # Load existing stressor tags
    stressor_tags = load_stressor_tags()
    
    # Prepare entries for analysis
    recent_entries = sorted(entries, key=lambda x: x.get('timestamp', ''), reverse=True)
    
    # Limit to most recent 20 entries for analysis to avoid token limits
    recent_entries = recent_entries[:20]
    
    # Convert entries to text for analysis
    entries_text = ""
    for entry in recent_entries:
        timestamp = entry.get('timestamp', '')
        stress_level = entry.get('stress_level', 0)
        journal_text = entry.get('journal_text', '')
        stressors = entry.get('stressors', '')
        selected_prompts = entry.get('selected_prompts', [])
        
        entries_text += f"Date: {timestamp}\n"
        entries_text += f"Stress Level: {stress_level}/10\n"
        
        # Include selected prompts if available
        if selected_prompts:
            prompts_text = ", ".join(selected_prompts)
            entries_text += f"Selected Prompts: {prompts_text}\n"
            
        entries_text += f"Journal Text: {journal_text}\n"
        entries_text += f"Reported Stressors: {stressors}\n\n"
    
    # Structure the prompt for stressor identification
    prompt = f"""
    Analyze these teacher journal entries to identify recurring stressors and patterns.
    Focus especially on interpersonal stressors, workplace dynamics, and teaching-specific challenges.
    
    JOURNAL ENTRIES:
    {entries_text}
    
    For each significant stressor you identify, provide:
    1. A short tag name (e.g., "principal_interactions", "curriculum_changes")
    2. Category (choose from: student, colleague, administrative, personal)
    3. Frequency (how often it appears)
    4. Average stress impact (estimated from context)
    5. Related keywords and phrases found in entries
    
    Return ONLY a valid JSON object with this structure:
    {{
        "identified_stressors": [
            {{
                "tag": "short_tag_name",
                "name": "Descriptive Name",
                "category": "category_name",
                "frequency": number,
                "stress_impact": number,
                "keywords": ["keyword1", "keyword2"]
            }}
        ]
    }}
    """
    
    try:
        # Call the appropriate AI API based on available provider
        if AI_PROVIDER == "openai":
            # Use OpenAI
            # Re-initialize the client to ensure we have the latest key
            if initialize_openai_client():
                try:
                    # the newest OpenAI model is "gpt-4o" which was released May 13, 2024
                    print(f"Making OpenAI API call with model: {AI_MODEL}")
                    
                    # Direct API call using the Python requests library for better control
                    import requests
                    
                    # Get the API key
                    api_key = os.environ.get("OPENAI_API_KEY")
                    
                    headers = {
                        "Content-Type": "application/json",
                        "Authorization": f"Bearer {api_key}"
                    }
                    
                    data = {
                        "model": AI_MODEL,
                        "messages": [
                            {"role": "system", "content": "You are an expert educational psychologist specializing in teacher stress and workplace dynamics."},
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.1,
                        "response_format": {"type": "json_object"}
                    }
                    
                    response = requests.post(
                        "https://api.openai.com/v1/chat/completions",
                        headers=headers,
                        json=data
                    )
                    
                    if response.status_code == 200:
                        response_data = response.json()
                        print(f"OpenAI API call successful using model: {AI_MODEL}")
                        # Create a response object with the same structure as the OpenAI SDK
                        class ResponseObj:
                            class Choice:
                                class Message:
                                    def __init__(self, content):
                                        self.content = content
                                
                                def __init__(self, message_content):
                                    self.message = self.Message(message_content)
                            
                            def __init__(self, choices):
                                self.choices = [self.Choice(choices[0]["message"]["content"])]
                        
                        response = ResponseObj([{"message": {"content": response_data["choices"][0]["message"]["content"]}}])
                    else:
                        error_message = f"OpenAI API error: {response.status_code} - {response.text}"
                        print(error_message)
                        raise Exception(error_message)
                except Exception as e:
                    print(f"Error calling OpenAI API: {e}")
                    raise Exception(f"Error calling OpenAI API: {e}")
            else:
                raise Exception("Failed to initialize OpenAI client")
            # Extract and parse the response
            result_text = response.choices[0].message.content
        else:
            raise Exception("No AI provider configured")
            
        result = json.loads(result_text)
        
        # Update stressor tags with new information
        for stressor in result.get("identified_stressors", []):
            tag = stressor.get("tag")
            if tag:
                # If tag exists, update its data
                if tag in stressor_tags["tags"]:
                    stressor_tags["tags"][tag]["frequency"] += stressor.get("frequency", 1)
                    stressor_tags["tags"][tag]["stress_impact"] = (
                        stressor_tags["tags"][tag]["stress_impact"] + stressor.get("stress_impact", 5)
                    ) / 2
                    # Update keywords, avoiding duplicates
                    for keyword in stressor.get("keywords", []):
                        if keyword not in stressor_tags["tags"][tag]["keywords"]:
                            stressor_tags["tags"][tag]["keywords"].append(keyword)
                # Otherwise create new tag
                else:
                    stressor_tags["tags"][tag] = {
                        "name": stressor.get("name", tag),
                        "category": stressor.get("category", "other"),
                        "frequency": stressor.get("frequency", 1),
                        "stress_impact": stressor.get("stress_impact", 5),
                        "keywords": stressor.get("keywords", []),
                        "first_identified": datetime.datetime.now().isoformat()
                    }
        
        # Save updated stressor tags
        save_stressor_tags(stressor_tags)
        
        return {
            "tags": stressor_tags["tags"],
            "stressors": result.get("identified_stressors", [])
        }
    
    except Exception as e:
        error_msg = str(e)
        print(f"Error analyzing journal entries: {e}")
        
        # Provide user-friendly error messages based on error type
        user_message = "Unable to analyze journal entries. Please try again later."
        
        if "insufficient_quota" in error_msg:
            user_message = "AI usage limit reached. Your entries are saved but cannot be analyzed at this time."
        elif "invalid_api_key" in error_msg or "incorrect api key" in error_msg.lower():
            user_message = "Authentication issue with AI provider. Please check API key settings."
        elif "rate_limit" in error_msg:
            user_message = "Too many requests to AI service. Please try again in a few minutes."
        elif "timeout" in error_msg or "connection" in error_msg.lower():
            user_message = "Connection to AI service timed out. Please check your internet connection."
            
        return {
            "tags": stressor_tags["tags"], 
            "stressors": [], 
            "error": True,
            "error_type": "ai_connection",
            "error_message": user_message,
            "technical_details": error_msg
        }

def generate_recommendations(stressor_tags: Dict[str, Any], 
                           stress_level: float,
                           recent_entries: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Generate personalized recommendations based on identified stressors
    
    Args:
        stressor_tags (dict): Dictionary of identified stressor tags
        stress_level (float): Current stress level
        recent_entries (list): List of recent journal entries
    
    Returns:
        dict: Dictionary containing personalized recommendations
    """
    # Load existing recommendations
    recommendations_data = load_recommendations()
    
    # If no stressors, return generic recommendations
    if not stressor_tags or not stressor_tags.get("tags"):
        return recommendations_data
    
    # Sort stressors by stress impact and frequency
    sorted_stressors = sorted(
        stressor_tags["tags"].items(),
        key=lambda x: (x[1].get("stress_impact", 0) * x[1].get("frequency", 0)),
        reverse=True
    )
    
    # Take top 3 stressors
    top_stressors = sorted_stressors[:3]
    
    # Prepare stressor info for prompt
    stressor_info = ""
    for tag, info in top_stressors:
        stressor_info += f"Stressor: {info.get('name', tag)}\n"
        stressor_info += f"Category: {info.get('category', 'other')}\n"
        stressor_info += f"Stress Impact: {info.get('stress_impact', 0)}/10\n"
        stressor_info += f"Frequency: Mentioned {info.get('frequency', 0)} times\n"
        stressor_info += f"Keywords: {', '.join(info.get('keywords', []))}\n\n"
    
    # Prepare recent entry info for context
    recent_entry_text = ""
    if recent_entries:
        entry = recent_entries[0]  # Most recent entry
        
        # Check for selected prompts
        selected_prompts = entry.get('selected_prompts', [])
        selected_prompts_text = ""
        if selected_prompts:
            prompts_formatted = "\n- ".join(selected_prompts)
            selected_prompts_text = f"Selected Prompts:\n- {prompts_formatted}\n"
        
        recent_entry_text = f"""
        Most recent journal entry:
        Date: {entry.get('timestamp', '')}
        Stress Level: {entry.get('stress_level', 0)}/10
        {selected_prompts_text}
        Text: {entry.get('journal_text', '')}
        Reported Stressors: {entry.get('stressors', '')}
        """
    
    # Structure the prompt for recommendation generation
    prompt = f"""
    Generate personalized stress management recommendations for a teacher with these top stressors:
    
    {stressor_info}
    
    Current stress level: {stress_level}/10
    
    {recent_entry_text}
    
    Provide three types of recommendations:
    1. Individual interactions: Strategies for dealing with specific people related to these stressors
    2. Context-based: Techniques for managing these stressors in specific settings
    3. Systemic approaches: Longer-term solutions to address recurring patterns
    
    Return ONLY a valid JSON object with this structure:
    {{
        "recommendations": [
            {{
                "type": "individual" or "context" or "systemic",
                "stressor_tag": "tag_name",
                "title": "Short recommendation title",
                "description": "Detailed explanation of the recommendation",
                "quick_implementation": "Brief implementation tip",
                "expected_benefit": "How this will help"
            }}
        ]
    }}
    """
    
    try:
        # Call the appropriate AI API based on available provider
        if AI_PROVIDER == "anthropic":
            response = client.messages.create(
                model=AI_MODEL,
                max_tokens=4000,
                system="You are an expert in teacher stress management, workplace psychology, and educational wellbeing.",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            # Extract and parse the response
            result_text = response.content[0].text
        else:
            # Use OpenAI
            response = client.chat.completions.create(
                model=AI_MODEL,
                messages=[
                    {"role": "system", "content": "You are an expert in teacher stress management, workplace psychology, and educational wellbeing."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            # Extract and parse the response
            result_text = response.choices[0].message.content
            
        result = json.loads(result_text)
        
        # Add new recommendations
        new_recommendations = result.get("recommendations", [])
        
        # Update existing recommendations
        for recommendation in new_recommendations:
            # Create a unique ID for the recommendation
            stressor_tag = recommendation.get("stressor_tag", "general")
            rec_type = recommendation.get("type", "general")
            rec_title = recommendation.get("title", "Recommendation")
            rec_id = f"{stressor_tag}_{rec_type}_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            # Add to recommendations
            recommendations_data["recommendations"][rec_id] = {
                "stressor_tag": stressor_tag,
                "type": rec_type,
                "title": rec_title,
                "description": recommendation.get("description", ""),
                "quick_implementation": recommendation.get("quick_implementation", ""),
                "expected_benefit": recommendation.get("expected_benefit", ""),
                "generated_at": datetime.datetime.now().isoformat(),
                "for_stress_level": stress_level,
                "applied": False,
                "effectiveness": None
            }
        
        # Save updated recommendations
        save_recommendations(recommendations_data)
        
        return {"recommendations": new_recommendations}
    
    except Exception as e:
        error_msg = str(e)
        print(f"Error generating recommendations: {e}")
        
        # Provide user-friendly error messages based on error type
        user_message = "Unable to generate recommendations. Please try again later."
        
        if "insufficient_quota" in error_msg:
            user_message = "AI usage limit reached. Please try again later or check your subscription."
        elif "invalid_api_key" in error_msg or "incorrect api key" in error_msg.lower():
            user_message = "Authentication issue with AI provider. Please check API key settings."
        elif "rate_limit" in error_msg:
            user_message = "Too many requests to AI service. Please try again in a few minutes."
        elif "timeout" in error_msg or "connection" in error_msg.lower():
            user_message = "Connection to AI service timed out. Please check your internet connection."
            
        return {
            "recommendations": [], 
            "error": True,
            "error_type": "ai_connection",
            "error_message": user_message,
            "technical_details": error_msg
        }

def get_stressor_insights(stress_history, journal_entries, top_n=5):
    """
    Get insights about stressors based on stress history and journal entries
    
    Args:
        stress_history (list): List of stress history entries
        journal_entries (list): List of journal entries
        top_n (int): Number of top stressors to return
    
    Returns:
        dict: Dictionary containing stressor insights
    """
    # Analyze journal entries for stressors
    analysis_results = analyze_journal_entries(journal_entries)
    
    # Load stressor tags
    stressor_tags = load_stressor_tags()
    
    # Generate insights based on stressor tags and stress history
    sorted_stressors = sorted(
        stressor_tags["tags"].items(),
        key=lambda x: (x[1].get("stress_impact", 0) * x[1].get("frequency", 0)),
        reverse=True
    )
    
    # Get top stressors
    top_stressors = sorted_stressors[:top_n]
    
    # Format insights for display
    insights = []
    for tag, info in top_stressors:
        insights.append({
            "tag": tag,
            "name": info.get("name", tag),
            "category": info.get("category", "other"),
            "stress_impact": info.get("stress_impact", 0),
            "frequency": info.get("frequency", 0),
            "keywords": info.get("keywords", [])
        })
    
    return {
        "insights": insights,
        "last_analyzed": stressor_tags.get("last_updated")
    }

def get_personalized_recommendations(stress_level, journal_entries=None, top_n=3):
    """
    Get personalized recommendations based on current stress level and journals
    
    Args:
        stress_level (float): Current stress level
        journal_entries (list, optional): List of journal entries
        top_n (int): Number of recommendations to return
    
    Returns:
        list: List of recommendation dictionaries
    """
    # Load stressor tags and recommendations
    stressor_tags = load_stressor_tags()
    recommendations_data = load_recommendations()
    
    # If no journal entries provided, use an empty list
    if journal_entries is None:
        journal_entries = []
    
    # Get recent entries
    recent_entries = sorted(journal_entries, 
                           key=lambda x: x.get('timestamp', ''), 
                           reverse=True)[:5]
    
    # Generate new recommendations if needed
    if not recommendations_data.get("recommendations") or len(recent_entries) > 0:
        generate_recommendations({"tags": stressor_tags.get("tags", {})}, 
                               stress_level, 
                               recent_entries)
        # Reload with new recommendations
        recommendations_data = load_recommendations()
    
    # Filter recommendations for relevance to current stress level
    relevant_recommendations = []
    for rec_id, rec_info in recommendations_data.get("recommendations", {}).items():
        # Consider recommendations within 2 points of current stress level
        if abs(rec_info.get("for_stress_level", 5) - stress_level) <= 2:
            relevant_recommendations.append({
                "id": rec_id,
                "title": rec_info.get("title", ""),
                "description": rec_info.get("description", ""),
                "quick_implementation": rec_info.get("quick_implementation", ""),
                "expected_benefit": rec_info.get("expected_benefit", ""),
                "type": rec_info.get("type", "general"),
                "stressor_tag": rec_info.get("stressor_tag", "general")
            })
    
    # Sort by relevance (newer recommendations first)
    relevant_recommendations.sort(key=lambda x: x.get("id", ""), reverse=True)
    
    return relevant_recommendations[:top_n]

def analyze_journal_text_sentiment(journal_text, reported_stressors=None, selected_prompts=None):
    """
    Analyze journal text to estimate stress level and identify emotions and stressors
    
    Args:
        journal_text (str): Journal entry text content
        reported_stressors (str, optional): Comma-separated stressors reported by user
        selected_prompts (list, optional): List of journal prompts selected by the teacher
    
    Returns:
        dict: Dictionary containing sentiment analysis results
    """
    if not journal_text.strip():
        return None
    
    # Prepare selected prompts text if available
    selected_prompts_text = ""
    if selected_prompts and len(selected_prompts) > 0:
        prompts_formatted = "\n".join([f"- {prompt}" for prompt in selected_prompts])
        selected_prompts_text = f"\nSELECTED PROMPTS:\n{prompts_formatted}\n"
    
    # Prepare the prompt for sentiment analysis
    prompt = f"""
    Analyze this teacher's journal entry to estimate their stress level and identify emotions and potential stressors.
    
    JOURNAL ENTRY:
    {journal_text}
    
    {f"SELF-REPORTED STRESSORS: {reported_stressors}" if reported_stressors else ""}
    {selected_prompts_text}
    
    Estimate the teacher's stress level on a scale of 1-10, where:
    1-3 = Low stress
    4-6 = Moderate stress
    7-10 = High stress
    
    Also identify the primary emotions expressed and any potential stressors not already self-reported.
    
    Return ONLY a valid JSON object with this structure:
    {{
        "estimated_stress": number,
        "primary_emotions": ["emotion1", "emotion2"], 
        "suggested_stressors": ["stressor1", "stressor2"]
    }}
    """
    
    try:
        # Call the appropriate AI API based on available provider
        if AI_PROVIDER == "anthropic":
            response = client.messages.create(
                model=AI_MODEL,
                max_tokens=4000,
                system="You are an expert in teacher psychology and stress detection from text.",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2
            )
            # Extract and parse the response
            result_text = response.content[0].text
        else:
            # Use OpenAI
            response = client.chat.completions.create(
                model=AI_MODEL,
                messages=[
                    {"role": "system", "content": "You are an expert in teacher psychology and stress detection from text."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                response_format={"type": "json_object"}
            )
            # Extract and parse the response
            result_text = response.choices[0].message.content
            
        result = json.loads(result_text)
        
        return result
    
    except Exception as e:
        error_msg = str(e)
        print(f"Error analyzing journal sentiment: {e}")
        
        # Provide user-friendly error messages based on error type
        user_message = "Unable to analyze journal sentiment."
        
        if "insufficient_quota" in error_msg:
            user_message = "AI usage limit reached. Your journal was saved but sentiment couldn't be analyzed."
        elif "invalid_api_key" in error_msg or "incorrect api key" in error_msg.lower():
            user_message = "Authentication issue with AI provider. Please check API key settings."
        elif "rate_limit" in error_msg:
            user_message = "Too many requests to AI service. Please try again in a few minutes."
        elif "timeout" in error_msg or "connection" in error_msg.lower():
            user_message = "Connection to AI service timed out. Please check your internet connection."
            
        return {
            "estimated_stress": 5.0,  # Neutral fallback
            "primary_emotions": ["undetermined"],
            "suggested_stressors": ["Unable to analyze"],
            "error": True,
            "error_message": user_message
        }

def mark_recommendation_applied(rec_id, effectiveness=None):
    """
    Mark a recommendation as applied and record its effectiveness
    
    Args:
        rec_id (str): Recommendation ID
        effectiveness (int, optional): Effectiveness rating (1-10)
    
    Returns:
        bool: True if successful, False otherwise
    """
    # Load recommendations
    recommendations_data = load_recommendations()
    
    # Update recommendation if it exists
    if rec_id in recommendations_data.get("recommendations", {}):
        recommendations_data["recommendations"][rec_id]["applied"] = True
        if effectiveness is not None:
            recommendations_data["recommendations"][rec_id]["effectiveness"] = effectiveness
        recommendations_data["recommendations"][rec_id]["applied_at"] = datetime.datetime.now().isoformat()
        
        # Save updated recommendations
        save_recommendations(recommendations_data)
        return True
    
    return False

def load_analysis_state():
    """
    Load the analysis state which tracks when the last analysis was performed
    
    Returns:
        dict: Analysis state
    """
    if os.path.exists(ANALYSIS_STATE_PATH):
        try:
            with open(ANALYSIS_STATE_PATH, 'r') as f:
                return json.load(f)
        except:
            return {"last_analysis": None, "scheduled": True}
    else:
        return {"last_analysis": None, "scheduled": True}

def save_analysis_state(state):
    """
    Save the analysis state
    
    Args:
        state (dict): Analysis state
    """
    with open(ANALYSIS_STATE_PATH, 'w') as f:
        json.dump(state, f, indent=4)

def should_run_analysis():
    """
    Check if analysis should be run based on schedule (midnight) and last run time
    
    Returns:
        bool: True if analysis should be run, False otherwise
    """
    # Load analysis state
    state = load_analysis_state()
    
    # If analysis not scheduled, don't run
    if not state.get("scheduled", True):
        return False
    
    # Get current time
    now = datetime.datetime.now()
    
    # Get last analysis time
    last_analysis = state.get("last_analysis")
    if last_analysis:
        last_analysis = datetime.datetime.fromisoformat(last_analysis)
    else:
        # If never analyzed, run analysis
        return True
    
    # Check if today's analysis already run (after midnight)
    today_midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
    
    return last_analysis < today_midnight

def run_scheduled_analysis(from_journal_entries=None):
    """
    Run scheduled analysis at midnight
    
    Args:
        from_journal_entries (list, optional): List of journal entries to analyze
        
    Returns:
        dict: Results of analysis
    """
    global analysis_active
    
    # If analysis already running, skip
    if analysis_active:
        return {"status": "analysis_already_running"}
    
    analysis_active = True
    
    try:
        # Load journal entries if not provided
        if from_journal_entries is None:
            try:
                # Import here to avoid circular imports
                from journal import load_journal_entries
                journal_entries = load_journal_entries()
            except Exception as e:
                print(f"Error loading journal entries: {e}")
                journal_entries = []
        else:
            journal_entries = from_journal_entries
        
        # Get latest stress level if possible
        try:
            from app import get_latest_stress_level
            stress_level = get_latest_stress_level()
        except:
            # Default to moderate stress if can't access
            stress_level = 5.0
        
        # Run analysis
        analysis_results = analyze_journal_entries(journal_entries)
        
        # Generate recommendations
        recommendations = generate_recommendations(
            {"tags": analysis_results.get("tags", {})},
            stress_level,
            journal_entries[:5] if journal_entries else []
        )
        
        # Update analysis state
        state = load_analysis_state()
        state["last_analysis"] = datetime.datetime.now().isoformat()
        save_analysis_state(state)
        
        result = {
            "status": "success",
            "stressors_identified": len(analysis_results.get("stressors", [])),
            "recommendations_generated": len(recommendations.get("recommendations", [])),
            "timestamp": datetime.datetime.now().isoformat()
        }
    except Exception as e:
        error_msg = str(e)
        print(f"Error in scheduled analysis: {e}")
        
        # Provide user-friendly error messages based on error type
        user_message = "Unable to complete scheduled analysis. Will try again later."
        
        if "insufficient_quota" in error_msg:
            user_message = "AI usage limit reached. Analysis will resume when quota is available."
        elif "invalid_api_key" in error_msg or "incorrect api key" in error_msg.lower():
            user_message = "Authentication issue with AI provider. Please check API key settings."
        elif "rate_limit" in error_msg:
            user_message = "Too many requests to AI service. Will try again later."
        elif "timeout" in error_msg or "connection" in error_msg.lower():
            user_message = "Connection to AI service timed out. Will try again later."
        
        result = {
            "status": "error",
            "error": True,
            "error_type": "ai_connection",
            "error_message": user_message,
            "technical_details": error_msg,
            "timestamp": datetime.datetime.now().isoformat()
        }
    
    analysis_active = False
    return result

def start_scheduled_analysis_thread():
    """
    Start a thread to run scheduled analysis
    
    Returns:
        bool: True if thread started, False otherwise
    """
    global analysis_thread, analysis_active
    
    # If thread already running, don't start another
    if analysis_thread and analysis_thread.is_alive():
        print("Analysis thread already running")
        return False
    
    # Define the thread function
    def scheduled_analysis_loop():
        while True:
            try:
                # Check if analysis should be run
                if should_run_analysis():
                    print("Running scheduled stress pattern analysis...")
                    run_scheduled_analysis()
                    print("Scheduled analysis complete.")
                
                # Sleep for 15 minutes before checking again
                time.sleep(900)
            except Exception as e:
                print(f"Error in scheduled analysis thread: {e}")
                time.sleep(300)  # On error, wait 5 minutes
    
    # Start thread
    analysis_thread = threading.Thread(target=scheduled_analysis_loop, daemon=True)
    analysis_thread.start()
    print("Started scheduled analysis thread.")
    return True

def toggle_scheduled_analysis(enable=True):
    """
    Enable or disable scheduled analysis
    
    Args:
        enable (bool): True to enable, False to disable
        
    Returns:
        dict: Updated analysis state
    """
    state = load_analysis_state()
    state["scheduled"] = enable
    save_analysis_state(state)
    return state