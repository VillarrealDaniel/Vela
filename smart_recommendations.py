"""
Smart Recommendations Engine for Teacher Stress Monitor
Delivers context-aware, adaptive recommendations based on timing, stress patterns, and user behavior.
"""

import streamlit as st
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import random

class SmartRecommendationEngine:
    def __init__(self):
        self.recommendation_history_file = 'recommendation_history.json'
        self.user_effectiveness_file = 'recommendation_effectiveness.json'
        
    def load_recommendation_history(self) -> Dict[str, Any]:
        """Load history of shown recommendations"""
        try:
            with open(self.recommendation_history_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {
                'shown_recommendations': [],
                'last_shown_times': {},
                'frequency_limits': {}
            }
    
    def save_recommendation_history(self, history: Dict[str, Any]):
        """Save recommendation history"""
        try:
            with open(self.recommendation_history_file, 'w') as f:
                json.dump(history, f, default=str, indent=2)
        except Exception as e:
            st.error(f"Failed to save recommendation history: {str(e)}")
    
    def load_effectiveness_data(self) -> Dict[str, Any]:
        """Load user effectiveness ratings for recommendations"""
        try:
            with open(self.user_effectiveness_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {
                'technique_ratings': {},
                'usage_counts': {},
                'dismissed_recommendations': [],
                'mastered_techniques': []
            }
    
    def save_effectiveness_data(self, data: Dict[str, Any]):
        """Save effectiveness data"""
        try:
            with open(self.user_effectiveness_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            st.error(f"Failed to save effectiveness data: {str(e)}")
    
    def get_teaching_context(self, schedule_data: Optional[List[Dict]] = None) -> str:
        """Determine current teaching context based on time and schedule"""
        now = datetime.now()
        current_hour = now.hour
        current_day = now.strftime('%A')
        
        # Basic time-based contexts
        if 6 <= current_hour < 8:
            return 'morning_prep'
        elif 8 <= current_hour < 16:
            if schedule_data:
                # Check if currently in a class vs prep period
                for event in schedule_data:
                    # This would check actual schedule - simplified for now
                    if event.get('category') == 'teaching':
                        return 'active_teaching'
                return 'prep_period'
            return 'school_hours'
        elif 16 <= current_hour < 18:
            return 'after_school'
        elif 18 <= current_hour < 22:
            return 'evening_personal'
        else:
            return 'rest_time'
    
    def get_stress_context(self, current_stress: float, recent_stress_history: List[Dict]) -> str:
        """Analyze stress context and trends"""
        if current_stress >= 8:
            return 'crisis_level'
        elif current_stress >= 7:
            return 'high_stress'
        elif current_stress >= 5:
            return 'moderate_stress'
        elif current_stress >= 3:
            return 'low_stress'
        else:
            return 'optimal_state'
    
    def get_contextual_recommendations(self, 
                                     current_stress: float,
                                     teaching_context: str,
                                     stress_context: str,
                                     user_schedule: Optional[List[Dict]] = None) -> List[Dict[str, Any]]:
        """Generate context-aware recommendations"""
        
        # Define recommendation database with context targeting
        recommendation_db = {
            'breathing': {
                'quick_box_breathing': {
                    'title': 'Quick Box Breathing',
                    'description': '4-4-4-4 breathing pattern',
                    'duration': '1-2 minutes',
                    'contexts': ['active_teaching', 'high_stress', 'crisis_level'],
                    'teaching_times': ['school_hours', 'prep_period'],
                    'effectiveness_rating': 4.2,
                    'instruction': 'Breathe in for 4, hold for 4, out for 4, hold for 4. Repeat 4 times.'
                },
                'extended_breathing': {
                    'title': 'Extended Breathing Session',
                    'description': 'Guided breathing with visualization',
                    'duration': '5-10 minutes',
                    'contexts': ['moderate_stress', 'after_school'],
                    'teaching_times': ['after_school', 'evening_personal'],
                    'effectiveness_rating': 4.5,
                    'instruction': 'Find a quiet space. Focus on slow, deep breaths while visualizing a calm place.'
                }
            },
            'mindfulness': {
                'micro_mindfulness': {
                    'title': '30-Second Mindfulness Reset',
                    'description': 'Quick awareness check-in',
                    'duration': '30 seconds',
                    'contexts': ['prep_period', 'moderate_stress'],
                    'teaching_times': ['school_hours'],
                    'effectiveness_rating': 3.8,
                    'instruction': 'Notice 3 things you can see, 2 you can hear, 1 you can feel.'
                },
                'walking_mindfulness': {
                    'title': 'Mindful Walking',
                    'description': 'Awareness during movement',
                    'duration': '3-5 minutes',
                    'contexts': ['after_school', 'low_stress'],
                    'teaching_times': ['after_school', 'morning_prep'],
                    'effectiveness_rating': 4.1,
                    'instruction': 'Walk slowly, focusing on each step and your surroundings.'
                }
            },
            'physical': {
                'desk_stretches': {
                    'title': 'Desk Stretches',
                    'description': 'Quick tension release',
                    'duration': '2-3 minutes',
                    'contexts': ['moderate_stress', 'school_hours'],
                    'teaching_times': ['prep_period', 'after_school'],
                    'effectiveness_rating': 3.9,
                    'instruction': 'Shoulder rolls, neck stretches, and gentle back twists at your desk.'
                },
                'power_pose': {
                    'title': 'Confidence Power Pose',
                    'description': 'Body language for confidence',
                    'duration': '1-2 minutes',
                    'contexts': ['morning_prep', 'moderate_stress'],
                    'teaching_times': ['morning_prep', 'prep_period'],
                    'effectiveness_rating': 3.7,
                    'instruction': 'Stand tall, hands on hips, chest open for 2 minutes in private.'
                }
            },
            'cognitive': {
                'three_good_things': {
                    'title': 'Three Good Things',
                    'description': 'Positive focus exercise',
                    'duration': '3-5 minutes',
                    'contexts': ['evening_personal', 'low_stress'],
                    'teaching_times': ['after_school', 'evening_personal'],
                    'effectiveness_rating': 4.3,
                    'instruction': 'Write down 3 good things that happened today and why they were meaningful.'
                },
                'perspective_shift': {
                    'title': 'Perspective Reframe',
                    'description': 'Cognitive restructuring',
                    'duration': '2-4 minutes',
                    'contexts': ['high_stress', 'moderate_stress'],
                    'teaching_times': ['prep_period', 'after_school'],
                    'effectiveness_rating': 4.0,
                    'instruction': 'Ask: "Will this matter in 5 years? What would I tell a friend in this situation?"'
                }
            }
        }
        
        # Filter recommendations based on context
        suitable_recommendations = []
        effectiveness_data = self.load_effectiveness_data()
        
        for category, techniques in recommendation_db.items():
            for technique_id, technique in techniques.items():
                # Check context match
                if (stress_context in technique['contexts'] or 
                    teaching_context in technique['teaching_times']):
                    
                    # Check if user has dismissed this recently
                    if technique_id not in effectiveness_data.get('dismissed_recommendations', []):
                        
                        # Boost score for techniques user has rated highly
                        user_rating = effectiveness_data.get('technique_ratings', {}).get(technique_id, 0)
                        adjusted_effectiveness = technique['effectiveness_rating'] + (user_rating * 0.5)
                        
                        technique_copy = technique.copy()
                        technique_copy['id'] = technique_id
                        technique_copy['category'] = category
                        technique_copy['adjusted_effectiveness'] = adjusted_effectiveness
                        suitable_recommendations.append(technique_copy)
        
        # Sort by adjusted effectiveness and context relevance
        suitable_recommendations.sort(key=lambda x: x['adjusted_effectiveness'], reverse=True)
        
        return suitable_recommendations[:3]  # Return top 3 recommendations
    
    def should_show_recommendation(self, recommendation_id: str, context: str) -> bool:
        """Determine if a recommendation should be shown based on frequency limits"""
        history = self.load_recommendation_history()
        
        # Don't show same recommendation too frequently
        last_shown = history.get('last_shown_times', {}).get(recommendation_id)
        if last_shown:
            last_shown_time = datetime.fromisoformat(last_shown)
            time_since = datetime.now() - last_shown_time
            
            # Minimum time between same recommendation: 4 hours
            if time_since < timedelta(hours=4):
                return False
        
        # Context-specific frequency limits
        context_limits = {
            'crisis_level': timedelta(minutes=30),  # Can show frequently during crisis
            'high_stress': timedelta(hours=1),
            'moderate_stress': timedelta(hours=2),
            'low_stress': timedelta(hours=4)
        }
        
        return True
    
    def mark_recommendation_shown(self, recommendation_id: str, context: str):
        """Record that a recommendation was shown"""
        history = self.load_recommendation_history()
        
        if 'shown_recommendations' not in history:
            history['shown_recommendations'] = []
        if 'last_shown_times' not in history:
            history['last_shown_times'] = {}
            
        history['shown_recommendations'].append({
            'id': recommendation_id,
            'context': context,
            'timestamp': datetime.now().isoformat()
        })
        
        history['last_shown_times'][recommendation_id] = datetime.now().isoformat()
        
        self.save_recommendation_history(history)
    
    def record_user_feedback(self, recommendation_id: str, action: str, effectiveness_rating: Optional[int] = None):
        """Record user interaction with recommendation"""
        effectiveness_data = self.load_effectiveness_data()
        
        if action == 'used':
            # Increment usage count
            if 'usage_counts' not in effectiveness_data:
                effectiveness_data['usage_counts'] = {}
            effectiveness_data['usage_counts'][recommendation_id] = effectiveness_data['usage_counts'].get(recommendation_id, 0) + 1
            
            # Record effectiveness rating if provided
            if effectiveness_rating:
                if 'technique_ratings' not in effectiveness_data:
                    effectiveness_data['technique_ratings'] = {}
                effectiveness_data['technique_ratings'][recommendation_id] = effectiveness_rating
        
        elif action == 'dismissed':
            # Add to dismissed list with timestamp
            if 'dismissed_recommendations' not in effectiveness_data:
                effectiveness_data['dismissed_recommendations'] = []
            effectiveness_data['dismissed_recommendations'].append(recommendation_id)
        
        self.save_effectiveness_data(effectiveness_data)

def display_smart_recommendations(current_stress: float, user_schedule: Optional[List[Dict]] = None):
    """Display context-aware recommendations using the smart engine"""
    engine = SmartRecommendationEngine()
    
    # Get current context
    teaching_context = engine.get_teaching_context(user_schedule)
    stress_context = engine.get_stress_context(current_stress, [])  # Simplified for now
    
    # Get appropriate recommendations
    recommendations = engine.get_contextual_recommendations(
        current_stress, teaching_context, stress_context, user_schedule
    )
    
    if not recommendations:
        return
    
    # Display recommendations with context awareness
    if stress_context == 'crisis_level':
        st.error("🚨 **High Stress Detected** - Immediate support recommended")
    elif stress_context == 'high_stress':
        st.warning("⚠️ **Elevated Stress** - Try these quick techniques")
    elif teaching_context == 'prep_period':
        st.info("📚 **Prep Period** - Perfect time for a quick reset")
    elif teaching_context == 'after_school':
        st.success("🏁 **After School** - Time to decompress")
    
    # Show top recommendation prominently
    top_rec = recommendations[0]
    
    if engine.should_show_recommendation(top_rec['id'], stress_context):
        with st.container():
            st.markdown(f"### 🎯 Recommended: {top_rec['title']}")
            st.markdown(f"**{top_rec['description']}** ({top_rec['duration']})")
            st.markdown(f"📝 {top_rec['instruction']}")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("✅ I'll try this", key=f"use_{top_rec['id']}"):
                    engine.record_user_feedback(top_rec['id'], 'used')
                    st.success("Great! Remember to rate how it worked for you.")
            
            with col2:
                if st.button("⏭️ Not now", key=f"skip_{top_rec['id']}"):
                    # Don't record as dismissed, just move on
                    st.info("No problem. Check back later for new suggestions.")
            
            with col3:
                if st.button("❌ Not helpful", key=f"dismiss_{top_rec['id']}"):
                    engine.record_user_feedback(top_rec['id'], 'dismissed')
                    st.info("Thanks for the feedback. We'll show you different suggestions.")
            
            # Mark as shown
            engine.mark_recommendation_shown(top_rec['id'], stress_context)
    
    # Show additional recommendations in expandable section
    if len(recommendations) > 1:
        with st.expander("📋 More Options", expanded=False):
            for rec in recommendations[1:]:
                st.markdown(f"**{rec['title']}** - {rec['description']} ({rec['duration']})")
                st.markdown(f"💡 {rec['instruction']}")
                st.markdown("---")

def display_recommendation_analytics():
    """Display analytics about recommendation effectiveness for user insight"""
    engine = SmartRecommendationEngine()
    effectiveness_data = engine.load_effectiveness_data()
    
    if not effectiveness_data.get('usage_counts'):
        st.info("Start using recommendations to see your personal effectiveness data.")
        return
    
    st.subheader("📊 Your Stress Management Analytics")
    
    usage_counts = effectiveness_data.get('usage_counts', {})
    ratings = effectiveness_data.get('technique_ratings', {})
    
    # Show most used techniques
    if usage_counts:
        most_used = max(usage_counts.items(), key=lambda x: x[1])
        st.success(f"🏆 **Most Used**: {most_used[0]} ({most_used[1]} times)")
    
    # Show highest rated techniques
    if ratings:
        highest_rated = max(ratings.items(), key=lambda x: x[1])
        st.success(f"⭐ **Highest Rated**: {highest_rated[0]} ({highest_rated[1]}/5 stars)")
    
    # Personalized insights
    total_uses = sum(usage_counts.values())
    if total_uses >= 10:
        st.info(f"🎯 **Progress**: You've used stress management techniques {total_uses} times. You're building strong self-regulation habits!")
    elif total_uses >= 5:
        st.info(f"📈 **Building Momentum**: {total_uses} technique uses so far. Keep practicing to build automatic responses to stress.")
    