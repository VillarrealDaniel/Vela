"""
Database Setup Script for Supabase
Run this to create the database tables and policies
"""

import os
from supabase_client import get_supabase_manager

def setup_database():
    """Check Supabase database connection and table status"""
    supabase_manager = get_supabase_manager()
    
    if not supabase_manager.is_available():
        print("❌ Supabase not configured. Please check SUPABASE_URL and SUPABASE_ANON_KEY environment variables.")
        return False
    
    print("🔍 Checking Supabase database connection...")
    
    # Verify tables exist
    success, message = supabase_manager.verify_tables_exist()
    
    if success:
        print(f"✅ {message}")
        print("\n📋 Database ready! All required tables are accessible:")
        print("  - users")
        print("  - stress_readings") 
        print("  - journal_entries")
        print("  - recommendations")
        print("  - calendar_events")
        print("  - coach_assignments")
        return True
    else:
        print(f"⚠️ {message}")
        print("\n📝 To create the missing tables, run this SQL in your Supabase dashboard:")
        print_table_creation_sql()
        return False

def print_table_creation_sql():
    """Print the SQL commands to create required tables"""
    sql = '''
-- Users table
CREATE TABLE IF NOT EXISTS users (
  id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
  email text NOT NULL UNIQUE,
  name text,
  school text,
  grade_level text,
  role text DEFAULT 'teacher',
  created_at timestamp DEFAULT now()
);

-- Stress Readings table
CREATE TABLE IF NOT EXISTS stress_readings (
  id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id uuid REFERENCES users(id) ON DELETE CASCADE,
  stress_level int,
  heart_rate int,
  hrv int,
  timestamp timestamptz DEFAULT now(),
  source text
);

-- Journal Entries table
CREATE TABLE IF NOT EXISTS journal_entries (
  id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id uuid REFERENCES users(id) ON DELETE CASCADE,
  content text,
  stress_level int,
  ai_analysis jsonb,
  timestamp timestamptz DEFAULT now()
);

-- Recommendations table
CREATE TABLE IF NOT EXISTS recommendations (
  id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id uuid REFERENCES users(id) ON DELETE CASCADE,
  technique_id text,
  effectiveness_rating int,
  used_at timestamp
);

-- Calendar Events table
CREATE TABLE IF NOT EXISTS calendar_events (
  id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id uuid REFERENCES users(id) ON DELETE CASCADE,
  title text,
  start_time timestamptz,
  end_time timestamptz,
  category text,
  source text
);

-- Coach Assignments table
CREATE TABLE IF NOT EXISTS coach_assignments (
  coach_id uuid REFERENCES users(id) ON DELETE CASCADE,
  teacher_id uuid REFERENCES users(id) ON DELETE CASCADE,
  permissions text,
  created_at timestamp DEFAULT now(),
  PRIMARY KEY (coach_id, teacher_id)
);

-- Enable Row Level Security
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE stress_readings ENABLE ROW LEVEL SECURITY;
ALTER TABLE journal_entries ENABLE ROW LEVEL SECURITY;
ALTER TABLE recommendations ENABLE ROW LEVEL SECURITY;
ALTER TABLE calendar_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE coach_assignments ENABLE ROW LEVEL SECURITY;

-- Users can only see their own data
CREATE POLICY "Users can view own profile" ON users
  FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Users can update own profile" ON users
  FOR UPDATE USING (auth.uid() = id);

-- Stress readings policies
CREATE POLICY "Users can view own stress readings" ON stress_readings
  FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own stress readings" ON stress_readings
  FOR INSERT WITH CHECK (auth.uid() = user_id);

-- Journal entries policies  
CREATE POLICY "Users can view own journal entries" ON journal_entries
  FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own journal entries" ON journal_entries
  FOR INSERT WITH CHECK (auth.uid() = user_id);
'''
    print(sql)

if __name__ == "__main__":
    setup_database()