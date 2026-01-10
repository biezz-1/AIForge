"""
Full window screenshot tool.
"""

import base64 
import os 
import tempfile 
import traceback 
from typing import Dict ,Any 

import bpy 

from ..helpers import upload_image_to_server ,process_image_for_network 
from ...utils .logger import logger 


def screenshot_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    """Take a full window screenshot."""
    import time
    from pathlib import Path

    # Use a persistent temp directory for screenshots
    temp_dir = os.path.join(tempfile.gettempdir(), "aiforge_screenshots")
    os.makedirs(temp_dir, exist_ok=True)
    
    timestamp = int(time.time())
    filename = f"screenshot_{timestamp}.png"
    temp_filepath = os.path.join(temp_dir, filename)

    bpy.ops.screen.screenshot(filepath=temp_filepath)

    if not os.path.exists(temp_filepath):
        return {"status": "error", "result": "Screenshot was not created"}

    original_size = os.path.getsize(temp_filepath)
    image_data, final_width, final_height = process_image_for_network(temp_filepath)

    # Do not delete the file
    # os.unlink(temp_filepath)

    base64_data = base64.b64encode(image_data).decode('utf-8')
    data_uri = f"data:image/png;base64,{base64_data}"

    image_id = upload_image_to_server(image_data, "screenshot", context)

    result_data = {
        "image_path": temp_filepath,
        "image_data": data_uri,
        "width": final_width,
        "height": final_height,
        "original_size_bytes": original_size,
        "size_bytes": len(image_data),
        "format": "PNG"
    }

    if context .window :
        result_data ["window_width"]=context .window .width 
        result_data ["window_height"]=context .window .height 

    if image_id :
        result_data ["image_id"]=image_id 

    return {"status":"success","result":result_data }
