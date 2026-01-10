import base64 
import os 
import tempfile 
from typing import Dict ,Any 

import bpy 

from ..helpers import upload_image_to_server ,process_image_for_network 
from ...utils .logger import logger 


def capture_camera_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    camera_name =arguments .get ("camera")
    frame =arguments .get ("frame")
    shading =arguments .get ("shading","MATERIAL")

    scene =context .scene 

    if camera_name :
        camera =bpy .data .objects .get (camera_name )
        if not camera :
            return {"status":"error","result":f"Camera '{camera_name}' not found"}
        if camera .type !='CAMERA':
            return {"status":"error","result":f"Object '{camera_name}' is not a camera"}
    else :
        camera =scene .camera 
        if not camera :
            return {"status":"error","result":"No active camera in scene. Specify camera name or set an active camera."}

    original_camera =scene .camera 
    original_frame =scene .frame_current 
    original_filepath =scene .render .filepath 
    original_engine =scene .render .engine 
    original_file_format =scene .render .image_settings .file_format 

    temp_file =tempfile .NamedTemporaryFile (suffix ='.png',delete =False )
    temp_filepath =temp_file .name 
    temp_file .close ()

    try :
        scene .camera =camera 

        if frame is not None :
            scene .frame_set (frame )

        scene .render .filepath =temp_filepath 
        scene .render .image_settings .file_format ='PNG'

        if shading =='WIREFRAME':
            scene .render .engine ='BLENDER_WORKBENCH'
            scene .display .shading .light ='FLAT'
            scene .display .shading .color_type ='SINGLE'
        elif shading =='SOLID':
            scene .render .engine ='BLENDER_WORKBENCH'
            scene .display .shading .light ='STUDIO'
            scene .display .shading .color_type ='MATERIAL'
        elif shading in ('MATERIAL','RENDERED'):
            if scene .render .engine =='BLENDER_WORKBENCH':
                scene .render .engine ='BLENDER_EEVEE_NEXT'

        bpy .ops .render .opengl (write_still =True )

        if not os .path .exists (temp_filepath ):
            return {"status":"error","result":"Capture failed"}

        original_size =os .path .getsize (temp_filepath )
        image_data ,final_width ,final_height =process_image_for_network (temp_filepath )

        os .unlink (temp_filepath )

        base64_data =base64 .b64encode (image_data ).decode ('utf-8')
        data_uri =f"data:image/png;base64,{base64_data}"

        image_id =upload_image_to_server (image_data ,"camera_capture",context )

        result_data ={
        "image_data":data_uri ,
        "width":final_width ,
        "height":final_height ,
        "camera":camera .name ,
        "frame":frame if frame is not None else original_frame ,
        "original_size_bytes":original_size ,
        "size_bytes":len (image_data ),
        "shading":shading ,
        }

        if image_id :
            result_data ["image_id"]=image_id 

        return {"status":"success","result":result_data }

    finally :
        scene .camera =original_camera 
        scene .render .filepath =original_filepath 
        scene .render .engine =original_engine 
        scene .render .image_settings .file_format =original_file_format 
        if frame is not None :
            scene .frame_set (original_frame )
