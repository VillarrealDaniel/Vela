-- Simple data migration that only runs if both tables exist
-- This will copy your existing user data to the profiles table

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
WHERE EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'profiles')
  AND NOT EXISTS (SELECT 1 FROM profiles WHERE profiles.id = users.id)
ON CONFLICT (id) DO UPDATE SET
    email = EXCLUDED.email,
    name = EXCLUDED.name,
    school = EXCLUDED.school,
    grade_level = EXCLUDED.grade_level,
    role = EXCLUDED.role,
    analytics_consent = EXCLUDED.analytics_consent,
    data_sharing_consent = EXCLUDED.data_sharing_consent,
    updated_at = NOW();

-- Show results
SELECT 
    'Migration complete!' as status,
    COUNT(*) as profiles_count
FROM profiles;