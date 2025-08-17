# Supabase Database Issues - Developer Brief

## Critical Problems Requiring Manual Database Console Access

### Issue 1: RLS Policy Blocking User Creation
**Error**: `'new row violates row-level security policy for table "users"'`
- **Location**: `supabase_client.py:create_user_profile()`
- **Impact**: Profile forms fail silently, users cannot complete registration
- **Root Cause**: RLS policies prevent application from inserting into custom `users` table
- **Fix Required**: Modify RLS policies in Supabase console to allow authenticated user insertion

### Issue 2: Table Migration System Blocked  
**Error**: `ERROR 42P07: relation 'users' already exists`
- **Location**: All SQL migration files fail
- **Impact**: Cannot fix database schema through code migrations
- **Root Cause**: Conflict between Supabase `auth.users` and custom `users` table
- **Fix Required**: Resolve table naming conflict or restructure schema

### Issue 3: Missing Database Columns
**Errors**:
- `column stress_readings.timestamp does not exist`
- `Could not find the 'ai_analysis' column of 'journal_entries'`
- **Impact**: Data sync operations fail
- **Fix Required**: Add missing columns or update code to match actual schema

## Expected Database Schema
See `db_setup.py` lines 42-130 for complete schema definitions.

## Actual vs Expected Schema Investigation Needed
Developer needs Supabase console access to:
1. Compare actual table structure with expected schema
2. Identify RLS policy conflicts  
3. Resolve auth.users vs custom users table conflict
4. Add missing columns or update application code

## Test Method Available
Added `test_simple_sign_up_and_insert()` in `supabase_client.py` for isolated testing.

## Priority: Critical - Blocks user registration and data persistence