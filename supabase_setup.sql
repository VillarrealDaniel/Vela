-- Fresh Supabase Setup for Teacher Wellness App Analytics
-- Run this script in your Supabase SQL Editor to create clean tables

-- 1. Update users table for enhanced auth with consent tracking
ALTER TABLE users ADD COLUMN IF NOT EXISTS analytics_consent BOOLEAN DEFAULT false;
ALTER TABLE users ADD COLUMN IF NOT EXISTS data_sharing_consent BOOLEAN DEFAULT false;
ALTER TABLE users ADD COLUMN IF NOT EXISTS onboarding_completed BOOLEAN DEFAULT false;
ALTER TABLE users ADD COLUMN IF NOT EXISTS consent_updated_at TIMESTAMPTZ;
ALTER TABLE users ADD COLUMN IF NOT EXISTS registration_source TEXT DEFAULT 'teacher_wellness_app';

-- 2. User activity sessions for analytics
CREATE TABLE IF NOT EXISTS user_sessions (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    session_start TIMESTAMPTZ DEFAULT NOW(),
    session_end TIMESTAMPTZ,
    duration_minutes INTEGER,
    features_used TEXT[],
    stress_level_start FLOAT,
    stress_level_end FLOAT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 3. Stressor tracking for research insights
CREATE TABLE IF NOT EXISTS user_stressors (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    stressor_name TEXT NOT NULL,
    category TEXT NOT NULL,
    frequency INTEGER DEFAULT 1,
    impact_score FLOAT CHECK (impact_score >= 1 AND impact_score <= 10),
    date_identified DATE DEFAULT CURRENT_DATE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, stressor_name, date_identified)
);

-- 4. Self-regulation technique usage analytics
CREATE TABLE IF NOT EXISTS technique_usage (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    technique_name TEXT NOT NULL,
    technique_category TEXT NOT NULL,
    duration_minutes INTEGER,
    effectiveness_rating INTEGER CHECK (effectiveness_rating >= 1 AND effectiveness_rating <= 5),
    stress_before FLOAT,
    stress_after FLOAT,
    time_of_day TIME,
    context TEXT, -- 'classroom', 'home', 'break', etc.
    used_at TIMESTAMPTZ DEFAULT NOW()
);

-- 5. Journal insights (no raw content, just analysis results)
CREATE TABLE IF NOT EXISTS journal_insights (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    entry_date DATE NOT NULL,
    stress_level FLOAT,
    dominant_stressors TEXT[],
    mood_indicators TEXT[],
    growth_areas TEXT[],
    analysis_timestamp TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, entry_date)
);

-- 6. Aggregated analytics for coach dashboard
CREATE TABLE IF NOT EXISTS analytics_summary (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    date_range_start DATE NOT NULL,
    date_range_end DATE NOT NULL,
    total_active_users INTEGER,
    avg_stress_level FLOAT,
    top_stressors JSONB,
    most_effective_techniques JSONB,
    usage_patterns JSONB,
    generated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Enable Row Level Security
ALTER TABLE user_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_stressors ENABLE ROW LEVEL SECURITY;
ALTER TABLE technique_usage ENABLE ROW LEVEL SECURITY;
ALTER TABLE journal_insights ENABLE ROW LEVEL SECURITY;
ALTER TABLE analytics_summary ENABLE ROW LEVEL SECURITY;

-- RLS Policies: Users can only access their own data
CREATE POLICY "Users own sessions" ON user_sessions
    FOR ALL USING (auth.uid() = user_id);

CREATE POLICY "Users own stressors" ON user_stressors
    FOR ALL USING (auth.uid() = user_id);

CREATE POLICY "Users own technique usage" ON technique_usage
    FOR ALL USING (auth.uid() = user_id);

CREATE POLICY "Users own journal insights" ON journal_insights
    FOR ALL USING (auth.uid() = user_id);

-- Analytics summary is read-only for coaches/admins (implement coach role checking later)
CREATE POLICY "Analytics summary read-only" ON analytics_summary
    FOR SELECT USING (true);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_user_sessions_user_id ON user_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_user_sessions_date ON user_sessions(session_start);
CREATE INDEX IF NOT EXISTS idx_user_stressors_user_id ON user_stressors(user_id);
CREATE INDEX IF NOT EXISTS idx_user_stressors_category ON user_stressors(category);
CREATE INDEX IF NOT EXISTS idx_technique_usage_user_id ON technique_usage(user_id);
CREATE INDEX IF NOT EXISTS idx_technique_usage_technique ON technique_usage(technique_name);
CREATE INDEX IF NOT EXISTS idx_journal_insights_user_id ON journal_insights(user_id);
CREATE INDEX IF NOT EXISTS idx_journal_insights_date ON journal_insights(entry_date);