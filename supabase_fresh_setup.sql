-- Fresh Supabase Setup for Teacher Stress Monitor
-- Run this script in your new Supabase project's SQL Editor

-- Enable UUID extension for auto-generated IDs
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users table with analytics consent tracking
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    school TEXT,
    grade_level TEXT,
    role TEXT DEFAULT 'teacher' CHECK (role IN ('teacher', 'coach', 'administrator')),
    analytics_consent BOOLEAN DEFAULT false,
    data_sharing_consent BOOLEAN DEFAULT false,
    onboarding_completed BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Stress readings table
CREATE TABLE IF NOT EXISTS stress_readings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    stress_level DECIMAL(3,1) NOT NULL CHECK (stress_level >= 1 AND stress_level <= 10),
    heart_rate INTEGER,
    hrv DECIMAL(5,2),
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    source TEXT DEFAULT 'manual' CHECK (source IN ('manual', 'oura', 'apple_watch', 'fitbit', 'whoop')),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Journal entries table
CREATE TABLE IF NOT EXISTS journal_entries (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    stress_level DECIMAL(3,1) CHECK (stress_level >= 1 AND stress_level <= 10),
    ai_analysis JSONB,
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Self-regulation technique usage tracking
CREATE TABLE IF NOT EXISTS technique_usage (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    technique_name TEXT NOT NULL,
    technique_category TEXT NOT NULL,
    duration_seconds INTEGER,
    effectiveness_rating INTEGER CHECK (effectiveness_rating >= 1 AND effectiveness_rating <= 5),
    stress_before DECIMAL(3,1),
    stress_after DECIMAL(3,1),
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Stressor insights for research and pattern analysis
CREATE TABLE IF NOT EXISTS stressor_insights (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    entry_date DATE NOT NULL,
    stress_level DECIMAL(3,1),
    identified_stressors JSONB DEFAULT '[]'::jsonb,
    mood_indicators JSONB DEFAULT '[]'::jsonb,
    growth_areas JSONB DEFAULT '[]'::jsonb,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- User session analytics
CREATE TABLE IF NOT EXISTS user_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    session_start TIMESTAMPTZ NOT NULL,
    session_end TIMESTAMPTZ,
    features_used JSONB DEFAULT '[]'::jsonb,
    stress_level_start DECIMAL(3,1),
    stress_level_end DECIMAL(3,1),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Row Level Security (RLS) policies
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE stress_readings ENABLE ROW LEVEL SECURITY;
ALTER TABLE journal_entries ENABLE ROW LEVEL SECURITY;
ALTER TABLE technique_usage ENABLE ROW LEVEL SECURITY;
ALTER TABLE stressor_insights ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_sessions ENABLE ROW LEVEL SECURITY;

-- Users can view and edit their own data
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

CREATE POLICY "Users can update own journal entries" ON journal_entries
    FOR UPDATE USING (auth.uid() = user_id);

-- Technique usage policies
CREATE POLICY "Users can view own technique usage" ON technique_usage
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own technique usage" ON technique_usage
    FOR INSERT WITH CHECK (auth.uid() = user_id);

-- Stressor insights policies (for consented users only - enforced in app logic)
CREATE POLICY "Users can view own stressor insights" ON stressor_insights
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own stressor insights" ON stressor_insights
    FOR INSERT WITH CHECK (auth.uid() = user_id);

-- Session analytics policies (for consented users only - enforced in app logic)
CREATE POLICY "Users can view own sessions" ON user_sessions
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own sessions" ON user_sessions
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own sessions" ON user_sessions
    FOR UPDATE USING (auth.uid() = user_id);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_stress_readings_user_timestamp ON stress_readings(user_id, timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_journal_entries_user_timestamp ON journal_entries(user_id, timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_technique_usage_user_timestamp ON technique_usage(user_id, timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_stressor_insights_user_date ON stressor_insights(user_id, entry_date DESC);
CREATE INDEX IF NOT EXISTS idx_user_sessions_user_start ON user_sessions(user_id, session_start DESC);

-- Enable realtime subscriptions for live data sync
ALTER PUBLICATION supabase_realtime ADD TABLE users;
ALTER PUBLICATION supabase_realtime ADD TABLE stress_readings;
ALTER PUBLICATION supabase_realtime ADD TABLE journal_entries;
ALTER PUBLICATION supabase_realtime ADD TABLE technique_usage;

-- Create a function to automatically update the updated_at column
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger for users table
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Success message
SELECT 'Teacher Stress Monitor database schema created successfully! 🎉' as status;