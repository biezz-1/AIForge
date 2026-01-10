"""
Object screenshot tool - renders isolated object.
"""

import base64 
import math 
import os 
import tempfile 
from typing import Dict ,Any ,Optional ,Tuple 

import bpy 
from mathutils import Quaternion 

from ..helpers import (
get_target_object ,
frame_camera_corner ,
pick_resolution ,
process_image_for_network ,
upload_image_to_server ,
ANALYSIS_SUN_ENERGY ,
ANALYSIS_SUN_YAW_DEG ,
ANALYSIS_SUN_PITCH_DEG ,
TEMP_CAMERA_DATA_NAME ,
TEMP_CAMERA_OBJECT_NAME ,
TEMP_SUN_DATA_NAME ,
TEMP_SUN_OBJECT_NAME ,
TEMP_COLLECTION_NAME ,
TEMP_LAYER_NAME 
)
from ...utils .logger import logger 


def object_screenshot_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    """Take a screenshot of an isolated object."""
    object_name =arguments .get ("object_name")
    if not object_name :
        return {"status":"error","result":"object_name is required"}

    target_object =bpy .data .objects .get (object_name )
    if not target_object :
        return {"status":"error","result":f"Object '{object_name}' not found in scene"}

    if target_object .type !='MESH':
        return {"status":"error","result":f"Object '{object_name}' is not a mesh object (type: {target_object.type})"}

    result =render_object_isolated (target_object )
    if result is None :
        return {"status":"error","result":f"Failed to render object '{object_name}'"}

    image_path, image_data ,final_width ,final_height ,original_size =result 

    base64_data =base64 .b64encode (image_data ).decode ('utf-8')
    data_uri =f"data:image/png;base64,{base64_data}"

    image_id =upload_image_to_server (image_data ,"object_screenshot",context )

    result_data ={
    "image_path": image_path,
    "image_data":data_uri ,
    "width":final_width ,
    "height":final_height ,
    "original_size_bytes":original_size ,
    "size_bytes":len (image_data ),
    "format":"PNG"
    }
    if image_id :
        result_data ["image_id"]=image_id 

    return {"status":"success","result":result_data }


def render_object_isolated (target )->Optional [Tuple [str, bytes ,int ,int ,int ]]:
    """Render an isolated object with temporary camera and lighting."""
    import time
    
    # Use a persistent temp directory
    temp_dir = os.path.join(tempfile.gettempdir(), "aiforge_screenshots")
    os.makedirs(temp_dir, exist_ok=True)
    
    timestamp = int(time.time())
    filename = f"object_{timestamp}.png"
    filepath = os.path.join(temp_dir, filename)

    obj =get_target_object (target )

    scn =bpy .context .scene 
    win =bpy .context .window 

    cache ={
    "view_layer":win .view_layer ,
    "camera":scn .camera ,
    "engine":scn .render .engine ,
    "filepath":scn .render .filepath ,
    "film_transparent":scn .render .film_transparent ,
    "res_x":scn .render .resolution_x ,
    "res_y":scn .render .resolution_y ,
    "world_use_nodes":scn .world .use_nodes if scn .world else None ,
    "objects_hide_render":{o :o .hide_render for o in bpy .data .objects },
    }

    cam_data =bpy .data .cameras .new (TEMP_CAMERA_DATA_NAME )
    cam_obj =bpy .data .objects .new (TEMP_CAMERA_OBJECT_NAME ,cam_data )

    sun_data =bpy .data .lights .new (TEMP_SUN_DATA_NAME ,type ='SUN')
    sun_data .energy =ANALYSIS_SUN_ENERGY 
    sun_obj =bpy .data .objects .new (TEMP_SUN_OBJECT_NAME ,sun_data )

    iso_col =bpy .data .collections .new (TEMP_COLLECTION_NAME )
    scn .collection .children .link (iso_col )
    for o in (obj ,cam_obj ,sun_obj ):
        iso_col .objects .link (o )

    iso_layer =scn .view_layers .new (name =TEMP_LAYER_NAME )

    def _recursive_exclude (lc :bpy .types .LayerCollection ,keep :bpy .types .Collection ):
        lc .exclude =(lc .collection is not keep )
        for child in lc .children :
            _recursive_exclude (child ,keep )

    _recursive_exclude (iso_layer .layer_collection ,iso_col )

    res_x ,res_y =pick_resolution (obj )

    try :
        scn .render .engine ='BLENDER_EEVEE_NEXT'
        scn .render .film_transparent =True 
        scn .render .filepath =filepath 
        scn .render .resolution_x ,scn .render .resolution_y =res_x ,res_y 

        frame_camera_corner (cam_obj ,obj )

        cam_quat =cam_obj .rotation_euler .to_quaternion ()
        sun_orient =(
        Quaternion ((0 ,0 ,1 ),math .radians (ANALYSIS_SUN_YAW_DEG ))@
        Quaternion ((1 ,0 ,0 ),math .radians (ANALYSIS_SUN_PITCH_DEG ))@
        cam_quat 
        )
        sun_obj .location =cam_obj .location 
        sun_obj .rotation_euler =sun_orient .to_euler ()

        win .view_layer =iso_layer 
        scn .camera =cam_obj 

        for o in bpy .data .objects :
            if o not in (obj ,cam_obj ,sun_obj ):
                o .hide_render =True 

        if scn .world :
            scn .world .use_nodes =False 

        bpy .ops .render .render (write_still =True ,use_viewport =False )

        original_size =os .path .getsize (filepath )
        image_data ,final_width ,final_height =process_image_for_network (filepath )

        # os .unlink (filepath )

        return filepath, image_data ,final_width ,final_height ,original_size 

    finally :
        win .view_layer =cache ["view_layer"]
        scn .camera =cache ["camera"]
        scn .render .engine =cache ["engine"]
        scn .render .filepath =cache ["filepath"]
        scn .render .film_transparent =cache ["film_transparent"]
        scn .render .resolution_x =cache ["res_x"]
        scn .render .resolution_y =cache ["res_y"]
        if scn .world and cache ["world_use_nodes"]is not None :
            scn .world .use_nodes =cache ["world_use_nodes"]
        for o ,hidden in cache ["objects_hide_render"].items ():
            o .hide_render =hidden 

        scn .view_layers .remove (iso_layer )
        scn .collection .children .unlink (iso_col )
        bpy .data .collections .remove (iso_col )

        for ob in (cam_obj ,sun_obj ):
            data =ob .data 
            bpy .data .objects .remove (ob ,do_unlink =True )
            if isinstance (data ,bpy .types .Camera ):
                bpy .data .cameras .remove (data ,do_unlink =True )
            elif isinstance (data ,bpy .types .Light ):
                bpy .data .lights .remove (data ,do_unlink =True )

        bpy .context .view_layer .update ()
