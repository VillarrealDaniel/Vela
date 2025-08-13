-- Just check if profiles table exists
SELECT table_name 
FROM information_schema.tables 
WHERE table_name = 'profiles' 
  AND table_schema = 'public';