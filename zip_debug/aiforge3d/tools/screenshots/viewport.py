"""
Viewport screenshot tool.
"""

import base64 
import os 
import tempfile 
import traceback 
from typing import Dict ,Any 

import bpy 

from ..helpers import upload_image_to_server ,process_image_for_network 
from ...utils .logger import logger 


def viewport_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    """Take a viewport screenshot with optional shading mode."""
    shading_mode =arguments .get ("shading_mode",None )

    if not hasattr (context ,'screen')or not context .screen :
        return {"status":"error","result":"No screen context available"}

    view3d_area =next ((area for area in context .screen .areas if area .type =='VIEW_3D'),None )
    if not view3d_area :
        return {"status":"error","result":"No active 3D viewport found"}

    space_3d =next ((space for space in view3d_area .spaces if space .type =='VIEW_3D'),None )
    if not space_3d :
        return {"status":"error","result":"No 3D viewport space found"}

    scene =context .scene 
    original_filepath =scene .render .filepath 
    original_res_x =scene .render .resolution_x 
    original_res_y =scene .render .resolution_y 
    original_res_percentage =scene .render .resolution_percentage 
    original_file_format =scene .render .image_settings .file_format 
    original_engine =scene .render .engine 

    temp_file =tempfile .NamedTemporaryFile (suffix ='.png',delete =False )
    temp_filepath =temp_file .name 
    temp_file .close ()

    try :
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
            return {"status":"error","result":"Viewport render was not created"}

        original_size =os .path .getsize (temp_filepath )
        image_data ,final_width ,final_height =process_image_for_network (temp_filepath )

        os .unlink (temp_filepath )

        base64_data =base64 .b64encode (image_data ).decode ('utf-8')
        data_uri =f"data:image/png;base64,{base64_data}"

        image_id =upload_image_to_server (image_data ,"viewport",context )

        result_data ={
        "image_data":data_uri ,
        "width":final_width ,
        "height":final_height ,
        "original_size_bytes":original_size ,
        "size_bytes":len (image_data ),
        "format":"PNG",
        "shading_mode":shading_mode 
        }

        if image_id :
            result_data ["image_id"]=image_id 

        return {"status":"success","result":result_data }

    finally :
        scene .render .filepath =original_filepath 
        scene .render .resolution_x =original_res_x 
        scene .render .resolution_y =original_res_y 
        scene .render .resolution_percentage =original_res_percentage 
        scene .render .image_settings .file_format =original_file_format 
        scene .render .engine =original_engine 
