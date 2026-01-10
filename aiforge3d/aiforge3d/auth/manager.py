"""
Authentication manager for MiniMax API.
Simplified to use API key directly instead of token-based auth.
"""

import time
import bpy

from ..api.client import api_client
from ..utils.logger import logger
from ..utils.storage import secure_storage


class AuthManager:
    def __init__(self):
        self.is_initialized = False
        self.last_validation_time = 0
        self.validation_interval = 3600  # 1 hour for API key validation

    def initialize_auth(self, context) -> bool:
        """
        Initialize authentication state.
        For MiniMax, we store the API key and validate it only when needed.
        """
        is_already_authenticated = getattr(context.window_manager, 'vibe4d_authenticated', False)

        if is_already_authenticated:
            if not self.is_initialized:
                self.is_initialized = True
            return True

        try:
            credentials = secure_storage.load_credentials()

            if not credentials:
                self.is_initialized = True
                return False

            api_key = credentials.get("api_key", "")

            if not api_key:
                logger.warning("Invalid saved credentials - missing API key")
                self.is_initialized = True
                return False

            # LAZY VALIDATION: Just set the data from storage.
            # Don't validate against server on startup to avoid blocking or accidental deletion on offline.
            context.window_manager.vibe4d_authenticated = True
            context.window_manager.vibe4d_api_key = api_key
            context.window_manager.vibe4d_user_id = "minimax_user"
            context.window_manager.vibe4d_user_token = api_key
            context.window_manager.vibe4d_user_email = credentials.get("email", "")
            context.window_manager.vibe4d_status = "Connected (Cached)"
            
            self.is_initialized = True
            logger.info("Restored authentication from local storage (Lazy Validation)")
            return True

        except Exception as e:
            logger.error(f"Authentication initialization failed: {str(e)}")
            self.is_initialized = True
            return False

    def save_auth_state(self, context) -> bool:
        """Save current authentication state to persistent storage."""
        try:
            if not context.window_manager.vibe4d_authenticated:
                return False

            api_key = getattr(context.window_manager, 'vibe4d_api_key', '')
            email = getattr(context.window_manager, 'vibe4d_user_email', '')

            if not api_key:
                logger.warning("Cannot save auth state - missing API key")
                return False

            return secure_storage.save_credentials(api_key=api_key, email=email)

        except Exception as e:
            logger.error(f"Failed to save auth state: {str(e)}")
            return False

    def clear_auth_state(self, context) -> bool:
        """Clear authentication state."""
        try:
            secure_storage.clear_credentials()
            self._clear_auth_state(context)
            self.last_validation_time = 0
            return True

        except Exception as e:
            logger.error(f"Failed to clear auth state: {str(e)}")
            return False

    def reset_auth_manager(self):
        """Reset auth manager state."""
        self.is_initialized = False
        self.last_validation_time = 0
        logger.debug("Auth manager state reset")

    def _clear_auth_state(self, context):
        """Clear authentication state in window manager."""
        context.window_manager.vibe4d_authenticated = False
        context.window_manager.vibe4d_api_key = ""
        context.window_manager.vibe4d_user_email = ""
        context.window_manager.vibe4d_status = "Ready"
        context.window_manager.vibe4d_network_error = False

    def _store_user_data(self, context, api_key: str, email: str = ""):
        """Store user data from successful authentication."""
        context.window_manager.vibe4d_authenticated = True
        context.window_manager.vibe4d_api_key = api_key
        context.window_manager.vibe4d_user_email = email
        context.window_manager.vibe4d_status = "Connected (AIForge 3D)"

        logger.info(f"User authenticated with AIForge 3D (MiniMax)")

    def get_api_key(self, context) -> str:
        """Get the stored API key."""
        if not context.window_manager.vibe4d_authenticated:
            return ""
        return getattr(context.window_manager, 'vibe4d_api_key', '')

    def is_authenticated(self, context) -> bool:
        """Check if user is authenticated."""
        if not context.window_manager.vibe4d_authenticated:
            return False

        api_key = getattr(context.window_manager, 'vibe4d_api_key', '')
        return bool(api_key)

    def get_user_info(self, context) -> dict:
        """Get user information."""
        if not self.is_authenticated(context):
            return None

        return {
            'api_key': getattr(context.window_manager, 'vibe4d_api_key', ''),
            'email': getattr(context.window_manager, 'vibe4d_user_email', '')
        }

    def logout(self, context):
        """Logout and clear authentication data."""
        logger.info("Logging out user")

        context.window_manager.vibe4d_authenticated = False
        context.window_manager.vibe4d_api_key = ""
        context.window_manager.vibe4d_user_email = ""
        context.window_manager.vibe4d_status = "Ready"
        context.window_manager.vibe4d_network_error = False


# Singleton instance
auth_manager = AuthManager()
