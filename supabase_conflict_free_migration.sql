-- CONFLICT-FREE SUPABASE MIGRATION - Run this in Supabase SQL Editor
-- This script avoids "relation already exists" errors

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- =====================================================
-- STEP 1: CREATE PROFILES TABLE (CONFLICT-FREE)
-- =====================================================
DO $$ 
BEGIN
    -- Only create profiles table if it doesn't exist
    IF NOT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'profiles' AND table_schema = 'public') THEN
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

        -- Enable RLS
        ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;

        -- Create RLS policies
        CREATE POLICY "Users can view own profile" ON profiles
            FOR SELECT USING (auth.uid() = id);

        CREATE POLICY "Users can update own profile" ON profiles
            FOR UPDATE USING (auth.uid() = id);

        CREATE POLICY "Users can insert own profile" ON profiles
            FOR INSERT WITH CHECK (auth.uid() = id);

        -- Create indexes
        CREATE INDEX idx_profiles_email ON profiles(email);
        CREATE INDEX idx_profiles_role ON profiles(role);

        RAISE NOTICE 'SUCCESS: profiles table created successfully!';
    ELSE
        RAISE NOTICE 'INFO: profiles table already exists - skipping creation';
    END IF;
END $$;

-- =====================================================
-- STEP 2: MIGRATE USER DATA (SAFE UPSERT)
-- =====================================================
DO $$
BEGIN
    -- Only migrate if both tables exist
    IF EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'users' AND table_schema = 'public')
       AND EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'profiles' AND table_schema = 'public') THEN
        
        -- Safely migrate user data with conflict resolution
        INSERT INTO profiles (id, email, name, school, grade_level, role, analytics_consent, data_sharing_consent, created_at, updated_at)
        SELECT 
            id,
            email,
            name,
            school,
            grade_level,
            role,
            COALESCE(analytics_consent, true),
            COALESCE(data_sharing_consent, false),
            created_at,
            updated_at
        FROM users
        ON CONFLICT (id) DO UPDATE SET
            email = EXCLUDED.email,
            name = EXCLUDED.name,
            school = EXCLUDED.school,
            grade_level = EXCLUDED.grade_level,
            role = EXCLUDED.role,
            analytics_consent = EXCLUDED.analytics_consent,
            data_sharing_consent = EXCLUDED.data_sharing_consent,
            updated_at = NOW();

        RAISE NOTICE 'SUCCESS: User data migrated to profiles table!';
    ELSE
        RAISE NOTICE 'INFO: Migration skipped - required tables not found';
    END IF;
END $$;

-- =====================================================
-- STEP 3: CREATE USER CREATION TRIGGER
-- =====================================================
-- Create trigger for new Supabase auth users
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO public.profiles (id, email, name)
    VALUES (NEW.id, NEW.email, COALESCE(NEW.raw_user_meta_data->>'name', NEW.email))
    ON CONFLICT (id) DO NOTHING;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Drop and recreate trigger to ensure it's current
DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
CREATE TRIGGER on_auth_user_created
    AFTER INSERT ON auth.users
    FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();

-- =====================================================
-- VERIFICATION AND RESULTS
-- =====================================================
-- Show migration results
SELECT 
    'Migration Results:' as status,
    'profiles' as table_name,
    COUNT(*) as record_count
FROM profiles
WHERE EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'profiles')

UNION ALL

SELECT 
    'Original Data:' as status,
    'users' as table_name,
    COUNT(*) as record_count  
FROM users
WHERE EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'users')

ORDER BY status DESC;

-- Final success message
SELECT 
    CASE 
        WHEN EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'profiles') 
        THEN '✅ SUCCESS: Profiles table ready for Supabase auth integration!'
        ELSE '❌ ERROR: Profiles table not created'
    END as final_status;