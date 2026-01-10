"""
Code execution operators for AIForge 3D addon.
"""

import bpy 
from bpy .types import Operator 

from ..tools .execution .executor import code_executor 
from ..utils .logger import logger 


class VIBE4D_OT_accept_execution (Operator ):
    bl_idname ="vibe4d.accept_execution"
    bl_label ="Accept Execution"
    bl_description ="Accept the executed code and keep changes"
    bl_options ={'REGISTER','UNDO'}

    def execute (self ,context ):
        try :
            success =code_executor .accept_execution (context )
            if success :
                self .report ({'INFO'},"Execution accepted")
                return {'FINISHED'}
            else :
                self .report ({'WARNING'},"No execution to accept")
                return {'CANCELLED'}
        except Exception as e :
            logger .error (f"Failed to accept execution: {str(e)}")
            self .report ({'ERROR'},f"Failed to accept execution: {str(e)}")
            return {'CANCELLED'}


class VIBE4D_OT_reject_execution (Operator ):
    bl_idname ="vibe4d.reject_execution"
    bl_label ="Reject Execution"
    bl_description ="Reject the executed code and undo changes"
    bl_options ={'REGISTER','UNDO'}

    def execute (self ,context ):
        try :
            success =code_executor .reject_execution (context )
            if success :
                self .report ({'INFO'},"Execution rejected and changes rolled back")
                return {'FINISHED'}
            else :
                self .report ({'WARNING'},"No execution to reject")
                return {'CANCELLED'}
        except Exception as e :
            logger .error (f"Failed to reject execution: {str(e)}")
            self .report ({'ERROR'},f"Failed to reject execution: {str(e)}")
            return {'CANCELLED'}


classes =[
VIBE4D_OT_accept_execution ,
VIBE4D_OT_reject_execution ,
]
