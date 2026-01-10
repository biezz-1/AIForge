"""
Authentication operators for Vibe4D addon.
"""

import webbrowser 

import bpy 
from bpy .types import Operator 

from ..api .client import api_client 
from ..auth .manager import auth_manager 
from ..utils .logger import logger 


class VIBE4D_OT_verify_license (Operator ):
    bl_idname ="vibe4d.verify_license"
    bl_label ="Verify License"
    bl_description ="Verify license key"
    bl_options ={'REGISTER'}

    def execute (self ,context ):
        try :
            license_key =context .window_manager .vibe4d_license_key .strip ()

            if not license_key :
                self .report ({'ERROR'},"Please enter a valid license key")
                return {'CANCELLED'}

            logger .info ("Attempting authentication with license key")
            context .window_manager .vibe4d_status ="Verifying license..."


            success ,data_or_error =api_client .verify_license (license_key )

            if success :
                data =data_or_error 


                context .window_manager .vibe4d_user_id =data .get ("user_id","")
                context .window_manager .vibe4d_user_token =data .get ("token","")
                context .window_manager .vibe4d_user_email =data .get ("email","")
                context .window_manager .vibe4d_user_plan =data .get ("plan_id","")


                context .window_manager .vibe4d_authenticated =True 
                context .window_manager .vibe4d_status =f"Authenticated ({data.get('plan_id', 'unknown')} plan)"


                auth_manager .save_auth_state (context )


                auth_manager .update_usage_info (context )

                self .report ({'INFO'},f"Successfully authenticated! Welcome {data.get('email', 'User')}")

                return {'FINISHED'}
            else :
                error_msg =data_or_error 
                logger .error (f"License authentication failed: {error_msg}")
                context .window_manager .vibe4d_status ="Authentication failed"
                self .report ({'ERROR'},f"Authentication failed: {error_msg}")
                return {'CANCELLED'}

        except Exception as e :
            logger .error (f"License authentication error: {str(e)}")
            context .window_manager .vibe4d_status ="Authentication error"
            self .report ({'ERROR'},f"Authentication error: {str(e)}")
            return {'CANCELLED'}


class VIBE4D_OT_get_license_key (Operator ):
    bl_idname ="vibe4d.get_license_key"
    bl_label ="Get License Key"
    bl_description ="Open Gumroad page to purchase Vibe4D license"
    bl_options ={'REGISTER'}

    def execute (self ,context ):
        try :
            license_url ="https://vibe4d.gumroad.com/l/blender"
            webbrowser .open (license_url )
            return {'FINISHED'}
        except Exception as e :
            self .report ({'ERROR'},f"Failed to open license page: {str(e)}")
            return {'CANCELLED'}


class VIBE4D_OT_open_discord (Operator ):
    """Open Vibe4D Discord server."""

    bl_idname ="vibe4d.open_discord"
    bl_label ="Discord"
    bl_description ="Join Vibe4D Discord community"
    bl_options ={'REGISTER'}

    def execute (self ,context ):
        try :
            discord_url ="https://discord.gg/dXAN23NwkM"
            webbrowser .open (discord_url )
            return {'FINISHED'}

        except Exception as e :
            self .report ({'ERROR'},f"Failed to open Discord: {str(e)}")
            return {'CANCELLED'}


class VIBE4D_OT_open_website (Operator ):
    bl_idname ="vibe4d.open_website"
    bl_label ="Website"
    bl_description ="Visit Vibe4D official website"
    bl_options ={'REGISTER'}

    def execute (self ,context ):
        try :
            website_url ="https://vibe4d.ai"
            webbrowser .open (website_url )
            return {'FINISHED'}

        except Exception as e :
            self .report ({'ERROR'},f"Failed to open website: {str(e)}")
            return {'CANCELLED'}


class VIBE4D_OT_manage_subscription (Operator ):
    """Open subscription management page."""

    bl_idname ="vibe4d.manage_subscription"
    bl_label ="Manage Subscription"
    bl_description ="Open subscription management page"
    bl_options ={'REGISTER'}

    def execute (self ,context ):
        try :
            subscription_url ="https://vibe4d.gumroad.com/l/blender"

            logger .info ("Opening subscription management page")
            webbrowser .open (subscription_url )

            self .report ({'INFO'},"Subscription management page opened in browser")
            return {'FINISHED'}

        except Exception as e :
            logger .error (f"Failed to open subscription page: {str(e)}")
            self .report ({'ERROR'},f"Failed to open subscription page: {str(e)}")
            return {'CANCELLED'}


class VIBE4D_OT_logout (Operator ):
    bl_idname ="vibe4d.logout"
    bl_label ="Logout"
    bl_description ="Logout and clear authentication data"
    bl_options ={'REGISTER'}

    def execute (self ,context ):
        try :
            auth_manager .clear_auth_state (context )
            context .window_manager .vibe4d_status ="Ready"
            return {'FINISHED'}

        except Exception as e :
            self .report ({'ERROR'},f"Logout failed: {str(e)}")
            return {'CANCELLED'}



classes =[
VIBE4D_OT_verify_license ,
VIBE4D_OT_get_license_key ,
VIBE4D_OT_open_discord ,
VIBE4D_OT_open_website ,
VIBE4D_OT_manage_subscription ,
VIBE4D_OT_logout ,
]
