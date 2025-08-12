-- =====================================================
-- MINIMAL RLS SECURITY FIX - Only fixes the security issue
-- =====================================================

-- 1. Remove the problematic SECURITY DEFINER view
DROP VIEW IF EXISTS user_dashboard_summary;

-- 2. Add missing columns if they don't exist
DO $$
BEGIN
    -- Add timestamp column to stress_readings if it doesn't exist
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                   WHERE table_name = 'stress_readings' AND column_name = 'timestamp') THEN
        ALTER TABLE stress_readings ADD COLUMN timestamp TIMESTAMPTZ DEFAULT NOW();
        -- Update existing data
        UPDATE stress_readings SET timestamp = recorded_at WHERE timestamp IS NULL;
    END IF;
    
    -- Add ai_analysis column to journal_entries if it doesn't exist
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                   WHERE table_name = 'journal_entries' AND column_name = 'ai_analysis') THEN
        ALTER TABLE journal_entries ADD COLUMN ai_analysis JSONB DEFAULT '{}'::jsonb;
    END IF;
END $$;

-- 3. Create secure replacement function (SECURITY INVOKER instead of DEFINER)
CREATE OR REPLACE FUNCTION get_user_dashboard_summary(user_uuid UUID)
RETURNS TABLE (
    id UUID,
    name TEXT,
    school TEXT,
    role TEXT,
    avg_stress_7_days NUMERIC,
    journal_entries_7_days BIGINT
)
SECURITY INVOKER  -- Safe: runs with caller's permissions
LANGUAGE plpgsql
AS $$
BEGIN
    -- Only allow users to access their own data
    IF auth.uid()::text != user_uuid::text THEN
        RAISE EXCEPTION 'Access denied';
    END IF;
    
    RETURN QUERY
    SELECT 
        u.id,
        u.name,
        u.school,
        u.role,
        COALESCE((SELECT AVG(stress_level)::NUMERIC FROM stress_readings sr 
                  WHERE sr.user_id = u.id AND sr.recorded_at >= NOW() - INTERVAL '7 days'), 0) as avg_stress_7_days,
        COALESCE((SELECT COUNT(*) FROM journal_entries je 
                  WHERE je.user_id = u.id AND je.recorded_at >= NOW() - INTERVAL '7 days'), 0) as journal_entries_7_days
    FROM users u
    WHERE u.id = user_uuid;
END;
$$;

-- Success message
SELECT 'Security fix applied - SECURITY DEFINER view replaced with secure function!' as result;