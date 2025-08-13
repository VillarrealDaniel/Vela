-- =====================================================
-- STEP 3: FINAL CLEANUP AND TABLE REPLACEMENT
-- =====================================================
-- This script replaces old tables with new ones (RUN ONLY AFTER TESTING)

-- =====================================================
-- 1. BACKUP OLD TABLES (OPTIONAL SAFETY MEASURE)
-- =====================================================
-- Uncomment these lines if you want to keep backups
-- ALTER TABLE users RENAME TO users_backup;
-- ALTER TABLE stress_readings RENAME TO stress_readings_backup;
-- ALTER TABLE journal_entries RENAME TO journal_entries_backup;
-- ALTER TABLE technique_usage RENAME TO technique_usage_backup;

-- =====================================================
-- 2. RENAME NEW TABLES TO FINAL NAMES
-- =====================================================
-- Replace old tables with new ones
ALTER TABLE stress_readings_new RENAME TO stress_readings;
ALTER TABLE journal_entries_new RENAME TO journal_entries;
ALTER TABLE technique_usage_new RENAME TO technique_usage;

-- =====================================================
-- 3. UPDATE FUNCTION NAME
-- =====================================================
-- Rename the dashboard function to the standard name
DROP FUNCTION IF EXISTS get_user_dashboard_summary(UUID);
ALTER FUNCTION get_user_dashboard_summary_new(UUID) RENAME TO get_user_dashboard_summary;

-- =====================================================
-- 4. DROP OLD PROBLEMATIC VIEW
-- =====================================================
-- Remove any remaining problematic views
DROP VIEW IF EXISTS user_dashboard_summary;

-- =====================================================
-- 5. CREATE UPDATED INDEXES WITH STANDARD NAMES
-- =====================================================
-- Update index names to remove "_new" suffix
DROP INDEX IF EXISTS idx_stress_readings_user_time;
DROP INDEX IF EXISTS idx_stress_readings_timestamp;
DROP INDEX IF EXISTS idx_journal_entries_user_time;
DROP INDEX IF EXISTS idx_journal_entries_type;
DROP INDEX IF EXISTS idx_technique_usage_user_time;
DROP INDEX IF EXISTS idx_technique_usage_technique;

-- Recreate with standard names
CREATE INDEX idx_stress_readings_user_time ON stress_readings(user_id, recorded_at DESC);
CREATE INDEX idx_stress_readings_timestamp ON stress_readings(user_id, timestamp DESC);
CREATE INDEX idx_stress_readings_level ON stress_readings(stress_level);

CREATE INDEX idx_journal_entries_user_time ON journal_entries(user_id, recorded_at DESC);
CREATE INDEX idx_journal_entries_type ON journal_entries(user_id, entry_type);
CREATE INDEX idx_journal_entries_stress ON journal_entries(stress_level);
CREATE INDEX idx_journal_entries_ai_analysis ON journal_entries USING GIN(ai_analysis);

CREATE INDEX idx_technique_usage_user_time ON technique_usage(user_id, used_at DESC);
CREATE INDEX idx_technique_usage_technique ON technique_usage(user_id, technique_name);
CREATE INDEX idx_technique_usage_effectiveness ON technique_usage(effectiveness_rating);

-- =====================================================
-- 6. FINAL VERIFICATION
-- =====================================================
-- Verify the migration completed successfully
SELECT 
    'Migration Complete!' as status,
    'profiles' as table_name,
    COUNT(*) as record_count
FROM profiles
UNION ALL
SELECT 
    'Migration Complete!' as status,
    'stress_readings' as table_name,
    COUNT(*) as record_count
FROM stress_readings
UNION ALL
SELECT 
    'Migration Complete!' as status,
    'journal_entries' as table_name,
    COUNT(*) as record_count
FROM journal_entries
UNION ALL
SELECT 
    'Migration Complete!' as status,
    'technique_usage' as table_name,
    COUNT(*) as record_count
FROM technique_usage;

-- Success message
SELECT 'Step 3 Complete: Migration finished! Your database now uses proper Supabase architecture.' as final_status;