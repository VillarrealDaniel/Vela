-- =====================================================
-- TEACHER WELLNESS APP - FIXED SUPABASE SCHEMA
-- =====================================================
-- Fixed version without problematic CHECK constraints

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- =====================================================
-- 1. USERS TABLE (Core Authentication & Profile)
-- =====================================================
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    school TEXT,
    grade_level TEXT CHECK (grade_level IN ('K-2', '3-5', '6-8', '9-12', 'Special Education', 'Administration', 'Other')),
    role TEXT DEFAULT 'teacher' CHECK (role IN ('teacher', 'coach', 'administrator')),
    analytics_consent BOOLEAN DEFAULT true,
    data_sharing_consent BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- =====================================================
-- 2. STRESS READINGS (Biometric Data)
-- =====================================================
CREATE TABLE stress_readings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    stress_level INTEGER NOT NULL CHECK (stress_level >= 1 AND stress_level <= 10),
    heart_rate INTEGER,
    source TEXT DEFAULT 'manual' CHECK (source IN ('manual', 'fitbit', 'apple_watch', 'garmin', 'polar')),
    recorded_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_stress_readings_user_time ON stress_readings(user_id, recorded_at DESC);

-- =====================================================
-- 3. JOURNAL ENTRIES (Daily & Weekly Reflections)
-- =====================================================
CREATE TABLE journal_entries (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    entry_type TEXT DEFAULT 'daily' CHECK (entry_type IN ('daily', 'weekly_reflection')),
    journal_text TEXT NOT NULL,
    stress_level INTEGER CHECK (stress_level >= 1 AND stress_level <= 10),
    peak_stress INTEGER CHECK (peak_stress >= 1 AND peak_stress <= 10),
    stress_variation INTEGER CHECK (stress_variation >= 1 AND stress_variation <= 10),
    stressors TEXT,
    strategies_used JSONB DEFAULT '[]'::jsonb,
    strategies_effectiveness INTEGER CHECK (strategies_effectiveness >= 1 AND strategies_effectiveness <= 10),
    strategy_ratings JSONB DEFAULT '{}'::jsonb,
    selected_prompts JSONB DEFAULT '[]'::jsonb,
    week_start DATE,
    week_end DATE,
    recorded_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_journal_entries_user_time ON journal_entries(user_id, recorded_at DESC);
CREATE INDEX idx_journal_entries_type ON journal_entries(user_id, entry_type);

-- =====================================================
-- 4. TECHNIQUE USAGE (Self-Regulation Tracking)
-- =====================================================
CREATE TABLE technique_usage (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    technique_name TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ('breathing', 'mindfulness', 'physical', 'cognitive', 'sensory', 'social')),
    duration_seconds INTEGER,
    effectiveness_rating INTEGER CHECK (effectiveness_rating >= 1 AND effectiveness_rating <= 10),
    stress_before INTEGER CHECK (stress_before >= 1 AND stress_before <= 10),
    stress_after INTEGER CHECK (stress_after >= 1 AND stress_after <= 10),
    notes TEXT,
    used_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_technique_usage_user_time ON technique_usage(user_id, used_at DESC);
CREATE INDEX idx_technique_usage_technique ON technique_usage(user_id, technique_name);

-- =====================================================
-- 5. USER STRESSORS (Identified Stress Triggers)
-- =====================================================
CREATE TABLE user_stressors (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    stressor_name TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ('student_related', 'colleague_related', 'administration', 'personal', 'workload', 'other')),
    frequency INTEGER DEFAULT 1 CHECK (frequency >= 1),
    impact_level INTEGER NOT NULL CHECK (impact_level >= 1 AND impact_level <= 10),
    first_identified TIMESTAMPTZ DEFAULT NOW(),
    last_encountered TIMESTAMPTZ DEFAULT NOW(),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE UNIQUE INDEX idx_user_stressors_unique ON user_stressors(user_id, LOWER(stressor_name));

-- =====================================================
-- 6. JOURNAL INSIGHTS (AI Analysis Results)
-- =====================================================
CREATE TABLE journal_insights (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    journal_entry_id UUID REFERENCES journal_entries(id) ON DELETE CASCADE,
    entry_date DATE NOT NULL,
    stress_level INTEGER CHECK (stress_level >= 1 AND stress_level <= 10),
    stressors JSONB DEFAULT '[]'::jsonb,
    mood_indicators JSONB DEFAULT '[]'::jsonb,
    growth_areas JSONB DEFAULT '[]'::jsonb,
    recommendations JSONB DEFAULT '[]'::jsonb,
    confidence_score DECIMAL(3,2) CHECK (confidence_score >= 0 AND confidence_score <= 1),
    analyzed_at TIMESTAMPTZ DEFAULT NOW(),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_journal_insights_user_date ON journal_insights(user_id, entry_date DESC);

-- =====================================================
-- 7. USER SESSIONS (Analytics & Usage Tracking)
-- =====================================================
CREATE TABLE user_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    session_start TIMESTAMPTZ NOT NULL,
    session_end TIMESTAMPTZ,
    duration_seconds INTEGER,
    features_used JSONB DEFAULT '[]'::jsonb,
    pages_visited JSONB DEFAULT '[]'::jsonb,
    stress_readings_count INTEGER DEFAULT 0,
    techniques_used_count INTEGER DEFAULT 0,
    journal_entries_count INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_user_sessions_user_time ON user_sessions(user_id, session_start DESC);

-- =====================================================
-- 8. RECOMMENDATIONS (Future Feature)
-- =====================================================
CREATE TABLE recommendations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    recommendation_type TEXT NOT NULL CHECK (recommendation_type IN ('technique', 'journal_prompt', 'resource', 'break_reminder')),
    title TEXT NOT NULL,
    description TEXT,
    priority INTEGER DEFAULT 1 CHECK (priority >= 1 AND priority <= 5),
    is_dismissed BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    expires_at TIMESTAMPTZ
);

-- =====================================================
-- 9. CALENDAR EVENTS (Future Feature)
-- =====================================================
CREATE TABLE calendar_events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    description TEXT,
    event_type TEXT DEFAULT 'reminder' CHECK (event_type IN ('reminder', 'break', 'reflection', 'technique')),
    start_time TIMESTAMPTZ NOT NULL,
    end_time TIMESTAMPTZ,
    is_recurring BOOLEAN DEFAULT false,
    recurrence_pattern TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- =====================================================
-- 10. COACH ASSIGNMENTS (Simplified - No Subquery Check)
-- =====================================================
CREATE TABLE coach_assignments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    coach_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    teacher_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    assigned_at TIMESTAMPTZ DEFAULT NOW(),
    is_active BOOLEAN DEFAULT true,
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    
    -- Prevent self-assignment
    CONSTRAINT check_no_self_assignment CHECK (coach_id != teacher_id)
);

-- Unique constraint to prevent duplicate assignments
CREATE UNIQUE INDEX idx_coach_assignments_unique ON coach_assignments(coach_id, teacher_id) 
WHERE is_active = true;

-- =====================================================
-- ROW LEVEL SECURITY (RLS) POLICIES
-- =====================================================

-- Enable RLS on all tables
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE stress_readings ENABLE ROW LEVEL SECURITY;
ALTER TABLE journal_entries ENABLE ROW LEVEL SECURITY;
ALTER TABLE technique_usage ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_stressors ENABLE ROW LEVEL SECURITY;
ALTER TABLE journal_insights ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE recommendations ENABLE ROW LEVEL SECURITY;
ALTER TABLE calendar_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE coach_assignments ENABLE ROW LEVEL SECURITY;

-- Users can manage their own profile
CREATE POLICY "Users can view own profile" ON users
    FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Users can update own profile" ON users
    FOR UPDATE USING (auth.uid() = id);

-- Users own their data
CREATE POLICY "Users can manage own stress readings" ON stress_readings
    FOR ALL USING (auth.uid() = user_id);

CREATE POLICY "Users can manage own journal entries" ON journal_entries
    FOR ALL USING (auth.uid() = user_id);

CREATE POLICY "Users can manage own technique usage" ON technique_usage
    FOR ALL USING (auth.uid() = user_id);

CREATE POLICY "Users can manage own stressors" ON user_stressors
    FOR ALL USING (auth.uid() = user_id);

CREATE POLICY "Users can view own insights" ON journal_insights
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "System can create insights" ON journal_insights
    FOR INSERT WITH CHECK (true);

CREATE POLICY "Users can manage own sessions" ON user_sessions
    FOR ALL USING (auth.uid() = user_id);

CREATE POLICY "Users can view own recommendations" ON recommendations
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can dismiss own recommendations" ON recommendations
    FOR UPDATE USING (auth.uid() = user_id);

CREATE POLICY "Users can manage own calendar events" ON calendar_events
    FOR ALL USING (auth.uid() = user_id);

CREATE POLICY "Users can view assignments where they are coach or teacher" ON coach_assignments
    FOR SELECT USING (auth.uid() = coach_id OR auth.uid() = teacher_id);

CREATE POLICY "Users can create coach assignments" ON coach_assignments
    FOR INSERT WITH CHECK (auth.uid() = coach_id);

-- =====================================================
-- FUNCTIONS & TRIGGERS
-- =====================================================

-- Function to update the updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Add updated_at trigger to users table
CREATE TRIGGER update_users_updated_at 
    BEFORE UPDATE ON users 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- =====================================================
-- INDEXES FOR PERFORMANCE
-- =====================================================

CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_school ON users(school);
CREATE INDEX idx_stress_readings_level ON stress_readings(stress_level);
CREATE INDEX idx_journal_entries_stress ON journal_entries(stress_level);
CREATE INDEX idx_technique_effectiveness ON technique_usage(effectiveness_rating);
CREATE INDEX idx_stressors_impact ON user_stressors(impact_level);

-- =====================================================
-- VIEWS FOR COMMON QUERIES
-- =====================================================

-- View for user dashboard data
CREATE OR REPLACE VIEW user_dashboard_summary AS
SELECT 
    u.id,
    u.name,
    u.school,
    u.role,
    (SELECT AVG(stress_level) FROM stress_readings sr WHERE sr.user_id = u.id AND sr.recorded_at >= NOW() - INTERVAL '7 days') as avg_stress_7_days,
    (SELECT COUNT(*) FROM journal_entries je WHERE je.user_id = u.id AND je.recorded_at >= NOW() - INTERVAL '7 days') as journal_entries_7_days,
    (SELECT COUNT(*) FROM technique_usage tu WHERE tu.user_id = u.id AND tu.used_at >= NOW() - INTERVAL '7 days') as techniques_used_7_days,
    (SELECT COUNT(DISTINCT technique_name) FROM technique_usage tu WHERE tu.user_id = u.id) as unique_techniques_tried
FROM users u;

-- Success message
SELECT 'Fixed Teacher Stress Monitor database schema created successfully!' as status;