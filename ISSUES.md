# Issues and Tasks Tracker

This document tracks active issues, bugs, and planned tasks for the Teacher Stress Monitor application.

## Active Issues

### Bugs

#### [BUG-001] P2: Intermittent UI rendering issues in self-regulation tools
- **Description**: Sometimes the interactive elements in self-regulation tools (like breathing exercises) render with incorrect sizing on certain browsers.
- **Steps to Reproduce**: Open the Self-Regulation tab, select Box Breathing or 4-7-8 Breathing, and start the interactive session. In approximately 15% of sessions, the timer visualization appears distorted.
- **Suspected Cause**: CSS rendering inconsistency or race condition in the animation timing.
- **Potential Solution**: Implement more robust CSS handling and add a pre-rendering step before starting animations.
- **Status**: [NOT STARTED]

#### [BUG-002] P3: Dashboard occasionally shows duplicate data points
- **Description**: In some cases, the stress history graph shows duplicate entries for the same timestamp.
- **Steps to Reproduce**: Refresh the dashboard multiple times in quick succession. Occasionally, this creates duplicate entries in the graph.
- **Suspected Cause**: Race condition in the stress history update mechanism when multiple refreshes occur.
- **Potential Solution**: Add deduplication logic based on timestamp before rendering the graph.
- **Status**: [NOT STARTED]

### Enhancement Requests

#### [ENH-001] P1: Improve mobile responsiveness of dashboard
- **Description**: Dashboard visualizations don't resize appropriately on smaller screens.
- **Current Behavior**: Charts overlap and become illegible on mobile devices.
- **Desired Behavior**: Responsive layout that stacks charts vertically on smaller screens.
- **Implementation Approach**: Use Streamlit columns with responsive breakpoints and adjust chart dimensions based on screen width.
- **Status**: [NOT STARTED]

#### [ENH-002] P2: Add notification for prolonged high stress
- **Description**: Currently, notifications only trigger at moment of high stress detection. Need alerts for prolonged high stress.
- **Current Behavior**: Single notification when crossing threshold.
- **Desired Behavior**: Additional notification if stress remains high for 30+ minutes.
- **Implementation Approach**: Add time-based check in background thread for duration of stress levels above threshold.
- **Status**: [NOT STARTED]

#### [ENH-003] P2: Time-context aware self-regulation strategies
- **Description**: Certain strategies like Equal Breathing and Diaphragmatic Breathing are too time-consuming for teachers during school hours.
- **Current Behavior**: All strategies are shown regardless of time of day or context.
- **Desired Behavior**: Only show school-appropriate, quick techniques during school hours; reserve longer techniques for evenings/weekends.
- **Implementation Approach**:
  - Add duration tags to all strategies (quick: 1-2 min, moderate: 3-5 min, extended: 5+ min)
  - Implement time-of-day filtering based on user's school schedule
  - Add setting for users to customize their school hours
  - Add contextual notes for longer techniques (e.g., "Best practiced in a quiet setting after school hours")
  - Consider adding a "Quick Access" section specifically for classroom-appropriate techniques
- **User Stories**:
  - As a teacher during class hours, I want to see only quick, classroom-appropriate techniques
  - As a teacher after school, I want access to the full range of techniques including longer ones
  - As a teacher, I want to set my typical school schedule so recommendations are relevant
- **Status**: [NOT STARTED]

## Planned Features

#### [FEAT-001] P0: API Key Persistence
- **Description**: Implement secure storage of OURA Ring and other API keys to avoid repeated entry.
- **Components**:
  - Secure credential storage mechanism
  - Encryption for sensitive data
  - Automatic authentication on app startup
  - User consent management for saved credentials
  - Token refresh and expiry handling
- **User Stories**:
  - User can opt to save their API credentials securely
  - User is automatically logged in on subsequent visits
  - User can manage or delete their saved credentials
  - User receives notification when credentials need updating
- **Status**: [NOT STARTED]
- **Technical Considerations**:
  - Must use appropriate encryption for sensitive data
  - Ensure compliance with security best practices
  - Consider using Streamlit secrets management
  - Need cross-platform solution

#### [FEAT-002] P1: Coach Dashboard System
- **Description**: Create a multi-user system with coach view for supporting teachers.
- **Components**:
  - User role management (teacher/coach)
  - Data sharing permission system
  - Multi-teacher dashboard for coaches
  - School/district categorization
  - Aggregated analytics and reporting
  - Intervention tracking and messaging
- **User Stories**:
  - Teacher can invite a coach to view their data with granular permissions
  - Coach can view multiple teachers' data in a unified dashboard
  - Coach can categorize teachers by school, district, or custom groups
  - Coach can see patterns across teacher groups
  - Coach can provide recommendations and track intervention effectiveness
  - Coach gets alerts for teachers experiencing sustained high stress
- **Architecture Needs**:
  - Multi-tenant data model with access control
  - Role-based permission system
  - Data aggregation and anonymization capabilities
  - Secure messaging system
  - Notification management
- **Status**: [NOT STARTED]
- **Dependencies**: User authentication and authorization system

#### [FEAT-003] P1: Calendar Integration
- **Description**: Integrate with iOS Calendar, Google Calendar, and Canvas LMS to correlate stress levels with teaching schedule.
- **Components**:
  - API connections to calendar services
  - Authorization flow for access
  - Date/time correlation with stress data
  - Teaching period identification
  - Data visualization enhancements
- **User Stories**:
  - User can connect their preferred calendar service
  - User can view stress levels overlaid on their teaching schedule
  - User can identify high-stress classes or time periods
  - User can opt to add stress events to their calendar
- **Status**: [IN PROGRESS]
- **Notes**: API documentation for Canvas LMS integration in review

#### [FEAT-004] P1: Multi-Provider AI Analysis
- **Description**: Allow switching between OpenAI and Anthropic for journal analysis and recommendations.
- **Components**:
  - Provider selection UI
  - API abstraction layer
  - Consistent output format standardization
  - Fallback mechanism if service unavailable
- **User Stories**:
  - User can select preferred AI provider
  - Analysis maintains consistent quality regardless of provider
  - System falls back gracefully if primary provider fails
- **Status**: [NOT STARTED]
- **Dependencies**: Authentication handling for multiple API keys

## Technical Debt

#### [TECH-001] P2: Refactor stress detection algorithm
- **Description**: Current implementation has grown complex with multiple conditional branches.
- **Impact**: Makes maintenance difficult and increases risk of regression bugs.
- **Proposed Solution**: Refactor to strategy pattern with cleaner separation of algorithm variants.
- **Status**: [NOT STARTED]

#### [TECH-002] P3: Improve state management
- **Description**: Overreliance on Streamlit session state creates tight coupling.
- **Impact**: Makes testing difficult and creates risk of circular dependencies.
- **Proposed Solution**: Implement more formalized state management pattern with clear interfaces.
- **Status**: [NOT STARTED]

## Completed Issues

#### [BUG-003] P0: Session state initialization errors
- **Description**: App crashed on startup due to circular dependencies in session state initialization.
- **Root Cause**: User preferences were being accessed before being properly initialized.
- **Solution Implemented**: Restructured initialization order to ensure prerequisites are established first.
- **Fixed In**: April 18, 2025
- **Verification**: App now initializes correctly without errors.

#### [BUG-004] P1: Dashboard title duplication
- **Description**: The "Teacher Stress Dashboard" title appeared twice on the dashboard screen.
- **Root Cause**: Title was defined in both app.py and dashboard.py.
- **Solution Implemented**: Removed duplicate title from dashboard.py to maintain single consistent title.
- **Fixed In**: April 18, 2025
- **Verification**: Dashboard now displays single title as expected.