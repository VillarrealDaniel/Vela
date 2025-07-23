-- Supabase Cleanup Script
-- Run this to fix the policy conflict error

-- First, drop the conflicting policies if they exist
DROP POLICY IF EXISTS "Teachers can view their own journals" ON journal_entries;
DROP POLICY IF EXISTS "Teachers can edit their own journals" ON journal_entries;
DROP POLICY IF EXISTS "Users own sessions" ON user_sessions;
DROP POLICY IF EXISTS "Users own stressors" ON user_stressors;
DROP POLICY IF EXISTS "Users own technique usage" ON technique_usage;
DROP POLICY IF EXISTS "Users own journal insights" ON journal_insights;
DROP POLICY IF EXISTS "Analytics summary read-only" ON analytics_summary;

-- Now create the correct policies with proper names
CREATE POLICY "Users own sessions" ON user_sessions
    FOR ALL USING (auth.uid() = user_id);

CREATE POLICY "Users own stressors" ON user_stressors
    FOR ALL USING (auth.uid() = user_id);

CREATE POLICY "Users own technique usage" ON technique_usage
    FOR ALL USING (auth.uid() = user_id);

CREATE POLICY "Users own journal insights" ON journal_insights
    FOR ALL USING (auth.uid() = user_id);

CREATE POLICY "Analytics summary read-only" ON analytics_summary
    FOR SELECT USING (true);