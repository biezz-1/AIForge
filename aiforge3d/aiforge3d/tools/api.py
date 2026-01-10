from typing import Dict ,Any ,Optional 
import bpy 
from .manager import tools_manager 

def query_scene (expr :str ,limit :int =512 )->Dict [str ,Any ]:
    return tools_manager .handle_tool_call ("query_scene",{
    "expr":expr ,
    "limit":limit ,
    })

def execute_code (code :str )->Dict [str ,Any ]:
    return tools_manager .handle_tool_call ("execute_code",{
    "code":code 
    })

def viewport (shading_mode :str =None )->Dict [str ,Any ]:
    return tools_manager .handle_tool_call ("screenshot_viewport",{
    "shading_mode":shading_mode ,
    })

def render ()->Dict [str ,Any ]:
    return tools_manager .handle_tool_call ("render",{})

def get_scene_context ()->Dict [str ,Any ]:
    return tools_manager .handle_tool_call ("scene_context",{})

def screenshot_object (object_name :str )->Any :
    return tools_manager .handle_tool_call ("screenshot_object",{
    "object_name":object_name ,
    })

def screenshot ()->Any :
    return tools_manager .handle_tool_call ("screenshot",{})

def screenshot_viewport ()->Any :
    return tools_manager .handle_tool_call ("screenshot_viewport",{})

def undo (steps :int =1 )->Dict [str ,Any ]:
    return tools_manager .handle_tool_call ("undo",{
    "steps":steps ,
    })

