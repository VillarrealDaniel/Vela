"""
Database Setup Script for Supabase
Run this to create the database tables and policies
"""

import os
from supabase_client import get_supabase_manager

def setup_database():
    """Setup the Supabase database with tables and policies"""
    supabase_manager = get_supabase_manager()
    
    if not supabase_manager.is_available():
        print("❌ Supabase not configured. Please check SUPABASE_URL and SUPABASE_ANON_KEY environment variables.")
        return False
    
    print("🚀 Setting up Supabase database...")
    
    # Setup database schema
    success, message = supabase_manager.setup_database_schema()
    
    if success:
        print(f"✅ {message}")
        print("\n📋 Database setup complete! Tables created:")
        print("  - users")
        print("  - stress_readings")
        print("  - journal_entries") 
        print("  - recommendations")
        print("  - calendar_events")
        print("  - coach_assignments")
        print("\n🔒 Row-level security policies applied for user data isolation")
        return True
    else:
        print(f"❌ {message}")
        return False

if __name__ == "__main__":
    setup_database()