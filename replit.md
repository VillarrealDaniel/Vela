# Teacher Stress Monitor - replit.md

## Overview

This is a comprehensive Streamlit application designed to support educator mental health through intelligent stress monitoring and self-regulation tools. The platform integrates with wearable devices (OURA Ring, Apple Watch, Fitbit, WHOOP) or allows manual stress entry, providing real-time stress analysis, personalized recommendations, and evidence-based self-regulation techniques.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web application with multi-tab interface
- **Visualization**: Plotly for interactive charts and stress pattern visualization
- **UI Components**: Dashboard, Self-Regulation Tools, Journal, Settings, and Coach Dashboard
- **Session Management**: Streamlit session state for user preferences and data persistence

### Backend Architecture
- **Data Processing**: Python-based stress detection algorithms using biometric data analysis
- **AI Integration**: OpenAI GPT models for journal analysis and personalized recommendations
- **API Integration**: OURA Ring API for biometric data collection with fallback support for other wearables
- **File-based Storage**: JSON files for user preferences, journal entries, and historical data

### Data Storage Solutions
- **User Preferences**: JSON file (`user_preferences.json`) with threshold settings, notifications, and personal information
- **Journal Entries**: JSON file (`journal_entries.json`) storing timestamped entries with stress levels and AI analysis
- **Stress History**: In-memory storage with JSON serialization for historical stress data
- **API Tokens**: Secure storage in `.api_token.json` with encryption support planned

## Key Components

### Stress Detection Module (`stress_detection.py`)
- Analyzes biometric data from wearable devices to calculate stress levels (1-10 scale)
- Personalizes stress calculation based on user's historical data and baseline
- Supports multiple biometric indicators: heart rate, HRV, respiratory rate, sleep score, temperature

### Self-Regulation Tools (`self_regulation.py`)
- Provides evidence-based stress management techniques
- Categories: breathing exercises, quick techniques, mindfulness practices, physical activities, cognitive techniques
- Interactive guided sessions with timers and visual feedback
- Time-context awareness for classroom-appropriate vs. extended techniques

### Journal System (`journal.py`)
- Timestamped journal entries with stress level tracking
- AI-powered analysis for stressor identification and pattern recognition
- Weekly reflection prompts and personalized insights
- Integration with stress detection for comprehensive mental health tracking

### Dashboard Visualization (`dashboard.py`)
- Multi-timeframe analysis (daily, weekly, monthly, yearly)
- Color-coded stress level indicators with personalized thresholds
- Comparative analytics and trend identification
- Teacher-specific pattern analysis (school hours vs. non-school hours)

### Notification System (`notifications.py`)
- Real-time high-stress alerts based on personalized thresholds
- Configurable notification preferences
- Integration with self-regulation recommendations

## Data Flow

1. **Data Collection**: Biometric data from OURA Ring API or manual stress entry
2. **Stress Analysis**: Real-time processing using personalized algorithms
3. **Storage**: Persistent storage in JSON files with session state management
4. **Visualization**: Dashboard rendering with Plotly charts and Streamlit components
5. **AI Analysis**: Journal entries processed through OpenAI for stressor identification
6. **Recommendations**: Personalized stress management strategies based on patterns
7. **Notifications**: Alert system for high-stress detection with immediate intervention suggestions

## External Dependencies

### API Integrations
- **OURA Ring API**: Primary biometric data source with OAuth token authentication
- **OpenAI API**: GPT models for journal analysis and recommendation generation
- **Planned**: Apple Watch, Fitbit, WHOOP integration for multi-device support

### Python Libraries
- **Streamlit**: Web application framework and UI components
- **Plotly**: Interactive data visualization and charting
- **Pandas/NumPy**: Data manipulation and numerical analysis
- **Requests**: API communication and HTTP handling

### Calendar Integration (Planned)
- **iOS Calendar, Google Calendar, Canvas LMS**: For mapping stress events to teaching schedules

## Deployment Strategy

### Replit Configuration
- **Runtime**: Python 3.11 with automatic dependency management
- **Port Configuration**: Streamlit server on port 5000 with external port 80
- **Workflow**: Parallel execution with automated Streamlit server startup
- **Environment**: Nix package management with glibc locales support

### Security Considerations
- API tokens stored in `.api_token.json` with planned encryption enhancement
- User data stored locally with privacy-first approach
- No external database dependencies for sensitive health information

### Scalability Plans
- Coach dashboard system for multi-user support
- Role-based access control for teacher/coach hierarchies
- Centralized data management for institutional deployments

## Pending Tasks

### TASK: "Enhanced Supabase Authentication & Analytics Framework" 
**Priority**: High  
**Estimated Time**: 4-5 hours total (Phase 2 in progress)
**Status**: Phase 2 COMPLETED - Authentication enhanced with analytics consent  

**Phase 2 Implementation**: Enhanced Auth Complete ✅
1. ✅ **Consent-Based Analytics**: User signup includes opt-in for usage analytics and research data sharing
2. ✅ **Enhanced User Profiles**: Analytics consent, data sharing preferences, and onboarding tracking 
3. ✅ **Activity Logging Framework**: Privacy-compliant event logging for consented users only
4. ✅ **Google OAuth Preparation**: Framework ready for Google sign-in integration
5. ✅ **Improved Onboarding**: Clear privacy information and consent controls in signup flow

**Phase 3**: Lightweight Analytics Implementation ✅
1. ✅ **Clean Supabase Schema**: Fresh database setup with proper consent-based analytics tables
2. ✅ **Analytics Manager**: Privacy-first tracking system that only collects data from consented users
3. ✅ **Technique Usage Tracking**: Logs which self-regulation techniques are used and their effectiveness
4. ✅ **Stressor Pattern Analysis**: Tracks identified stressors and categories for research insights
5. ✅ **Session Analytics**: Monitors app usage patterns, duration, and feature engagement
6. ✅ **Local Caching**: Falls back to local storage when Supabase is unavailable

**Ready for Sharing**: App now has the analytics infrastructure needed for meaningful user insights while respecting privacy

**Credentials Configured**: SUPABASE_URL, SUPABASE_ANON_KEY, and DATABASE_URL successfully integrated with fresh Supabase project

**Database Status**: Clean schema deployed with proper analytics tables, user consent tracking, and technique effectiveness monitoring

**Authentication Options**: Users can create cloud accounts (with opt-in analytics) or local accounts (privacy-first) with explicit consent controls

### TASK: "Timezone Architecture Overhaul" 
**Priority**: Medium  
**Estimated Time**: 3-4 hours uninterrupted work  
**Status**: Deferred pending Supabase integration  

**Issue**: Persistent timezone conversion errors in teacher insights due to mixed timezone-aware and timezone-naive timestamps throughout the application.

**Solution Plan**:
1. **Hour 1**: Standardize all timestamp creation points (manual entry, OURA API, generated data)
2. **Hour 2**: Fix all data processing functions (dashboard.py, teacher_insights.py, analysis modules)  
3. **Hour 3**: Update display layer to convert UTC back to user's local timezone
4. **Hour 4**: Comprehensive testing across mobile and desktop platforms

**Current Workaround**: Basic teacher insights without pandas datetime operations

**User Decision**: Approved for systematic fix - to be scheduled after Supabase integration

## Recent Changes

- **July 25, 2025**: Implemented environment-based UI Preview visibility - development mode shows UI Preview tab for design iteration, production deployment hides it for clean user experience
- **July 25, 2025**: Fixed authentication loop bug by adding "Skip for Now" bypass option on profile completion page, preventing users from getting trapped
- **July 23, 2025**: Added comprehensive Replit authentication system with double-layer security (Replit + app auth), dynamic user management through Settings tab, and admin controls for authorized user lists
- **July 23, 2025**: Fresh Supabase database setup with fixed schema - removed problematic CHECK constraints and established clean analytics infrastructure for cross-user insights
- **July 23, 2025**: Resolved database connection issues by properly configuring DATABASE_URL with actual password instead of placeholder
- **July 22, 2025**: Enhanced Supabase authentication with analytics consent tracking, improved user onboarding flow with privacy controls, and prepared Google OAuth integration framework
- **July 22, 2025**: Updated AI-Identified Stress Patterns section to match OURA + Apple Watch design with wellness-themed cards, growth-focused messaging, and encouraging reframing of stressor data
- **July 21, 2025**: Implemented OURA + Apple Watch Health Suite design in main dashboard - dark gradient cards with wellness green accents, encouraging growth-focused messaging, and authentic health device aesthetics
- **July 21, 2025**: Added three wellness metrics cards (Heart Rate, Recovery, Balance) with glassmorphism effects and dynamic growth moment calculation based on stress levels
- **July 20, 2025**: Implemented comprehensive UI mockups with Apple Watch + OURA + Google Education design language
- **July 20, 2025**: Created dynamic stress rings with color-coded progress indicators (green/yellow/red based on stress level)
- **July 20, 2025**: Added full accessibility implementation with diagonal patterns for color-blind users
- **July 20, 2025**: Developed accessible chart components with high contrast and pattern overlays
- **July 20, 2025**: Fixed UI preview tab syntax errors and Plotly compatibility issues
- **July 10, 2025**: Completed pandas timezone architecture overhaul - all timestamps now timezone-naive for consistent operation
- **July 10, 2025**: Implemented quota-safe smart analysis system - only processes new journal entries to minimize OpenAI usage by 90%
- **July 10, 2025**: Fixed duplicate key errors in Insights section and enhanced error handling for API quota limits
- **July 11, 2025**: Implemented refined dashboard information hierarchy - personal stress patterns and smart coaching insights now appear immediately after stress level indicator
- **July 11, 2025**: Created adaptive coaching system that determines between coaching questions vs reflection prompts based on stress level, time of day, and journal content patterns
- **July 11, 2025**: Reorganized dashboard layout: stress level → stress patterns → quick recommendations → smart coaching → trend overview → detailed analytics (collapsible)
- **July 10, 2025**: Eliminated all remaining OpenAI API calls - app now runs 100% quota-free using smart keyword analysis with cached results
- **June 27, 2025**: Fixed authentication flow and removed deployment notifications - app runs cleanly with local account system
- **June 27, 2025**: Reset user password to "password" for dvilla18@gmail.com account - authentication working properly
- **June 26, 2025**: Implemented manual schedule entry with bulk day selection for recurring classes
- **June 26, 2025**: Enhanced calendar integration with cost-free manual schedule solution
- **June 27, 2025**: Initiated Supabase integration planning with complete database schema for multi-user support and real-time sync
- **June 27, 2025**: Implemented CalDAV integration for cost-free calendar sync with Apple iCloud, Google Calendar, and any CalDAV server
- **June 27, 2025**: Restored missing wearable device options (Apple Health, Fitbit, WHOOP) in Settings device connection interface
- **June 26, 2025**: Implemented Smart Recommendations Engine with context-aware, adaptive suggestions based on teaching schedule and stress patterns
- **June 26, 2025**: Updated app emoji from meditating person to bright button (🔆) for clarity and awareness theme
- **June 26, 2025**: Identified root cause of timezone errors - mixed timezone formats in data pipeline
- **June 26, 2025**: Enhanced manual schedule entry with bulk day selection - users can select multiple days (Monday-Friday) for recurring classes
- **June 26, 2025**: Implemented cost-free manual calendar integration solution in Settings > Personal Information
- **June 26, 2025**: Fixed calendar integration button conflicts - resolved duplicate button key errors in Settings tab
- **June 26, 2025**: Streamlined calendar integration to Settings only - removed from Schedule Analysis to prevent conflicts
- **June 26, 2025**: Enhanced Google Calendar setup with real-time email feedback and working Connect button
- **June 25, 2025**: Streamlined Insights tab - removed redundant content and focused on journal analysis and schedule correlation
- **June 25, 2025**: Optimized dashboard layout - reduced stress indicator size and improved chart visualization space
- **June 25, 2025**: Fixed critical bug in update_stress_data() function - undefined stress_level variable now properly defined
- **June 25, 2025**: Resolved dashboard visualization issue - stress history now populates correctly with generated data
- **June 25, 2025**: Fixed cross-platform mobile-desktop sync issues by resolving datetime import conflicts
- **June 24, 2025**: Implemented Google Calendar OAuth integration with secure authentication flow and event parsing
- **June 24, 2025**: Analyzed calendar integration requirements - prioritizing Google Calendar first, then Apple iCal
- **June 24, 2025**: Fixed datetime import conflicts preventing Schedule Analysis tab from loading
- **June 24, 2025**: Implemented Schedule Analysis tab framework with demo teacher schedule correlation
- **June 24, 2025**: Implemented Apple Calendar integration foundation with stress-schedule correlation analysis
- **June 24, 2025**: Added realistic teacher schedule generation and event categorization system
- **June 24, 2025**: Implemented role-based access control system with Teacher/Coach/Admin roles
- **June 25, 2025**: Initial setup

## User Preferences

Preferred communication style: Simple, everyday language.
Demo users: Use "Daniel" as the teacher name in prototypes and demo accounts.
Calendar integration priority: Google Calendar first (easier web API), then Apple iCal (leveraging iPhone ecosystem integration).
Project approach: Focus on smart solutions before building - analyze technical feasibility and user experience first.

**CRITICAL INSTRUCTION - NEVER IGNORE:**
When user says "Don't build" or "Explain what is happening" - STOP all building actions immediately. Only provide explanations. Never ignore explicit user instructions about not building or taking actions. This is mandatory for maintaining trust and following user direction.

### UI/UX Design Preferences
Design direction: OURA Ring + Apple Watch Health Suite aesthetics with wellness content
Messaging preference: Encouraging, validating, growth-focused language that helps with de-stressing
Visual elements: Rounded edges, shadows, dark health-device styling with authentic feel
Color theme: Wellness green with dark backgrounds (OURA black + Apple Watch health colors)
Stress visualization: Dynamic circular progress rings with stress-level responsive colors
Stressor display: Show 5 stress triggers (matching current app functionality)
Accessibility: Pattern-based graphs and diagonal patterns for visual accessibility compliance
Authentication: Deployment-ready app with authentication cleanup needed for final launch