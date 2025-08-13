# Teacher Stress Monitor

## Overview
This project is a Streamlit application designed to support educator mental health by providing intelligent stress monitoring and self-regulation tools. It aims to offer real-time stress analysis, personalized recommendations, and evidence-based self-regulation techniques. The platform integrates with wearable devices or allows manual stress entry to help teachers manage their well-being. The business vision is to empower educators with accessible tools for stress management, enhancing their mental health and job satisfaction, ultimately contributing to a more sustainable teaching profession.

## User Preferences
Preferred communication style: Simple, everyday language.
Demo users: Use "Daniel" as the teacher name in prototypes and demo accounts.
Calendar integration priority: Google Calendar first (easier web API), then Apple iCal (leveraging iPhone ecosystem integration).
Project approach: Focus on smart solutions before building - analyze technical feasibility and user experience first.

**CRITICAL INSTRUCTIONS - NEVER IGNORE:**
1. When user says "Don't build" or "Explain what is happening" - STOP all building actions immediately. Only provide explanations. Never ignore explicit user instructions about not building or taking actions. This is mandatory for maintaining trust and following user direction.

2. **Call out limitations immediately** - If an issue requires external access, manual intervention, or environment-specific work that cannot be verified remotely, state this upfront within the first few responses rather than attempting multiple failed solutions. This prevents wasted time and maintains user trust.

### UI/UX Design Preferences
Design direction: OURA Ring + Apple Watch Health Suite aesthetics with wellness content
Messaging preference: Encouraging, validating, growth-focused language that helps with de-stressing
Visual elements: Rounded edges, shadows, dark health-device styling with authentic feel
Color theme: Wellness green with dark backgrounds (OURA black + Apple Watch health colors)
Stress visualization: Dynamic circular progress rings with stress-level responsive colors
Stressor display: Show 5 stress triggers (matching current app functionality)
Accessibility: Pattern-based graphs and diagonal patterns for visual accessibility compliance
Authentication: Deployment-ready app with authentication cleanup needed for final launch

## System Architecture

### Frontend
- **Framework**: Streamlit web application with multi-tab interface (Dashboard, Self-Regulation Tools, Journal, Settings, Coach Dashboard).
- **Visualization**: Plotly for interactive charts.
- **UI/UX Decisions**: OURA Ring + Apple Watch Health Suite aesthetics, dark gradient cards, wellness green accents, encouraging growth-focused messaging, dynamic stress rings with color-coded progress indicators, glassmorphism effects, accessible design with diagonal patterns for color-blind users, and high-contrast chart components.

### Backend
- **Data Processing**: Python-based stress detection algorithms analyzing biometric data (heart rate, HRV, respiratory rate, sleep score, temperature).
- **AI Integration**: OpenAI GPT models for journal analysis and personalized recommendations.
- **API Integration**: OURA Ring API for biometric data collection.
- **Data Storage**: JSON files for user preferences, journal entries, historical stress data, and API tokens (with planned encryption).
- **System Design**: Emphasis on personalized stress calculation, evidence-based self-regulation techniques with time-context awareness, AI-powered journal analysis for stressor identification, multi-timeframe dashboard analysis, and real-time high-stress alerts. A quota-safe smart analysis system processes only new journal entries, and the app aims to run 100% quota-free using smart keyword analysis with cached results.
- **Authentication**: Replit authentication system with multi-layer security, dynamic user management, admin controls, and options for cloud accounts (with opt-in analytics) or local accounts (privacy-first). Supabase integration for authentication and consent-based analytics is a core architectural decision.
- **Scalability**: Designed with a coach dashboard system for multi-user support, role-based access control, and centralized data management for institutional deployments.

### Data Flow
Biometric data from wearables or manual entry is processed in real-time. This data, along with journal entries, is stored in JSON files. The dashboard visualizes stress patterns via Plotly. AI analyzes journal entries for stressor identification and provides personalized recommendations. A notification system alerts users to high stress levels with intervention suggestions.

## External Dependencies

### API Integrations
- **OURA Ring API**: Primary source for biometric data.
- **OpenAI API**: Used for GPT models in journal analysis and recommendation generation.
- **Supabase**: For authentication, user profiles, and consent-based analytics.
- **Planned**: Apple Watch, Fitbit, WHOOP for multi-device support.
- **Planned**: iOS Calendar, Google Calendar, Canvas LMS for mapping stress events to teaching schedules, with initial focus on Google Calendar OAuth and CalDAV for cost-free sync.

### Python Libraries
- **Streamlit**: Web application framework.
- **Plotly**: Interactive data visualization.
- **Pandas/NumPy**: Data manipulation and numerical analysis.
- **Requests**: API communication.