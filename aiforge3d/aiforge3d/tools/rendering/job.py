from dataclasses import dataclass ,field 
from enum import Enum 
from typing import Optional ,Callable ,Dict ,Any 
import time 

import bpy 


class RenderStatus (Enum ):
    """Status of a render job."""
    STARTING ="starting"
    RENDERING ="rendering"
    COMPLETE ="complete"
    CANCELLED ="cancelled"
    ERROR ="error"


@dataclass 
class RenderJob :
    """Represents a single render operation with all its state and metadata."""

    render_id :str 
    scene :bpy .types .Scene 
    camera :bpy .types .Object 
    output_path :str 
    status :RenderStatus 
    start_time :float =field (default_factory =time .time )


    original_camera :Optional [bpy .types .Object ]=None 
    original_filepath :str =""
    original_file_format :str ="PNG"


    on_complete :Optional [Callable [[Dict [str ,Any ]],None ]]=None 
    on_error :Optional [Callable [[str ],None ]]=None 


    use_temp_file :bool =True 


    result_data :Optional [Dict [str ,Any ]]=None 

    def is_active (self )->bool :
        """Check if this job is currently active."""
        return self .status in [RenderStatus .STARTING ,RenderStatus .RENDERING ]

    def is_complete (self )->bool :
        """Check if this job has completed successfully."""
        return self .status ==RenderStatus .COMPLETE 

    def get_render_time (self )->float :
        """Get elapsed time since render started."""
        return time .time ()-self .start_time 

