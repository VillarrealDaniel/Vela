# Development Guidelines

This document outlines the development process, current tasks, and guidelines for the Teacher Stress Monitor application.

## Development Process

### 1. Issue Documentation Phase
- Before starting any new feature or fixing a bug, document it clearly
- Include both observed symptoms and suspected root causes
- Tag issues by type: [BUG], [FEATURE], [ENHANCEMENT], [REFACTOR]
- Assign a priority level: P0 (critical), P1 (high), P2 (medium), P3 (low)

### 2. Planning Phase
- Discuss and agree on which items to tackle in the current development cycle
- Create brief technical approach for each selected item
- Establish clear acceptance criteria for each item
- Set reasonable timeline expectations

### 3. Implementation Phase
- Status indicators: [NOT STARTED], [IN PROGRESS], [READY FOR REVIEW]
- Provide brief progress updates as implementation continues
- Document any unexpected challenges or scope changes
- Flag if an item is blocked for any reason

### 4. Verification Phase
- Follow a consistent testing protocol for each item
- Test specifically against the defined acceptance criteria
- Document test results with clear pass/fail indicators
- Include both automated tests and manual verification steps

### 5. Completion Phase
- Use standardized format to summarize completed items
- Include before/after behavior descriptions
- Document any limitations or known issues
- Add useful notes for future maintenance

### 6. Review Phase
- Periodically review the full issues list together
- Re-prioritize remaining items based on current needs
- Clean up or archive completed items
- Identify emerging patterns that might suggest larger refactoring needs

## Critical Issues Blocking Production

### [CRITICAL] P0 - Supabase Database Architecture Problems
**Status**: [BLOCKED - Requires Manual Intervention]

**Issues Summary**:
1. **RLS Policy Violations** 
   - Error: `'new row violates row-level security policy for table "users"'`
   - Profile form saves fail silently, users cannot complete registration
   
2. **Migration System Failure**
   - Error: `ERROR 42P07: relation 'users' already exists`
   - Cannot run database migrations to fix security policies
   - Conflict between Supabase auth.users and custom users table

3. **Schema Mismatches**
   - Missing columns: `stress_readings.timestamp`, `journal_entries.ai_analysis`
   - Data sync operations fail with column not found errors
   
4. **UI Feedback Failures**
   - Forms submit but show no success/failure messages
   - Users have no indication whether data was saved

**Root Cause**: Database security architecture conflicts that cannot be resolved through code changes alone

**Resolution Requirements**: 
- Manual access to Supabase console needed
- Database schema reconciliation required
- RLS policy redesign necessary

**Workaround**: Added `test_simple_sign_up_and_insert()` method for database connectivity testing

## Current Tasks

### Recently Completed

- [x] **[FIX] P0** - Fix initialization issues with manual mode and user preferences
  - **Description**: Resolved circular dependency in session state initialization causing app crashes
  - **Implementation**: Restructured initialization order in init_session_state() function
  - **Verification**: App launches successfully without initialization errors

- [x] **[FIX] P1** - Eliminate dashboard title duplication
  - **Description**: Dashboard title was appearing twice, creating visual confusion
  - **Implementation**: Removed duplicate title from dashboard.py
  - **Verification**: UI now shows consistent, single title

- [x] **[FIX] P1** - Improve error handling for AI analysis API issues
  - **Description**: Added robust error handling for API quota limits and connection issues
  - **Implementation**: Added structured error responses with user-friendly messages
  - **Verification**: App gracefully handles API errors without crashing

- [x] **[FIX] P2** - Fix timestamp comparison issues in stressor insights
  - **Description**: Resolved "Invalid comparison between dtype=datetime64[ns] and Timestamp" error
  - **Implementation**: Added try/except blocks and proper timestamp handling
  - **Verification**: Insights display properly without timestamp comparison errors

- [x] **[ENHANCEMENT] P1** - Enhance manual stress entry display
  - **Description**: Manual entry mode needed clearer UI for users without wearables
  - **Implementation**: Added more prominent display options and improved form layout
  - **Verification**: Manual entry form is now more intuitive and accessible

- [x] **[FEATURE] P1** - Add wearable type selection with preference saving
  - **Description**: Add support for different wearable devices (OURA, Apple Watch, Fitbit, WHOOP)
  - **Implementation**: Created dropdown selector and connected to user preferences
  - **Verification**: User selection persists between sessions

### In Progress

- [ ] **[FEATURE] P1** - Calendar integration with iOS, Google Suite, and Canvas LMS 
  - **Description**: Allow synchronization of stress data with external calendars
  - **Status**: [IN PROGRESS]
  - **Pending**: API integration testing

- [ ] **[ENHANCEMENT] P2** - Improve time period filtering for dashboard views
  - **Description**: Enhance filtering functionality for daily/weekly/monthly/yearly views
  - **Status**: [IN PROGRESS]
  - **Notes**: Date range selection partially implemented

### Planned

- [ ] **[FEATURE] P2** - Implement AI provider switching
  - **Description**: Allow users to choose between OpenAI and Anthropic for analysis
  - **Status**: [NOT STARTED]
  - **Dependencies**: API key management for both providers

- [ ] **[ENHANCEMENT] P2** - Add guided tour for first-time users
  - **Description**: Create interactive walkthrough of app features
  - **Status**: [NOT STARTED]

- [ ] **[BUG] P3** - Fix sporadic UI rendering issue in self-regulation tools
  - **Description**: Sometimes tools render with incorrect sizing on certain browsers
  - **Status**: [NOT STARTED]
  - **Reproduction Steps**: Needs investigation

## Code Guidelines

### Architecture Overview

The application follows a modular architecture with clear separation of concerns:

- **app.py**: Main application entry point and core logic
- **dashboard.py**: Visualization and metrics display
- **oura_api.py**: API interactions for wearable devices
- **stress_detection.py**: Algorithms for stress level calculation
- **self_regulation.py**: Self-regulation tools and techniques
- **journal.py**: Journaling interface and prompt management
- **ai_analysis.py**: AI-powered analysis of journal entries and patterns
- **notifications.py**: Stress alert notification system
- **utils.py**: Shared utility functions

### Future Architecture Extensions

#### API Key Persistence System

To implement secure storage of API keys and credentials:

1. **Credential Storage**:
   - Will utilize Streamlit's secrets management system for backend storage
   - Implement application-level encryption for sensitive data
   - Create secure token storage with proper key rotation

2. **Authentication Flow**:
   - Add first-time authentication workflow
   - Implement "Remember Me" functionality with clear user consent
   - Create secure token refresh mechanism
   - Build credential management UI for viewing/deleting saved keys

3. **Security Considerations**:
   - Apply encryption for all stored credentials
   - Implement proper error handling for authentication failures
   - Add logging for security-related events
   - Use industry-standard encryption libraries

#### Time-Context Aware Strategy System

To implement context-sensitive self-regulation recommendations:

1. **Strategy Metadata Enhancement**:
   - Add duration attributes to all strategies (quick, moderate, extended)
   - Tag strategies with appropriate context flags (classroom-suitable, quiet-environment, etc.)
   - Implement usage analytics for strategies to track effectiveness
   - Create metadata schema for consistent strategy categorization

2. **Context Awareness System**:
   - Develop time-of-day detection and filtering
   - Implement school schedule management in user preferences
   - Create day-of-week awareness (weekday vs weekend filtering)
   - Design algorithm for contextual relevance scoring
   
3. **User Interface Updates**:
   - Add "Quick Access" section for classroom-appropriate techniques
   - Implement visual indicators for strategy duration
   - Create toggle for viewing all strategies regardless of context
   - Design settings panel for customizing strategy filtering preferences

#### Coach Dashboard System

To implement a multi-user system with coach viewing capabilities:

1. **Data Model Extensions**:
   - Extend user model to support roles (teacher/coach)
   - Implement multi-tenant data architecture
   - Create permission model for data sharing
   - Design school/district categorization schema

2. **Authentication & Authorization**:
   - Implement role-based access control
   - Create granular permission management
   - Design secure invitation system
   - Add audit logging for access events

3. **Coach Dashboard Interface**:
   - Design multi-teacher view with filtering
   - Create aggregated stress analytics
   - Implement intervention tracking system
   - Add secure messaging between coach and teachers

4. **Data Management**:
   - Design data aggregation mechanisms
   - Implement anonymization for group analytics
   - Create data retention and archival policies
   - Add data export capabilities for coaches

### Coding Standards

- Follow PEP 8 style guidelines for Python code
- Use descriptive variable and function names
- Add docstrings to all functions and classes
- Keep functions focused on a single responsibility
- Add comments for complex logic
- Write defensive code that handles potential errors gracefully

### Testing Strategy

- Manual testing of UI components and workflow
- Validation of data processing accuracy
- Session state persistence verification
- Cross-browser compatibility testing
- Stress testing with large datasets

## Environment Setup

- Python 3.8+
- Streamlit 1.18+
- OpenAI API for AI analysis
- Anthropic API (optional) for alternate AI provider