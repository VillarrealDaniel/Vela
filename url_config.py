"""
URL Configuration Manager for Teacher Stress Monitor
Handles automatic URL detection across development and production environments
"""

import os
import streamlit as st
from typing import Optional

class URLConfig:
    """Manages URL configuration for different deployment environments"""
    
    @staticmethod
    def get_app_url() -> str:
        """
        Get the current application URL automatically
        Works for Replit, Streamlit Cloud, and custom deployments
        """
        # Check for explicit override first
        if override_url := os.environ.get('APP_URL'):
            return override_url.rstrip('/')
        
        # Replit deployment detection
        if replit_domain := os.environ.get('REPLIT_DEV_DOMAIN'):
            # Production Replit deployment
            return f"https://{replit_domain}"
        
        # Alternative Replit variables
        if repl_slug := os.environ.get('REPL_SLUG'):
            if repl_owner := os.environ.get('REPL_OWNER'):
                return f"https://{repl_slug}.{repl_owner}.repl.co"
        
        # Streamlit Cloud detection
        if st_url := os.environ.get('STREAMLIT_SERVER_BASE_URL'):
            return st_url.rstrip('/')
        
        # Heroku detection
        if heroku_app := os.environ.get('HEROKU_APP_NAME'):
            return f"https://{heroku_app}.herokuapp.com"
        
        # Railway detection
        if railway_url := os.environ.get('RAILWAY_STATIC_URL'):
            return railway_url.rstrip('/')
        
        # Vercel detection
        if vercel_url := os.environ.get('VERCEL_URL'):
            return f"https://{vercel_url}"
        
        # Default to localhost for development
        return "http://localhost:5000"
    
    @staticmethod
    def get_auth_redirect_url() -> str:
        """Get the URL for authentication redirects"""
        base_url = URLConfig.get_app_url()
        return f"{base_url}/auth/callback"
    
    @staticmethod
    def is_production() -> bool:
        """Check if running in production environment"""
        base_url = URLConfig.get_app_url()
        return not base_url.startswith("http://localhost")
    
    @staticmethod
    def get_websocket_url() -> Optional[str]:
        """Get WebSocket URL for real-time features"""
        base_url = URLConfig.get_app_url()
        if base_url.startswith("https://"):
            return base_url.replace("https://", "wss://")
        elif base_url.startswith("http://"):
            return base_url.replace("http://", "ws://")
        return None

# Global instance for easy access
url_config = URLConfig()