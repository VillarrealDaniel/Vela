-- Quick verification that Step 1 worked
-- Run this to confirm your new tables exist

SELECT 
    'Table exists: ' || table_name as status
FROM information_schema.tables 
WHERE table_schema = 'public' 
    AND table_name IN ('profiles', 'stress_readings_new', 'journal_entries_new', 'technique_usage_new')
ORDER BY table_name;

-- Check if profiles table has proper structure
SELECT 
    'profiles columns: ' || string_agg(column_name, ', ') as profile_structure
FROM information_schema.columns 
WHERE table_name = 'profiles' 
    AND table_schema = 'public';

-- Count existing data in old tables
SELECT 
    'users' as table_name,
    COUNT(*) as record_count
FROM users
UNION ALL
SELECT 
    'stress_readings' as table_name,
    COUNT(*) as record_count
FROM stress_readings
UNION ALL
SELECT 
    'journal_entries' as table_name,
    COUNT(*) as record_count
FROM journal_entries;