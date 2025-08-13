-- =====================================================
-- STEP 2: MIGRATE EXISTING DATA TO NEW SCHEMA
-- =====================================================
-- This safely migrates your existing data to the new profiles-based tables

-- =====================================================
-- 1. MIGRATE USERS TO PROFILES
-- =====================================================
-- First, we need to create auth.users entries for existing users
-- Note: This assumes your existing users have passwords that need to be reset
-- In production, you'd handle this more carefully with user notification

INSERT INTO profiles (id, email, name, school, grade_level, role, analytics_consent, data_sharing_consent, created_at, updated_at)
SELECT 
    id,
    email,
    name,
    school,
    grade_level,
    role,
    analytics_consent,
    data_sharing_consent,
    created_at,
    updated_at
FROM users
WHERE NOT EXISTS (SELECT 1 FROM profiles WHERE profiles.id = users.id);

-- =====================================================
-- 2. MIGRATE STRESS READINGS
-- =====================================================
INSERT INTO stress_readings_new (
    id, user_id, stress_level, heart_rate, source, recorded_at, timestamp, created_at
)
SELECT 
    sr.id,
    sr.user_id,
    sr.stress_level,
    sr.heart_rate,
    sr.source,
    sr.recorded_at,
    COALESCE(sr.timestamp, sr.recorded_at) as timestamp,
    sr.created_at
FROM stress_readings sr
WHERE EXISTS (SELECT 1 FROM profiles WHERE profiles.id = sr.user_id)
  AND NOT EXISTS (SELECT 1 FROM stress_readings_new WHERE stress_readings_new.id = sr.id);

-- =====================================================
-- 3. MIGRATE JOURNAL ENTRIES
-- =====================================================
INSERT INTO journal_entries_new (
    id, user_id, entry_type, journal_text, stress_level, peak_stress, 
    stress_variation, stressors, strategies_used, strategies_effectiveness,
    strategy_ratings, selected_prompts, week_start, week_end, recorded_at,
    ai_analysis, created_at
)
SELECT 
    je.id,
    je.user_id,
    je.entry_type,
    je.journal_text,
    je.stress_level,
    je.peak_stress,
    je.stress_variation,
    je.stressors,
    je.strategies_used,
    je.strategies_effectiveness,
    je.strategy_ratings,
    je.selected_prompts,
    je.week_start,
    je.week_end,
    je.recorded_at,
    COALESCE(je.ai_analysis, '{}'::jsonb) as ai_analysis,
    je.created_at
FROM journal_entries je
WHERE EXISTS (SELECT 1 FROM profiles WHERE profiles.id = je.user_id)
  AND NOT EXISTS (SELECT 1 FROM journal_entries_new WHERE journal_entries_new.id = je.id);

-- =====================================================
-- 4. MIGRATE TECHNIQUE USAGE (IF EXISTS)
-- =====================================================
DO $$
BEGIN
    IF EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'technique_usage') THEN
        INSERT INTO technique_usage_new (
            id, user_id, technique_name, category, duration_seconds,
            effectiveness_rating, stress_before, stress_after, notes,
            used_at, created_at
        )
        SELECT 
            tu.id,
            tu.user_id,
            tu.technique_name,
            tu.category,
            tu.duration_seconds,
            tu.effectiveness_rating,
            tu.stress_before,
            tu.stress_after,
            tu.notes,
            tu.used_at,
            tu.created_at
        FROM technique_usage tu
        WHERE EXISTS (SELECT 1 FROM profiles WHERE profiles.id = tu.user_id)
          AND NOT EXISTS (SELECT 1 FROM technique_usage_new WHERE technique_usage_new.id = tu.id);
    END IF;
END $$;

-- =====================================================
-- 5. VERIFICATION QUERIES
-- =====================================================
-- Check migration results
SELECT 
    'profiles' as table_name,
    COUNT(*) as record_count
FROM profiles
UNION ALL
SELECT 
    'stress_readings_new' as table_name,
    COUNT(*) as record_count
FROM stress_readings_new
UNION ALL
SELECT 
    'journal_entries_new' as table_name,
    COUNT(*) as record_count
FROM journal_entries_new
UNION ALL
SELECT 
    'technique_usage_new' as table_name,
    COUNT(*) as record_count
FROM technique_usage_new;

-- Success message
SELECT 'Step 2 Complete: Data migration finished successfully!' as status,
       'Next: Update application code to use new tables' as next_step;