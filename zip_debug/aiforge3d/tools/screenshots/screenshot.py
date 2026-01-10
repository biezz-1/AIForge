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
    temp_file =tempfile .NamedTemporaryFile (suffix ='.png',delete =False )
    temp_filepath =temp_file .name 
    temp_file .close ()

    bpy .ops .screen .screenshot (filepath =temp_filepath )

    if not os .path .exists (temp_filepath ):
        return {"status":"error","result":"Screenshot was not created"}

    original_size =os .path .getsize (temp_filepath )
    image_data ,final_width ,final_height =process_image_for_network (temp_filepath )

    os .unlink (temp_filepath )

    base64_data =base64 .b64encode (image_data ).decode ('utf-8')
    data_uri =f"data:image/png;base64,{base64_data}"

    image_id =upload_image_to_server (image_data ,"screenshot",context )

    result_data ={
    "image_data":data_uri ,
    "width":final_width ,
    "height":final_height ,
    "original_size_bytes":original_size ,
    "size_bytes":len (image_data ),
    "format":"PNG"
    }

    if context .window :
        result_data ["window_width"]=context .window .width 
        result_data ["window_height"]=context .window .height 

    if image_id :
        result_data ["image_id"]=image_id 

    return {"status":"success","result":result_data }
