-- Simple check - run each query separately to avoid conflicts

-- Query 1: Check if profiles table exists
SELECT COUNT(*) as profiles_count FROM profiles;

-- Query 2: Check if stress_readings_new exists  
SELECT COUNT(*) as stress_new_count FROM stress_readings_new;

-- Query 3: Check if journal_entries_new exists
SELECT COUNT(*) as journal_new_count FROM journal_entries_new;