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
        For MiniMax, we store the API key and validate it on startup.
        """
        is_already_authenticated = getattr(context.window_manager, 'vibe4d_authenticated', False)

        if is_already_authenticated:
            if not self.is_initialized:
                self.is_initialized = True
            return True

        if self.is_initialized:
            try:
                credentials = secure_storage.load_credentials()
                if credentials:
                    api_key = credentials.get("api_key", "")

                    if api_key:
                        context.window_manager.vibe4d_authenticated = True
                        context.window_manager.vibe4d_api_key = api_key
                        context.window_manager.vibe4d_user_email = credentials.get("email", "")
                        context.window_manager.vibe4d_status = "Connected (AIForge 3D)"
                        return True
            except Exception as e:
                logger.debug(f"Failed to restore auth from saved credentials: {str(e)}")

            return False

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

            current_time = time.time()
            time_since_last_validation = current_time - self.last_validation_time

            if time_since_last_validation < self.validation_interval:
                # Use cached credentials
                context.window_manager.vibe4d_authenticated = True
                context.window_manager.vibe4d_api_key = api_key
                context.window_manager.vibe4d_user_email = credentials.get("email", "")
                context.window_manager.vibe4d_status = "Connected (AIForge 3D)"
                self.is_initialized = True
                return True

            # Validate API key
            is_valid, message = api_client.validate_api_key(api_key=api_key)

            if is_valid:
                context.window_manager.vibe4d_authenticated = True
                context.window_manager.vibe4d_api_key = api_key
                context.window_manager.vibe4d_user_email = credentials.get("email", "")
                context.window_manager.vibe4d_status = "Connected (AIForge 3D)"
                self.last_validation_time = current_time
                self.is_initialized = True
                return True
            else:
                logger.warning(f"API key validation failed: {message}")
                secure_storage.clear_credentials()
                self._clear_auth_state(context)
                self.is_initialized = True
                return False

        except Exception as e:
            logger.error(f"Authentication initialization failed: {str(e)}")
            self._clear_auth_state(context)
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
