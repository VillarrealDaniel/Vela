"""
Sync Manager for Teacher Stress Monitor
Handles bidirectional sync between local JSON files and Supabase
Provides offline functionality with cloud backup
"""

import streamlit as st
import json
import os
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any
from supabase_client import get_supabase_manager
from auth_manager import get_auth_manager
import logging

logger = logging.getLogger(__name__)

class SyncManager:
    def __init__(self):
        self.supabase = get_supabase_manager()
        self.auth = get_auth_manager()
        
    def sync_all_data(self) -> Dict[str, Any]:
        """Sync all user data bidirectionally between local and cloud"""
        if not self.auth.is_authenticated() or not self.supabase.is_available():
            return {"status": "offline", "message": "Working in offline mode"}
        
        results = {
            "stress_readings": self.sync_stress_data(),
            "journal_entries": self.sync_journal_data(),
            "sync_timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        return results
    
    def sync_stress_data(self) -> Dict[str, Any]:
        """Sync stress readings between local and Supabase"""
        try:
            # Load local stress history
            local_stress = self.load_local_stress_history()
            
            # Upload to Supabase
            if local_stress:
                success, message = self.supabase.sync_stress_readings(local_stress)
                if not success:
                    return {"status": "error", "message": message}
            
            # Download from Supabase
            cloud_stress = self.supabase.get_stress_readings(days=90)
            
            # Merge and save locally
            merged_stress = self.merge_stress_data(local_stress, cloud_stress)
            self.save_local_stress_history(merged_stress)
            
            return {
                "status": "success",
                "local_count": len(local_stress),
                "cloud_count": len(cloud_stress),
                "merged_count": len(merged_stress)
            }
            
        except Exception as e:
            logger.error(f"Stress data sync error: {e}")
            return {"status": "error", "message": str(e)}
    
    def sync_journal_data(self) -> Dict[str, Any]:
        """Sync journal entries between local and Supabase"""
        try:
            # Load local journal entries
            local_journals = self.load_local_journal_entries()
            
            # Upload to Supabase
            if local_journals:
                success, message = self.supabase.sync_journal_entries(local_journals)
                if not success:
                    return {"status": "error", "message": message}
            
            # Download from Supabase
            cloud_journals = self.supabase.get_journal_entries(days=90)
            
            # Merge and save locally
            merged_journals = self.merge_journal_data(local_journals, cloud_journals)
            self.save_local_journal_entries(merged_journals)
            
            return {
                "status": "success",
                "local_count": len(local_journals),
                "cloud_count": len(cloud_journals),
                "merged_count": len(merged_journals)
            }
            
        except Exception as e:
            logger.error(f"Journal data sync error: {e}")
            return {"status": "error", "message": str(e)}
    
    def load_local_stress_history(self) -> List[Dict[str, Any]]:
        """Load stress history from session state or file"""
        # Try session state first
        if hasattr(st.session_state, 'stress_history') and st.session_state.stress_history:
            return st.session_state.stress_history
        
        # Try loading from file (legacy support)
        stress_file = "stress_history.json"
        if os.path.exists(stress_file):
            try:
                with open(stress_file, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        
        return []
    
    def save_local_stress_history(self, stress_data: List[Dict[str, Any]]):
        """Save stress history to session state"""
        st.session_state.stress_history = stress_data
    
    def load_local_journal_entries(self) -> List[Dict[str, Any]]:
        """Load journal entries from file"""
        journal_file = "journal_entries.json"
        if os.path.exists(journal_file):
            try:
                with open(journal_file, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        return []
    
    def save_local_journal_entries(self, journal_data: List[Dict[str, Any]]):
        """Save journal entries to file"""
        journal_file = "journal_entries.json"
        try:
            with open(journal_file, 'w') as f:
                json.dump(journal_data, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Failed to save journal entries: {e}")
    
    def merge_stress_data(self, local_data: List[Dict], cloud_data: List[Dict]) -> List[Dict]:
        """Merge local and cloud stress data, removing duplicates"""
        merged = []
        seen_timestamps = set()
        
        # Add cloud data first (authoritative)
        for item in cloud_data:
            timestamp = item.get('timestamp', '')
            if timestamp not in seen_timestamps:
                merged.append(item)
                seen_timestamps.add(timestamp)
        
        # Add local data that's not in cloud
        for item in local_data:
            timestamp = item.get('timestamp', '')
            if timestamp not in seen_timestamps:
                merged.append(item)
                seen_timestamps.add(timestamp)
        
        # Sort by timestamp
        merged.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        return merged
    
    def merge_journal_data(self, local_data: List[Dict], cloud_data: List[Dict]) -> List[Dict]:
        """Merge local and cloud journal data, removing duplicates"""
        merged = []
        seen_timestamps = set()
        
        # Add cloud data first (authoritative)
        for item in cloud_data:
            timestamp = item.get('timestamp', '')
            if timestamp not in seen_timestamps:
                merged.append(item)
                seen_timestamps.add(timestamp)
        
        # Add local data that's not in cloud
        for item in local_data:
            timestamp = item.get('timestamp', '')
            if timestamp not in seen_timestamps:
                merged.append(item)
                seen_timestamps.add(timestamp)
        
        # Sort by timestamp
        merged.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        return merged
    
    def auto_sync_in_background(self):
        """Perform automatic background sync if enabled"""
        if not self.auth.is_authenticated() or not self.supabase.is_available():
            return
        
        # Check if auto-sync is enabled in user preferences
        try:
            from app import load_user_preferences
            prefs = load_user_preferences()
            if not prefs.get('auto_sync_enabled', True):
                return
        except Exception:
            pass
        
        # Perform sync
        try:
            self.sync_all_data()
        except Exception as e:
            logger.error(f"Background sync failed: {e}")
    
    def display_sync_status(self):
        """Display sync status in sidebar or main interface"""
        if not self.auth.is_authenticated():
            return
        
        if self.supabase.is_available():
            col1, col2 = st.columns([3, 1])
            with col1:
                st.success("🔄 Cloud sync enabled")
            with col2:
                if st.button("Sync Now", key="manual_sync"):
                    with st.spinner("Syncing data..."):
                        results = self.sync_all_data()
                        if results.get("status") == "success":
                            st.success("Data synced successfully!")
                        else:
                            st.error("Sync failed")
        else:
            st.info("💾 Working offline - data saved locally")


# Global instance
sync_manager = SyncManager()

def get_sync_manager() -> SyncManager:
    """Get the global sync manager instance"""
    return sync_manager