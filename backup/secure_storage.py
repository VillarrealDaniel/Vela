"""
Secure API key storage system that works across multiple environments.
Supports Replit Secrets, environment variables, and local file storage.
"""

import os
import json
from typing import Optional, Dict, Any

# Local file path for development/fallback
LOCAL_TOKENS_FILE = '.api_token.json'

def get_api_key(key_name: str) -> Optional[str]:
    """
    Get API key from multiple sources in order of preference:
    1. Replit Secrets / Environment variables (most secure)
    2. Local file storage (development/fallback)
    3. Return None if not found
    
    Args:
        key_name (str): Name of the API key (e.g., 'OURA_TOKEN', 'OPENAI_API_KEY')
        
    Returns:
        str or None: The API key if found, None otherwise
    """
    # 1. Try environment variables (Replit Secrets, Docker, etc.)
    env_key = os.environ.get(key_name)
    if env_key:
        return env_key
    
    # 2. Try local file storage (development/non-Replit environments)
    try:
        if os.path.exists(LOCAL_TOKENS_FILE):
            with open(LOCAL_TOKENS_FILE, 'r') as f:
                tokens = json.load(f)
                
                # First try exact key name
                if key_name in tokens:
                    value = tokens.get(key_name)
                    return value.strip() if isinstance(value, str) else value
                
                # For backward compatibility, try lowercase version
                lowercase_key = key_name.lower()
                if lowercase_key in tokens:
                    value = tokens.get(lowercase_key)
                    return value.strip() if isinstance(value, str) else value
                
                # Handle specific legacy mappings
                legacy_mappings = {
                    'OURA_TOKEN': 'oura_token',
                    'OPENAI_API_KEY': 'openai_key'
                }
                
                if key_name in legacy_mappings:
                    legacy_key = legacy_mappings[key_name]
                    if legacy_key in tokens:
                        value = tokens.get(legacy_key)
                        return value.strip() if isinstance(value, str) else value
                        
    except (FileNotFoundError, json.JSONDecodeError, KeyError):
        pass
    
    # 3. Not found in any location
    return None

def set_api_key(key_name: str, key_value: str, prefer_env: bool = True) -> bool:
    """
    Set API key with hybrid storage approach.
    
    Args:
        key_name (str): Name of the API key
        key_value (str): The API key value
        prefer_env (bool): Whether to prefer environment variables
        
    Returns:
        bool: True if successfully stored, False otherwise
    """
    success = False
    
    # Try to store in local file for development environments
    try:
        # Load existing tokens
        tokens = {}
        if os.path.exists(LOCAL_TOKENS_FILE):
            with open(LOCAL_TOKENS_FILE, 'r') as f:
                tokens = json.load(f)
        
        # Update with new key
        tokens[key_name] = key_value
        
        # Save back to file
        with open(LOCAL_TOKENS_FILE, 'w') as f:
            json.dump(tokens, f, indent=2)
        
        success = True
    except Exception as e:
        print(f"Warning: Could not save to local file: {e}")
    
    return success

def list_available_keys() -> Dict[str, str]:
    """
    List all available API keys and their sources.
    
    Returns:
        dict: Dictionary mapping key names to their sources
    """
    keys_info = {}
    
    # Check common API key names
    common_keys = [
        'OURA_TOKEN', 'OPENAI_API_KEY', 'ANTHROPIC_API_KEY', 
        'FITBIT_CLIENT_ID', 'FITBIT_CLIENT_SECRET',
        'APPLE_HEALTH_TOKEN', 'WHOOP_TOKEN'
    ]
    
    for key_name in common_keys:
        # Check environment variables
        if os.environ.get(key_name):
            keys_info[key_name] = "Environment Variable"
        else:
            # Check local file
            try:
                if os.path.exists(LOCAL_TOKENS_FILE):
                    with open(LOCAL_TOKENS_FILE, 'r') as f:
                        tokens = json.load(f)
                        if tokens.get(key_name):
                            keys_info[key_name] = "Local File"
            except:
                pass
    
    return keys_info

def migrate_to_environment() -> Dict[str, Any]:
    """
    Help migrate keys from local file to environment variables.
    Provides instructions for manual migration.
    
    Returns:
        dict: Migration status and instructions
    """
    migration_info = {
        "status": "ready_for_migration",
        "local_keys": [],
        "instructions": []
    }
    
    # Check what keys exist in local file
    try:
        if os.path.exists(LOCAL_TOKENS_FILE):
            with open(LOCAL_TOKENS_FILE, 'r') as f:
                tokens = json.load(f)
                migration_info["local_keys"] = list(tokens.keys())
    except:
        migration_info["status"] = "no_local_file"
        return migration_info
    
    if migration_info["local_keys"]:
        migration_info["instructions"] = [
            "To migrate to Replit Secrets:",
            "1. Go to your Replit project",
            "2. Click on 'Secrets' in the left sidebar",
            "3. Add each key as a new secret:",
            *[f"   - Key: {key}, Value: [your {key} value]" for key in migration_info["local_keys"]],
            "4. Restart your application",
            "5. Keys will be automatically detected from environment"
        ]
    else:
        migration_info["status"] = "no_keys_to_migrate"
    
    return migration_info

def get_storage_status() -> Dict[str, Any]:
    """
    Get current storage status for debugging and setup.
    
    Returns:
        dict: Current storage configuration and status
    """
    status = {
        "environment_keys": [],
        "local_file_keys": [],
        "local_file_exists": os.path.exists(LOCAL_TOKENS_FILE),
        "replit_environment": "REPL_ID" in os.environ,
        "recommendations": []
    }
    
    # Check environment variables
    common_keys = ['OURA_TOKEN', 'OPENAI_API_KEY', 'ANTHROPIC_API_KEY']
    for key in common_keys:
        if os.environ.get(key):
            status["environment_keys"].append(key)
    
    # Check local file
    try:
        if os.path.exists(LOCAL_TOKENS_FILE):
            with open(LOCAL_TOKENS_FILE, 'r') as f:
                tokens = json.load(f)
                status["local_file_keys"] = list(tokens.keys())
    except:
        pass
    
    # Generate recommendations
    if status["replit_environment"] and status["local_file_keys"] and not status["environment_keys"]:
        status["recommendations"].append("Consider migrating local keys to Replit Secrets for better security")
    elif not status["replit_environment"] and not status["local_file_keys"]:
        status["recommendations"].append("Set up local .api_token.json file for development")
    elif status["environment_keys"]:
        status["recommendations"].append("Using environment variables - good security practice")
    
    return status

# Legacy compatibility functions
def load_api_token(token_name: str = "oura_token") -> Optional[str]:
    """Legacy function for backward compatibility"""
    # Try uppercase first (new format), then lowercase (old format)
    return get_api_key(token_name.upper()) or get_api_key(token_name.lower())

def save_api_token(token: str, token_name: str = "oura_token") -> bool:
    """Legacy function for backward compatibility"""
    return set_api_key(token_name.upper(), token)

def load_api_tokens() -> Dict[str, str]:
    """Legacy function for backward compatibility"""
    tokens = {}
    try:
        if os.path.exists(LOCAL_TOKENS_FILE):
            with open(LOCAL_TOKENS_FILE, 'r') as f:
                tokens = json.load(f)
    except:
        pass
    return tokens