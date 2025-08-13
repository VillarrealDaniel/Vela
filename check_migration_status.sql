-- Check if Step 2 migration actually worked despite the error message
-- This will tell us if data was successfully migrated

-- Check if new tables have data
SELECT 
    'profiles' as table_name,
    COUNT(*) as record_count,
    'NEW TABLE' as status
FROM profiles
WHERE EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'profiles')

UNION ALL

SELECT 
    'stress_readings_new' as table_name,
    COUNT(*) as record_count,
    'NEW TABLE' as status
FROM stress_readings_new
WHERE EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'stress_readings_new')

UNION ALL

SELECT 
    'journal_entries_new' as table_name,
    COUNT(*) as record_count,
    'NEW TABLE' as status
FROM journal_entries_new
WHERE EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'journal_entries_new')

UNION ALL

-- Compare with old table counts
SELECT 
    'users' as table_name,
    COUNT(*) as record_count,
    'OLD TABLE' as status
FROM users

UNION ALL

SELECT 
    'stress_readings' as table_name,
    COUNT(*) as record_count,
    'OLD TABLE' as status
FROM stress_readings

UNION ALL

SELECT 
    'journal_entries' as table_name,
    COUNT(*) as record_count,
    'OLD TABLE' as status
FROM journal_entries

ORDER BY table_name, status;