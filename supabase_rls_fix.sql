-- =====================================================
-- TEACHER STRESS MONITOR - RLS SECURITY FIXES
-- =====================================================
-- This script fixes Row Level Security issues identified by Supabase

-- =====================================================
-- 1. DROP PROBLEMATIC SECURITY DEFINER VIEW
-- =====================================================

-- Remove the user_dashboard_summary view that has SECURITY DEFINER issues
DROP VIEW IF EXISTS user_dashboard_summary;

-- =====================================================
-- 2. ADD MISSING COLUMNS TO EXISTING TABLES
-- =====================================================

-- Add missing columns that the app expects
ALTER TABLE stress_readings 
ADD COLUMN IF NOT EXISTS timestamp TIMESTAMPTZ DEFAULT NOW();

ALTER TABLE journal_entries 
ADD COLUMN IF NOT EXISTS ai_analysis JSONB DEFAULT '{}'::jsonb;

-- Update existing data to have proper timestamps if missing
UPDATE stress_readings 
SET timestamp = recorded_at 
WHERE timestamp IS NULL;

-- =====================================================
-- 3. IMPROVE RLS POLICIES
-- =====================================================

-- Drop and recreate more restrictive RLS policies

-- Users table - more restrictive
DROP POLICY IF EXISTS "Users can view own profile" ON users;
DROP POLICY IF EXISTS "Users can update own profile" ON users;

CREATE POLICY "Users can view own profile" ON users
    FOR SELECT USING (auth.uid()::text = id::text);

CREATE POLICY "Users can update own profile" ON users
    FOR UPDATE USING (auth.uid()::text = id::text);

CREATE POLICY "Users can insert own profile" ON users
    FOR INSERT WITH CHECK (auth.uid()::text = id::text);

-- Stress readings - stricter policies
DROP POLICY IF EXISTS "Users can manage own stress readings" ON stress_readings;

CREATE POLICY "Users can view own stress readings" ON stress_readings
    FOR SELECT USING (auth.uid()::text = user_id::text);

CREATE POLICY "Users can insert own stress readings" ON stress_readings
    FOR INSERT WITH CHECK (auth.uid()::text = user_id::text);

CREATE POLICY "Users can update own stress readings" ON stress_readings
    FOR UPDATE USING (auth.uid()::text = user_id::text);

CREATE POLICY "Users can delete own stress readings" ON stress_readings
    FOR DELETE USING (auth.uid()::text = user_id::text);

-- Journal entries - stricter policies
DROP POLICY IF EXISTS "Users can manage own journal entries" ON journal_entries;

CREATE POLICY "Users can view own journal entries" ON journal_entries
    FOR SELECT USING (auth.uid()::text = user_id::text);

CREATE POLICY "Users can insert own journal entries" ON journal_entries
    FOR INSERT WITH CHECK (auth.uid()::text = user_id::text);

CREATE POLICY "Users can update own journal entries" ON journal_entries
    FOR UPDATE USING (auth.uid()::text = user_id::text);

CREATE POLICY "Users can delete own journal entries" ON journal_entries
    FOR DELETE USING (auth.uid()::text = user_id::text);

-- Technique usage - stricter policies
DROP POLICY IF EXISTS "Users can manage own technique usage" ON technique_usage;

CREATE POLICY "Users can view own technique usage" ON technique_usage
    FOR SELECT USING (auth.uid()::text = user_id::text);

CREATE POLICY "Users can insert own technique usage" ON technique_usage
    FOR INSERT WITH CHECK (auth.uid()::text = user_id::text);

CREATE POLICY "Users can update own technique usage" ON technique_usage
    FOR UPDATE USING (auth.uid()::text = user_id::text);

CREATE POLICY "Users can delete own technique usage" ON technique_usage
    FOR DELETE USING (auth.uid()::text = user_id::text);

-- User stressors - stricter policies
DROP POLICY IF EXISTS "Users can manage own stressors" ON user_stressors;

CREATE POLICY "Users can view own stressors" ON user_stressors
    FOR SELECT USING (auth.uid()::text = user_id::text);

CREATE POLICY "Users can insert own stressors" ON user_stressors
    FOR INSERT WITH CHECK (auth.uid()::text = user_id::text);

CREATE POLICY "Users can update own stressors" ON user_stressors
    FOR UPDATE USING (auth.uid()::text = user_id::text);

CREATE POLICY "Users can delete own stressors" ON user_stressors
    FOR DELETE USING (auth.uid()::text = user_id::text);

-- Journal insights - stricter policies
DROP POLICY IF EXISTS "Users can view own insights" ON journal_insights;
DROP POLICY IF EXISTS "System can create insights" ON journal_insights;

CREATE POLICY "Users can view own insights" ON journal_insights
    FOR SELECT USING (auth.uid()::text = user_id::text);

CREATE POLICY "Users can insert own insights" ON journal_insights
    FOR INSERT WITH CHECK (auth.uid()::text = user_id::text);

-- User sessions - stricter policies
DROP POLICY IF EXISTS "Users can manage own sessions" ON user_sessions;

CREATE POLICY "Users can view own sessions" ON user_sessions
    FOR SELECT USING (auth.uid()::text = user_id::text);

CREATE POLICY "Users can insert own sessions" ON user_sessions
    FOR INSERT WITH CHECK (auth.uid()::text = user_id::text);

CREATE POLICY "Users can update own sessions" ON user_sessions
    FOR UPDATE USING (auth.uid()::text = user_id::text);

-- Recommendations - stricter policies
DROP POLICY IF EXISTS "Users can view own recommendations" ON recommendations;
DROP POLICY IF EXISTS "Users can dismiss own recommendations" ON recommendations;

CREATE POLICY "Users can view own recommendations" ON recommendations
    FOR SELECT USING (auth.uid()::text = user_id::text);

CREATE POLICY "Users can update own recommendations" ON recommendations
    FOR UPDATE USING (auth.uid()::text = user_id::text);

-- Calendar events - stricter policies  
DROP POLICY IF EXISTS "Users can manage own calendar events" ON calendar_events;

CREATE POLICY "Users can view own calendar events" ON calendar_events
    FOR SELECT USING (auth.uid()::text = user_id::text);

CREATE POLICY "Users can insert own calendar events" ON calendar_events
    FOR INSERT WITH CHECK (auth.uid()::text = user_id::text);

CREATE POLICY "Users can update own calendar events" ON calendar_events
    FOR UPDATE USING (auth.uid()::text = user_id::text);

CREATE POLICY "Users can delete own calendar events" ON calendar_events
    FOR DELETE USING (auth.uid()::text = user_id::text);

-- Coach assignments - stricter policies
DROP POLICY IF EXISTS "Users can view assignments where they are coach or teacher" ON coach_assignments;
DROP POLICY IF EXISTS "Users can create coach assignments" ON coach_assignments;

CREATE POLICY "Users can view coach assignments" ON coach_assignments
    FOR SELECT USING (auth.uid()::text = coach_id::text OR auth.uid()::text = teacher_id::text);

CREATE POLICY "Coaches can create assignments" ON coach_assignments
    FOR INSERT WITH CHECK (auth.uid()::text = coach_id::text);

CREATE POLICY "Coaches can update assignments" ON coach_assignments
    FOR UPDATE USING (auth.uid()::text = coach_id::text);

-- =====================================================
-- 4. CREATE SECURE FUNCTIONS INSTEAD OF VIEWS
-- =====================================================

-- Replace the SECURITY DEFINER view with a secure function
CREATE OR REPLACE FUNCTION get_user_dashboard_summary(user_uuid UUID)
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
SECURITY INVOKER  -- This ensures it runs with the caller's permissions
LANGUAGE plpgsql
AS $$
BEGIN
    -- Ensure the user can only access their own data
    IF auth.uid()::text != user_uuid::text THEN
        RAISE EXCEPTION 'Access denied: Users can only access their own dashboard data';
    END IF;
    
    RETURN QUERY
    SELECT 
        u.id,
        u.name,
        u.school,
        u.role,
        (SELECT AVG(stress_level)::NUMERIC FROM stress_readings sr 
         WHERE sr.user_id = u.id AND sr.recorded_at >= NOW() - INTERVAL '7 days') as avg_stress_7_days,
        (SELECT COUNT(*) FROM journal_entries je 
         WHERE je.user_id = u.id AND je.recorded_at >= NOW() - INTERVAL '7 days') as journal_entries_7_days,
        (SELECT COUNT(*) FROM technique_usage tu 
         WHERE tu.user_id = u.id AND tu.used_at >= NOW() - INTERVAL '7 days') as techniques_used_7_days,
        (SELECT COUNT(DISTINCT technique_name) FROM technique_usage tu 
         WHERE tu.user_id = u.id) as unique_techniques_tried
    FROM users u
    WHERE u.id = user_uuid;
END;
$$;

-- =====================================================
-- 5. ENSURE ALL TABLES HAVE PROPER RLS ENABLED
-- =====================================================

-- Double-check RLS is enabled on all tables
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

-- =====================================================
-- 6. CREATE INDEXES FOR THE NEW COLUMNS
-- =====================================================

CREATE INDEX IF NOT EXISTS idx_stress_readings_timestamp 
ON stress_readings(user_id, timestamp DESC);

CREATE INDEX IF NOT EXISTS idx_journal_entries_ai_analysis 
ON journal_entries USING GIN(ai_analysis);

-- Success message
SELECT 'RLS security fixes applied successfully!' as status,
       'SECURITY DEFINER view removed and replaced with secure function' as details;