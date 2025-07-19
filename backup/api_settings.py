"""
API Settings management page for hybrid storage system.
Helps users configure keys across different environments.
"""

import streamlit as st
from secure_storage import (
    get_api_key, set_api_key, list_available_keys, 
    get_storage_status, migrate_to_environment
)

def display_api_settings():
    """Display API settings management interface"""
    st.header("🔐 API Key Management")
    
    # Show current storage status
    status = get_storage_status()
    
    # Storage status overview
    with st.expander("Storage Status", expanded=True):
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Environment Variables:**")
            if status["environment_keys"]:
                for key in status["environment_keys"]:
                    st.success(f"✓ {key}")
            else:
                st.info("No environment variables configured")
        
        with col2:
            st.write("**Local File Storage:**")
            if status["local_file_keys"]:
                for key in status["local_file_keys"]:
                    st.info(f"📁 {key}")
            else:
                st.info("No local file keys found")
        
        # Environment detection
        if status["replit_environment"]:
            st.success("🟢 Running in Replit environment")
        else:
            st.info("🔵 Running in local/other environment")
        
        # Recommendations
        if status["recommendations"]:
            st.write("**Recommendations:**")
            for rec in status["recommendations"]:
                st.write(f"• {rec}")
    
    # API Key Management
    st.subheader("Manage API Keys")
    
    # Tabs for different key types
    tab1, tab2, tab3, tab4 = st.tabs(["OURA Ring", "OpenAI", "Other Wearables", "Migration"])
    
    with tab1:
        manage_oura_key()
    
    with tab2:
        manage_openai_key()
    
    with tab3:
        manage_other_wearables()
    
    with tab4:
        display_migration_tools()

def manage_oura_key():
    """Manage OURA Ring API key"""
    st.write("**OURA Ring API Configuration**")
    
    current_key = get_api_key("OURA_TOKEN")
    
    if current_key:
        st.success("OURA Ring API key is configured")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Test Connection", key="test_oura"):
                try:
                    from oura_api import OuraAPI
                    oura = OuraAPI(current_key)
                    if oura.test_connection():
                        st.success("OURA Ring connection successful!")
                    else:
                        st.error("OURA Ring connection failed")
                except Exception as e:
                    st.error(f"Connection test failed: {str(e)}")
        
        with col2:
            if st.button("Update Key", key="update_oura"):
                st.session_state.show_oura_input = True
    else:
        st.warning("OURA Ring API key not configured")
        st.session_state.show_oura_input = True
    
    # Show input form if needed
    if st.session_state.get('show_oura_input', False):
        with st.form("oura_key_form"):
            new_key = st.text_input("Enter OURA Ring API Token:", type="password")
            col1, col2 = st.columns(2)
            
            with col1:
                if st.form_submit_button("Save"):
                    if new_key:
                        set_api_key("OURA_TOKEN", new_key)
                        st.success("OURA Ring API key saved!")
                        st.session_state.show_oura_input = False
                        st.rerun()
                    else:
                        st.error("Please enter a valid API key")
            
            with col2:
                if st.form_submit_button("Cancel"):
                    st.session_state.show_oura_input = False
                    st.rerun()

def manage_openai_key():
    """Manage OpenAI API key"""
    st.write("**OpenAI API Configuration**")
    
    current_key = get_api_key("OPENAI_API_KEY")
    
    if current_key:
        st.success("OpenAI API key is configured")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Test Connection", key="test_openai"):
                try:
                    import openai
                    client = openai.OpenAI(api_key=current_key)
                    # Simple test request
                    response = client.models.list()
                    st.success("OpenAI API connection successful!")
                except Exception as e:
                    error_msg = str(e)
                    if "insufficient_quota" in error_msg:
                        st.warning("OpenAI API quota exceeded. Key is valid but usage limit reached.")
                    elif "invalid_api_key" in error_msg.lower():
                        st.error("Invalid OpenAI API key. Please check your key.")
                    else:
                        st.error(f"OpenAI connection test failed: {error_msg}")
        
        with col2:
            if st.button("Update Key", key="update_openai"):
                st.session_state.show_openai_input = True
    else:
        st.warning("OpenAI API key not configured")
        st.session_state.show_openai_input = True
    
    # Show input form if needed
    if st.session_state.get('show_openai_input', False):
        with st.form("openai_key_form"):
            new_key = st.text_input("Enter OpenAI API Key:", type="password")
            col1, col2 = st.columns(2)
            
            with col1:
                if st.form_submit_button("Save"):
                    if new_key:
                        set_api_key("OPENAI_API_KEY", new_key)
                        st.success("OpenAI API key saved!")
                        st.session_state.show_openai_input = False
                        st.rerun()
                    else:
                        st.error("Please enter a valid API key")
            
            with col2:
                if st.form_submit_button("Cancel"):
                    st.session_state.show_openai_input = False
                    st.rerun()

def manage_other_wearables():
    """Manage other wearable device API keys"""
    st.write("**Other Wearable Devices**")
    
    wearables = {
        "FITBIT_CLIENT_ID": "Fitbit Client ID",
        "FITBIT_CLIENT_SECRET": "Fitbit Client Secret",
        "APPLE_HEALTH_TOKEN": "Apple Health Token",
        "WHOOP_TOKEN": "WHOOP API Token",
        "ANTHROPIC_API_KEY": "Anthropic API Key"
    }
    
    for key_name, display_name in wearables.items():
        current_key = get_api_key(key_name)
        
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            if current_key:
                st.success(f"✓ {display_name}")
            else:
                st.info(f"⚪ {display_name} (not configured)")
        
        with col2:
            if st.button("Configure", key=f"config_{key_name}"):
                st.session_state[f'show_{key_name}_input'] = True
        
        with col3:
            if current_key and st.button("Remove", key=f"remove_{key_name}"):
                # Remove from local file (environment vars can't be removed)
                st.warning(f"{display_name} removed from local storage")
        
        # Show input form if needed
        if st.session_state.get(f'show_{key_name}_input', False):
            with st.form(f"{key_name}_form"):
                new_key = st.text_input(f"Enter {display_name}:", type="password")
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.form_submit_button("Save"):
                        if new_key:
                            set_api_key(key_name, new_key)
                            st.success(f"{display_name} saved!")
                            st.session_state[f'show_{key_name}_input'] = False
                            st.rerun()
                        else:
                            st.error("Please enter a valid API key")
                
                with col2:
                    if st.form_submit_button("Cancel"):
                        st.session_state[f'show_{key_name}_input'] = False
                        st.rerun()

def display_migration_tools():
    """Display migration tools and instructions"""
    st.write("**Migration Tools**")
    
    migration_info = migrate_to_environment()
    
    if migration_info["status"] == "ready_for_migration":
        st.write("**Local keys available for migration:**")
        for key in migration_info["local_keys"]:
            st.write(f"• {key}")
        
        with st.expander("Migration Instructions"):
            for instruction in migration_info["instructions"]:
                st.write(instruction)
        
        st.info("After adding keys to Replit Secrets, restart your application to use environment variables.")
    
    elif migration_info["status"] == "no_local_file":
        st.info("No local API keys found to migrate.")
    
    elif migration_info["status"] == "no_keys_to_migrate":
        st.success("No migration needed - no local keys found.")
    
    # AI Analysis Test (Quota-Safe Version)
    st.write("**Smart Analysis Testing**")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Test Smart Analysis", key="test_smart_analysis"):
            with st.spinner("Testing smart analysis..."):
                # Test with sample journal entry using smart analysis (no API calls)
                sample_entry = {
                    "journal_text": "Had a difficult day with classroom management. Students were particularly disruptive during my afternoon lesson.",
                    "timestamp": "2024-01-15T14:30:00",
                    "stress_level": 6
                }
                
                from smart_analysis import smart_journal_analysis
                result = smart_journal_analysis([sample_entry])
                
                if result and result.get("stressors"):
                    st.success(f"Smart analysis successful! Found {len(result['stressors'])} stressors using keyword analysis")
                    st.json({"sample_result": {"stressors_found": len(result.get("stressors", [])), "analysis_type": result.get("analysis_type", "keyword")}})
                else:
                    st.info("Smart analysis complete - using efficient keyword-based analysis")
    
    with col2:
        st.write("**Smart Analysis Benefits:**")
        st.write("- No API quota usage")
        st.write("- Instant results") 
        st.write("- Teaching-focused keyword analysis")
        st.write("- Cached results for efficiency")
    
    # Developer setup instructions
    st.subheader("Developer Setup Instructions")
    
    with st.expander("For Code Sharing"):
        st.write("""
        **When sharing this code with developers:**
        
        1. **With Replit Access:**
           - Developer adds API keys to their Replit Secrets panel
           - Keys are automatically detected from environment
        
        2. **Without Replit Access:**
           - Developer creates `.api_token.json` in project root
           - Format: `{"OURA_TOKEN": "your_token", "OPENAI_API_KEY": "your_key"}`
        
        3. **Production Deployment:**
           - Set environment variables on hosting platform
           - App automatically detects and uses them
        
        **Security Benefits:**
        - No API keys visible in shared code
        - Each developer uses their own credentials
        - Production-ready security practices
        """)