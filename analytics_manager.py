"""
Analytics Manager for Teacher Wellness App
Handles user activity tracking, stressor analysis, and technique effectiveness
Only collects data for users who have explicitly consented
"""

import streamlit as st
import json
from datetime import datetime, timezone, date
from typing import Dict, List, Optional, Any
from supabase_client import get_supabase_manager
import logging

logger = logging.getLogger(__name__)

class AnalyticsManager:
    def __init__(self):
        self.supabase = get_supabase_manager()
        self.local_analytics_file = "analytics_cache.json"
        
    def user_has_consented(self, user_id: str = None) -> bool:
        """Check if current user has consented to analytics"""
        try:
            if user_id:
                # Check specific user's consent
                if self.supabase.is_available():
                    result = self.supabase.supabase.table("users").select("analytics_consent").eq("id", user_id).execute()
                    if result.data:
                        return result.data[0].get("analytics_consent", False)
            else:
                # Check current session user
                current_user = self.supabase.get_current_user()
                if current_user:
                    return current_user.get("analytics_consent", False)
                    
            return False
        except Exception as e:
            logger.error(f"Error checking consent: {e}")
            return False
    
    def log_session_start(self, stress_level: float = None):
        """Log when user starts a session"""
        if not self.user_has_consented():
            return
            
        try:
            session_data = {
                "session_start": datetime.now(timezone.utc).isoformat(),
                "stress_level_start": stress_level,
                "features_used": []
            }
            
            # Store in session state for later completion
            st.session_state.analytics_session = session_data
            
            logger.info("Session start logged")
            
        except Exception as e:
            logger.error(f"Failed to log session start: {e}")
    
    def log_feature_usage(self, feature_name: str):
        """Log when user accesses a feature"""
        if not self.user_has_consented():
            return
            
        try:
            if "analytics_session" in st.session_state:
                if feature_name not in st.session_state.analytics_session.get("features_used", []):
                    st.session_state.analytics_session["features_used"].append(feature_name)
                    
            logger.info(f"Feature usage logged: {feature_name}")
            
        except Exception as e:
            logger.error(f"Failed to log feature usage: {e}")
    
    def log_technique_usage(self, technique_name: str, category: str, duration_minutes: int = None, 
                           effectiveness_rating: int = None, stress_before: float = None, 
                           stress_after: float = None, context: str = "unknown"):
        """Log self-regulation technique usage"""
        if not self.user_has_consented():
            return
            
        try:
            user = self.supabase.get_current_user()
            if not user:
                return
                
            technique_data = {
                "user_id": user["id"],
                "technique_name": technique_name,
                "technique_category": category,
                "duration_minutes": duration_minutes,
                "effectiveness_rating": effectiveness_rating,
                "stress_before": stress_before,
                "stress_after": stress_after,
                "time_of_day": datetime.now().time().isoformat(),
                "context": context,
                "used_at": datetime.now(timezone.utc).isoformat()
            }
            
            if self.supabase.is_available():
                self.supabase.supabase.table("technique_usage").insert(technique_data).execute()
            else:
                # Cache locally for later sync
                self._cache_analytics_data("technique_usage", technique_data)
                
            logger.info(f"Technique usage logged: {technique_name}")
            
        except Exception as e:
            logger.error(f"Failed to log technique usage: {e}")
    
    def log_stressor_identified(self, stressor_name: str, category: str, impact_score: float):
        """Log when a stressor is identified through journal analysis"""
        if not self.user_has_consented():
            return
            
        try:
            user = self.supabase.get_current_user()
            if not user:
                return
                
            stressor_data = {
                "user_id": user["id"],
                "stressor_name": stressor_name,
                "category": category,
                "impact_score": impact_score,
                "date_identified": date.today().isoformat(),
                "frequency": 1
            }
            
            if self.supabase.is_available():
                # Try to update existing stressor or insert new one
                existing = self.supabase.supabase.table("user_stressors").select("*").eq("user_id", user["id"]).eq("stressor_name", stressor_name).eq("date_identified", date.today().isoformat()).execute()
                
                if existing.data:
                    # Update frequency
                    self.supabase.supabase.table("user_stressors").update({
                        "frequency": existing.data[0]["frequency"] + 1,
                        "impact_score": max(existing.data[0]["impact_score"], impact_score)
                    }).eq("id", existing.data[0]["id"]).execute()
                else:
                    # Insert new stressor
                    self.supabase.supabase.table("user_stressors").insert(stressor_data).execute()
            else:
                # Cache locally
                self._cache_analytics_data("user_stressors", stressor_data)
                
            logger.info(f"Stressor logged: {stressor_name}")
            
        except Exception as e:
            logger.error(f"Failed to log stressor: {e}")
    
    def log_journal_insights(self, entry_date: date, stress_level: float, 
                           stressors: List[str], mood_indicators: List[str], 
                           growth_areas: List[str]):
        """Log insights from journal analysis (not the journal content itself)"""
        if not self.user_has_consented():
            return
            
        try:
            user = self.supabase.get_current_user()
            if not user:
                return
                
            insight_data = {
                "user_id": user["id"],
                "entry_date": entry_date.isoformat(),
                "stress_level": stress_level,
                "dominant_stressors": stressors,
                "mood_indicators": mood_indicators,
                "growth_areas": growth_areas,
                "analysis_timestamp": datetime.now(timezone.utc).isoformat()
            }
            
            if self.supabase.is_available():
                # Upsert (update or insert)
                self.supabase.supabase.table("journal_insights").upsert(insight_data).execute()
            else:
                self._cache_analytics_data("journal_insights", insight_data)
                
            logger.info(f"Journal insights logged for {entry_date}")
            
        except Exception as e:
            logger.error(f"Failed to log journal insights: {e}")
    
    def complete_session(self, stress_level_end: float = None):
        """Complete and log session analytics"""
        if not self.user_has_consented():
            return
            
        try:
            if "analytics_session" not in st.session_state:
                return
                
            user = self.supabase.get_current_user()
            if not user:
                return
                
            session = st.session_state.analytics_session
            session_end = datetime.now(timezone.utc)
            session_start = datetime.fromisoformat(session["session_start"])
            duration = int((session_end - session_start).total_seconds() / 60)
            
            session_data = {
                "user_id": user["id"],
                "session_start": session["session_start"],
                "session_end": session_end.isoformat(),
                "duration_minutes": duration,
                "features_used": session.get("features_used", []),
                "stress_level_start": session.get("stress_level_start"),
                "stress_level_end": stress_level_end
            }
            
            if self.supabase.is_available():
                self.supabase.supabase.table("user_sessions").insert(session_data).execute()
            else:
                self._cache_analytics_data("user_sessions", session_data)
                
            # Clear session
            del st.session_state.analytics_session
            logger.info(f"Session completed: {duration} minutes")
            
        except Exception as e:
            logger.error(f"Failed to complete session: {e}")
    
    def _cache_analytics_data(self, table_name: str, data: Dict[str, Any]):
        """Cache analytics data locally when Supabase is unavailable"""
        try:
            cache_data = {"table": table_name, "data": data, "timestamp": datetime.now(timezone.utc).isoformat()}
            
            # Read existing cache
            try:
                with open(self.local_analytics_file, 'r') as f:
                    cache = json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                cache = []
            
            cache.append(cache_data)
            
            # Write back
            with open(self.local_analytics_file, 'w') as f:
                json.dump(cache, f, indent=2)
                
        except Exception as e:
            logger.error(f"Failed to cache analytics data: {e}")
    
    def get_user_analytics_summary(self, user_id: str = None) -> Dict[str, Any]:
        """Get analytics summary for current user"""
        try:
            user = self.supabase.get_current_user()
            if not user:
                return {}
            
            target_user_id = user_id or user["id"]
            
            if not self.supabase.is_available():
                return {"error": "Analytics unavailable offline"}
            
            # Get technique usage stats
            techniques = self.supabase.supabase.table("technique_usage").select("*").eq("user_id", target_user_id).execute()
            
            # Get stressor patterns
            stressors = self.supabase.supabase.table("user_stressors").select("*").eq("user_id", target_user_id).execute()
            
            # Get session data
            sessions = self.supabase.supabase.table("user_sessions").select("*").eq("user_id", target_user_id).execute()
            
            return {
                "techniques_used": len(techniques.data) if techniques.data else 0,
                "unique_stressors": len(stressors.data) if stressors.data else 0,
                "total_sessions": len(sessions.data) if sessions.data else 0,
                "most_used_techniques": self._get_top_techniques(techniques.data) if techniques.data else [],
                "top_stressors": self._get_top_stressors(stressors.data) if stressors.data else []
            }
            
        except Exception as e:
            logger.error(f"Failed to get user analytics: {e}")
            return {"error": str(e)}
    
    def _get_top_techniques(self, technique_data: List[Dict]) -> List[Dict]:
        """Extract top techniques from usage data"""
        technique_counts = {}
        for usage in technique_data:
            name = usage["technique_name"]
            technique_counts[name] = technique_counts.get(name, 0) + 1
        
        return sorted(technique_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    
    def _get_top_stressors(self, stressor_data: List[Dict]) -> List[Dict]:
        """Extract top stressors from data"""
        return sorted(stressor_data, key=lambda x: x.get("impact_score", 0), reverse=True)[:5]

# Global analytics manager instance
_analytics_manager = None

def get_analytics_manager() -> AnalyticsManager:
    """Get singleton analytics manager instance"""
    global _analytics_manager
    if _analytics_manager is None:
        _analytics_manager = AnalyticsManager()
    return _analytics_manager