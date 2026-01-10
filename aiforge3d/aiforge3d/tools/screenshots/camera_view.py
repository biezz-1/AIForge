"""
Camera view screenshot tool.
"""

import base64 
import os 
import tempfile 
from typing import Dict ,Any 

import bpy 

from ..helpers import upload_image_to_server ,process_image_for_network 
from ...utils .logger import logger 


def camera_view_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    """Take a screenshot from camera view with optional frame and shading mode."""
    camera_name =arguments .get ("camera_name",None )
    frame =arguments .get ("frame",None )
    shading_mode =arguments .get ("shading_mode",None )

    scene =context .scene 
    camera =scene .camera 

    if camera_name :
        camera =bpy .data .objects .get (camera_name )
        if not camera :
            return {"status":"error","result":f"Camera '{camera_name}' not found"}
        if camera .type !='CAMERA':
            return {"status":"error","result":f"Object '{camera_name}' is not a camera (type: {camera.type})"}
    elif not camera :
        return {"status":"error","result":"No active camera in scene and no camera_name provided"}

    original_camera =scene .camera 
    original_frame =scene .frame_current 
    original_filepath =scene .render .filepath 
    original_res_x =scene .render .resolution_x 
    original_res_y =scene .render .resolution_y 
    original_res_percentage =scene .render .resolution_percentage 
    original_file_format =scene .render .image_settings .file_format 

    import time
    
    # Use a persistent temp directory for screenshots
    temp_dir = os.path.join(tempfile.gettempdir(), "aiforge_screenshots")
    os.makedirs(temp_dir, exist_ok=True)
    
    timestamp = int(time.time())
    filename = f"camera_{timestamp}.png"
    temp_filepath = os.path.join(temp_dir, filename)

    try :
        scene .camera =camera 

        if frame is not None :
            scene .frame_set (frame )

        scene .render .filepath =temp_filepath 
        scene .render .image_settings .file_format ='PNG'

        if shading_mode =='WIREFRAME':
            scene .render .engine ='BLENDER_WORKBENCH'
            scene .display .shading .light ='FLAT'
            scene .display .shading .color_type ='SINGLE'
            scene .display .shading .wireframe_color_type ='OBJECT'
        elif shading_mode =='SOLID':
            scene .render .engine ='BLENDER_WORKBENCH'
            scene .display .shading .light ='STUDIO'
            scene .display .shading .color_type ='MATERIAL'
        elif shading_mode =='MATERIAL'or shading_mode =='RENDERED':
            if scene .render .engine =='BLENDER_WORKBENCH':
                scene .render .engine ='BLENDER_EEVEE_NEXT'

        bpy .ops .render .opengl (write_still =True )

        if not os .path .exists (temp_filepath ):
            return {"status":"error","result":"Render was not created"}

        original_size =os .path .getsize (temp_filepath )
        image_data ,final_width ,final_height =process_image_for_network (temp_filepath )

        # os .unlink (temp_filepath )

        base64_data =base64 .b64encode (image_data ).decode ('utf-8')
        data_uri =f"data:image/png;base64,{base64_data}"

        image_id =upload_image_to_server (image_data ,"camera_view",context )

        result_data ={
        "image_path": temp_filepath,
        "image_data":data_uri ,
        "width":final_width ,
        "height":final_height ,
        "camera_name":camera .name ,
        "frame":frame if frame is not None else original_frame ,
        "original_size_bytes":original_size ,
        "size_bytes":len (image_data ),
        "format":"PNG",
        "shading_mode":shading_mode 
        }

        if image_id :
            result_data ["image_id"]=image_id 

        return {"status":"success","result":result_data }

    finally :
        scene .camera =original_camera 
        scene .render .filepath =original_filepath 
        scene .render .resolution_x =original_res_x 
        scene .render .resolution_y =original_res_y 
        scene .render .resolution_percentage =original_res_percentage 
        scene .render .image_settings .file_format =original_file_format 
        if frame is not None :
            scene .frame_set (original_frame )
