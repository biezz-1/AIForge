"""
Authentication operators for AIForge 3D addon.
"""

import webbrowser

import bpy
from bpy.types import Operator

from ..api.client import api_client
from ..auth.manager import auth_manager
from ..utils.logger import logger


class VIBE4D_OT_verify_api_key(Operator):
    """Verify MiniMax API key."""
    bl_idname = "vibe4d.verify_api_key"
    bl_label = "Verify API Key"
    bl_description = "Verify MiniMax API key"
    bl_options = {'REGISTER'}

    def execute(self, context):
        try:
            api_key = context.window_manager.vibe4d_api_key.strip()

            if not api_key:
                self.report({'ERROR'}, "Please enter a valid API key")
                return {'CANCELLED'}

            logger.info("Attempting authentication with API key")
            context.window_manager.vibe4d_status = "Verifying API key..."

            # Validate API key
            success, message = api_client.validate_api_key()

            if success:
                context.window_manager.vibe4d_api_key = api_key
                context.window_manager.vibe4d_authenticated = True
                context.window_manager.vibe4d_status = "Connected (AIForge 3D)"

                auth_manager.save_auth_state(context)

                self.report({'INFO'}, "Successfully authenticated with MiniMax!")
                return {'FINISHED'}
            else:
                logger.error(f"API key authentication failed: {message}")
                context.window_manager.vibe4d_status = "Authentication failed"
                self.report({'ERROR'}, f"Authentication failed: {message}")
                return {'CANCELLED'}

        except Exception as e:
            logger.error(f"API key authentication error: {str(e)}")
            context.window_manager.vibe4d_status = "Authentication error"
            self.report({'ERROR'}, f"Authentication error: {str(e)}")
            return {'CANCELLED'}


class VIBE4D_OT_get_api_key(Operator):
    """Open MiniMax API key page."""

    bl_idname = "vibe4d.get_api_key"
    bl_label = "Get API Key"
    bl_description = "Open MiniMax website to get API key"
    bl_options = {'REGISTER'}

    def execute(self, context):
        try:
            api_url = "https://api.minimaxi.com"
            webbrowser.open(api_url)
            return {'FINISHED'}
        except Exception as e:
            self.report({'ERROR'}, f"Failed to open API page: {str(e)}")
            return {'CANCELLED'}


class VIBE4D_OT_open_discord(Operator):
    """Open Discord server."""

    bl_idname = "vibe4d.open_discord"
    bl_label = "Discord"
    bl_description = "Join AIForge 3D Discord community"
    bl_options = {'REGISTER'}

    def execute(self, context):
        try:
            discord_url = "https://discord.gg/dXAN23NwkM"
            webbrowser.open(discord_url)
            return {'FINISHED'}

        except Exception as e:
            self.report({'ERROR'}, f"Failed to open Discord: {str(e)}")
            return {'CANCELLED'}


class VIBE4D_OT_open_website(Operator):
    bl_idname = "vibe4d.open_website"
    bl_label = "Website"
    bl_description = "Visit AIForge 3D official website"
    bl_options = {'REGISTER'}

    def execute(self, context):
        try:
            website_url = "https://vibe4d.com"
            webbrowser.open(website_url)
            return {'FINISHED'}

        except Exception as e:
            self.report({'ERROR'}, f"Failed to open website: {str(e)}")
            return {'CANCELLED'}


class VIBE4D_OT_logout(Operator):
    bl_idname = "vibe4d.logout"
    bl_label = "Logout"
    bl_description = "Logout and clear authentication data"
    bl_options = {'REGISTER'}

    def execute(self, context):
        try:
            auth_manager.clear_auth_state(context)
            context.window_manager.vibe4d_status = "Ready"
            return {'FINISHED'}

        except Exception as e:
            self.report({'ERROR'}, f"Logout failed: {str(e)}")
            return {'CANCELLED'}


classes = [
    VIBE4D_OT_verify_api_key,
    VIBE4D_OT_get_api_key,
    VIBE4D_OT_open_discord,
    VIBE4D_OT_open_website,
    VIBE4D_OT_logout,
]
