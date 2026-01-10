import platform 
from typing import Dict ,Any 

import bpy 

from ..query import scene_query_engine 


def scene_context_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    """Get information about the current scene context."""
    selected_objects =[obj .name for obj in context .selected_objects ]
    active_object =context .active_object .name if context .active_object else None 
    current_file_path =bpy .data .filepath if bpy .data .filepath else None 

    info ={
    "scene_name":context .scene .name ,
    "selected_objects":selected_objects ,
    "active_object":active_object ,
    "current_frame":context .scene .frame_current ,
    "current_file_path":current_file_path ,
    "os":platform .system ()
    }

    return {"status":"success","result":info }


def query_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    """Execute a scene query using the query engine."""
    query =arguments .get ("sql",arguments .get ("expr",""))
    if not query :
        return {"status":"error","result":"No query provided"}

    limit =arguments .get ("limit",128 )
    result =scene_query_engine .execute_query (query ,limit ,context )

    return {"status":"success","result":result }

