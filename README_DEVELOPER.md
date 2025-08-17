# Teacher Stress Monitor - Developer Setup

## Critical Issues First
**READ THIS FIRST**: See `SUPABASE_DEVELOPER_BRIEF.md` for database issues blocking production.

## Project Overview
Streamlit application for teacher stress monitoring with Supabase backend integration.

## Quick Start
1. Install dependencies: `pip install -r requirements.txt` (generate from current packages)
2. Set environment variables:
   - `SUPABASE_URL`
   - `SUPABASE_ANON_KEY`
   - `OPENAI_API_KEY`
3. Run: `streamlit run app.py --server.port 5000`

## Critical Database Problems
- **User registration fails** due to RLS policy violations
- **Schema migrations blocked** by table conflicts
- **Data sync failures** due to missing columns
- **No user feedback** on form save failures

See `DEVELOPMENT.md` for complete technical details.

## Files Requiring Immediate Attention
- `supabase_client.py` - Database operations
- `db_setup.py` - Schema definitions  
- `auth_manager.py` - User registration
- `supabase_setup.sql` - Database schema

## Architecture
- **Frontend**: Streamlit
- **Backend**: Python + Supabase
- **Auth**: Supabase Auth + Custom profiles
- **Database**: PostgreSQL via Supabase

## Contact
- Share Supabase console access for database fixes
- All issues documented in `DEVELOPMENT.md` with error logs