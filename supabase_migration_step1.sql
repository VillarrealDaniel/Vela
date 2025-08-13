-- =====================================================
-- STEP 1: CREATE NEW PROFILES-BASED SCHEMA
-- =====================================================
-- This creates the new schema alongside your existing tables

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- =====================================================
-- 1. CREATE PROFILES TABLE (LINKED TO AUTH.USERS)
-- =====================================================
CREATE TABLE profiles (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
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
-- 2. CREATE NEW DATA TABLES WITH PROFILES REFERENCES
-- =====================================================

-- New stress readings table
CREATE TABLE stress_readings_new (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    stress_level INTEGER NOT NULL CHECK (stress_level >= 1 AND stress_level <= 10),
    heart_rate INTEGER,
    source TEXT DEFAULT 'manual' CHECK (source IN ('manual', 'fitbit', 'apple_watch', 'garmin', 'polar')),
    recorded_at TIMESTAMPTZ NOT NULL,
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- New journal entries table
CREATE TABLE journal_entries_new (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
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
    ai_analysis JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- New technique usage table
CREATE TABLE technique_usage_new (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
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

-- =====================================================
-- 3. CREATE INDEXES FOR NEW TABLES
-- =====================================================
CREATE INDEX idx_profiles_email ON profiles(email);
CREATE INDEX idx_profiles_role ON profiles(role);
CREATE INDEX idx_profiles_school ON profiles(school);

CREATE INDEX idx_stress_readings_new_user_time ON stress_readings_new(user_id, recorded_at DESC);
CREATE INDEX idx_stress_readings_new_timestamp ON stress_readings_new(user_id, timestamp DESC);
CREATE INDEX idx_stress_readings_new_level ON stress_readings_new(stress_level);

CREATE INDEX idx_journal_entries_new_user_time ON journal_entries_new(user_id, recorded_at DESC);
CREATE INDEX idx_journal_entries_new_type ON journal_entries_new(user_id, entry_type);
CREATE INDEX idx_journal_entries_new_stress ON journal_entries_new(stress_level);
CREATE INDEX idx_journal_entries_new_ai_analysis ON journal_entries_new USING GIN(ai_analysis);

CREATE INDEX idx_technique_usage_new_user_time ON technique_usage_new(user_id, used_at DESC);
CREATE INDEX idx_technique_usage_new_technique ON technique_usage_new(user_id, technique_name);
CREATE INDEX idx_technique_usage_new_effectiveness ON technique_usage_new(effectiveness_rating);

-- =====================================================
-- 4. ENABLE RLS ON NEW TABLES
-- =====================================================
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE stress_readings_new ENABLE ROW LEVEL SECURITY;
ALTER TABLE journal_entries_new ENABLE ROW LEVEL SECURITY;
ALTER TABLE technique_usage_new ENABLE ROW LEVEL SECURITY;

-- =====================================================
-- 5. CREATE SECURE RLS POLICIES
-- =====================================================

-- Profiles policies
CREATE POLICY "Users can view own profile" ON profiles
    FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Users can update own profile" ON profiles
    FOR UPDATE USING (auth.uid() = id);

CREATE POLICY "Users can insert own profile" ON profiles
    FOR INSERT WITH CHECK (auth.uid() = id);

-- Stress readings policies
CREATE POLICY "Users can view own stress readings" ON stress_readings_new
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own stress readings" ON stress_readings_new
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own stress readings" ON stress_readings_new
    FOR UPDATE USING (auth.uid() = user_id);

CREATE POLICY "Users can delete own stress readings" ON stress_readings_new
    FOR DELETE USING (auth.uid() = user_id);

-- Journal entries policies
CREATE POLICY "Users can view own journal entries" ON journal_entries_new
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own journal entries" ON journal_entries_new
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own journal entries" ON journal_entries_new
    FOR UPDATE USING (auth.uid() = user_id);

CREATE POLICY "Users can delete own journal entries" ON journal_entries_new
    FOR DELETE USING (auth.uid() = user_id);

-- Technique usage policies
CREATE POLICY "Users can view own technique usage" ON technique_usage_new
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own technique usage" ON technique_usage_new
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own technique usage" ON technique_usage_new
    FOR UPDATE USING (auth.uid() = user_id);

CREATE POLICY "Users can delete own technique usage" ON technique_usage_new
    FOR DELETE USING (auth.uid() = user_id);

-- =====================================================
-- 6. CREATE SECURE DASHBOARD FUNCTION
-- =====================================================
CREATE OR REPLACE FUNCTION get_user_dashboard_summary_new(user_uuid UUID)
RETURNS TABLE (
    id UUID,
    name TEXT,
    school TEXT,
    role TEXT,
    avg_stress_7_days NUMERIC,
    journal_entries_7_days BIGINT,
    techniques_used_7_days BIGINT,
    unique_techniques_tried BIGINT
)
SECURITY INVOKER
LANGUAGE plpgsql
AS $$
BEGIN
    -- Ensure the user can only access their own data
    IF auth.uid() != user_uuid THEN
        RAISE EXCEPTION 'Access denied: Users can only access their own dashboard data';
    END IF;
    
    RETURN QUERY
    SELECT 
        p.id,
        p.name,
        p.school,
        p.role,
        COALESCE((SELECT AVG(stress_level)::NUMERIC FROM stress_readings_new sr 
                  WHERE sr.user_id = p.id AND sr.recorded_at >= NOW() - INTERVAL '7 days'), 0) as avg_stress_7_days,
        COALESCE((SELECT COUNT(*) FROM journal_entries_new je 
                  WHERE je.user_id = p.id AND je.recorded_at >= NOW() - INTERVAL '7 days'), 0) as journal_entries_7_days,
        COALESCE((SELECT COUNT(*) FROM technique_usage_new tu 
                  WHERE tu.user_id = p.id AND tu.used_at >= NOW() - INTERVAL '7 days'), 0) as techniques_used_7_days,
        COALESCE((SELECT COUNT(DISTINCT technique_name) FROM technique_usage_new tu 
                  WHERE tu.user_id = p.id), 0) as unique_techniques_tried
    FROM profiles p
    WHERE p.id = user_uuid;
END;
$$;

-- =====================================================
-- 7. CREATE PROFILE TRIGGER FOR NEW AUTH USERS
-- =====================================================
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO public.profiles (id, email, name)
    VALUES (NEW.id, NEW.email, COALESCE(NEW.raw_user_meta_data->>'name', NEW.email));
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Trigger to automatically create profile when user signs up
CREATE OR REPLACE TRIGGER on_auth_user_created
    AFTER INSERT ON auth.users
    FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();

-- Success message
SELECT 'Step 1 Complete: New profiles-based schema created successfully!' as status,
       'Next: Run data migration script' as next_step;