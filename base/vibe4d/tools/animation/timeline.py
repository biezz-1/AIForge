import bpy 
from typing import Dict ,Any 

def set_frame_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    frame =arguments ['frame']

    context .scene .frame_set (frame )

    return {"status":"success","result":f"Set current frame to {frame}"}

def set_frame_range_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    frame_start =arguments ['frame_start']
    frame_end =arguments ['frame_end']

    context .scene .frame_start =frame_start 
    context .scene .frame_end =frame_end 

    return {"status":"success","result":f"Set frame range to {frame_start}-{frame_end}"}

def set_fps_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    fps =arguments ['fps']

    context .scene .render .fps =fps 
    context .scene .render .fps_base =arguments .get ('fps_base',1.0 )

    return {"status":"success","result":f"Set FPS to {fps}"}

