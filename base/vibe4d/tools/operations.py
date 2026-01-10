"""
General scene operations tools.
"""

from typing import Dict ,Any 
import bpy 

from ..utils .logger import logger 


def _safe_undo ()->bool :
    """Safely perform undo without crashing."""
    try :
        if not bpy .context .window :
            return False 
        bpy .ops .ed .undo ()
        return True 
    except Exception :
        return False 


def undo_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    """Undo the last operation in Blender."""
    steps =arguments .get ("steps",1 )

    if not isinstance (steps ,int )or steps <1 :
        return {"status":"error","result":"steps must be a positive integer"}

    if steps >256 :
        return {"status":"error","result":"steps cannot exceed 256"}

    successful_steps =0 
    for _ in range (steps ):
        if _safe_undo ():
            successful_steps +=1 
        else :
            break 

    if successful_steps ==0 :
        return {"status":"error","result":"No undo steps available or undo failed"}

    result_msg =f"Undone {successful_steps} step{'s' if successful_steps > 1 else ''}"
    logger .info (result_msg )

    return {"status":"success","result":result_msg }

