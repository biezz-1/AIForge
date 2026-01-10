"""
Common helper functions and constants for tools.
"""

import base64 
import math 
import os 
import tempfile 
from typing import Optional ,Tuple 

import bpy 
from mathutils import Vector ,Quaternion 

from ..utils .logger import logger 


IMAGE_MAX_DIMENSION =1600 
IMAGE_PNG_COMPRESSION =90 


POLY_COUNT_THRESHOLD_LOW =10_000 
POLY_COUNT_THRESHOLD_HIGH =50_000 
BASE_RESOLUTION_LOW =512 
BASE_RESOLUTION_MID =768 
BASE_RESOLUTION_HIGH =1024 
ASPECT_RATIO_WIDE_THRESHOLD =1.10 
ASPECT_RATIO_TALL_THRESHOLD =0.90 
MIN_RESOLUTION =128 
MAX_RESOLUTION =2048 
MIN_HEIGHT_EPSILON =0.0001 


VALID_SHADING_MODES =['WIREFRAME','SOLID','MATERIAL','RENDERED']


ANALYSIS_SUN_ENERGY =1.5 
ANALYSIS_SUN_YAW_DEG =35.0 
ANALYSIS_SUN_PITCH_DEG =-15.0 
TEMP_CAMERA_DATA_NAME ="_TMP_CAM_DATA"
TEMP_CAMERA_OBJECT_NAME ="_TMP_CAM"
TEMP_SUN_DATA_NAME ="_TMP_SUN_DATA"
TEMP_SUN_OBJECT_NAME ="_TMP_SUN"
TEMP_COLLECTION_NAME ="_TMP_COL"
TEMP_LAYER_NAME ="_TMP_LAYER"


def get_target_object (target :bpy .types .ID )->bpy .types .Object :
    """Convert a target (Object or Mesh) to an Object."""
    if isinstance (target ,bpy .types .Object ):
        return target 

    if isinstance (target ,bpy .types .Mesh ):
        for ob in bpy .data .objects :
            if ob .data is target :
                return ob 
        raise ValueError ("Mesh datablock is not used by any object in the scene")

    raise TypeError (
    f"Expected bpy.types.Object or bpy.types.Mesh, got {type(target).__name__}")


def frame_camera_corner (cam :bpy .types .Object ,obj :bpy .types .Object ,/,margin :float =1.05 )->None :
    """Frame camera to fit object in view."""
    depsgraph =bpy .context .evaluated_depsgraph_get ()
    evaluated_obj =obj .evaluated_get (depsgraph )

    bpy .context .view_layer .update ()
    corners_world =[evaluated_obj .matrix_world @Vector (c )for c in evaluated_obj .bound_box ]
    centre =sum (corners_world ,Vector ())/8.0 
    radius =max ((c -centre ).length for c in corners_world )

    direction =Vector ((1 ,-1 ,1 )).normalized ()
    fov =max (cam .data .angle_x ,cam .data .angle_y )
    distance =(radius *margin )/math .tan (fov *0.5 )

    cam .location =centre +direction *distance 
    cam .rotation_euler =(centre -cam .location ).to_track_quat ('-Z','Y').to_euler ()
    cam .data .clip_start =distance /50 
    cam .data .clip_end =distance *50 


def pick_resolution (o :bpy .types .Object )->tuple [int ,int ]:
    """Pick appropriate resolution based on object complexity."""
    deps =bpy .context .evaluated_depsgraph_get ()
    eval_obj =o .evaluated_get (deps )
    mesh =eval_obj .to_mesh ()
    poly_cnt =len (mesh .polygons )
    eval_obj .to_mesh_clear ()

    if poly_cnt <POLY_COUNT_THRESHOLD_LOW :
        base =BASE_RESOLUTION_LOW 
    elif poly_cnt <POLY_COUNT_THRESHOLD_HIGH :
        base =BASE_RESOLUTION_MID 
    else :
        base =BASE_RESOLUTION_HIGH 

    world_bb =[eval_obj .matrix_world @Vector (c )for c in o .bound_box ]
    xs ,ys ,zs =zip (*[(v .x ,v .y ,v .z )for v in world_bb ])

    width_xy =max (max (xs )-min (xs ),max (ys )-min (ys ))
    height_z =max (max (zs )-min (zs ),MIN_HEIGHT_EPSILON )
    aspect =width_xy /height_z 

    if aspect >ASPECT_RATIO_WIDE_THRESHOLD :
        res_x =base 
        res_y =int (base /aspect )
    elif aspect <ASPECT_RATIO_TALL_THRESHOLD :
        res_y =base 
        res_x =int (base *aspect )
    else :
        res_x =res_y =base 

    res_x =max (MIN_RESOLUTION ,min (res_x ,MAX_RESOLUTION ))
    res_y =max (MIN_RESOLUTION ,min (res_y ,MAX_RESOLUTION ))
    return res_x ,res_y 


def img_to_uri (filepath :str )->str :
    """Convert image file to base64 data URI."""
    with open (filepath ,'rb')as f :
        image_data =f .read ()

    base64_data =base64 .b64encode (image_data ).decode ('utf-8')
    return f"data:image/png;base64,{base64_data}"


def process_image_for_network (
input_filepath :str ,
max_dimension :int =IMAGE_MAX_DIMENSION ,
compression :int =IMAGE_PNG_COMPRESSION 
)->Tuple [bytes ,int ,int ]:
    """
    Resize and compress an image for network transmission using Blender's image API.
    Returns (image_bytes, final_width, final_height).
    """
    img =bpy .data .images .load (input_filepath ,check_existing =False )

    orig_width ,orig_height =img .size [0 ],img .size [1 ]

    if orig_width >max_dimension or orig_height >max_dimension :
        if orig_width >=orig_height :
            scale_factor =max_dimension /orig_width 
        else :
            scale_factor =max_dimension /orig_height 

        new_width =int (orig_width *scale_factor )
        new_height =int (orig_height *scale_factor )

        img .scale (new_width ,new_height )

    final_width ,final_height =img .size [0 ],img .size [1 ]

    temp_output =tempfile .NamedTemporaryFile (suffix ='.png',delete =False )
    temp_output_path =temp_output .name 
    temp_output .close ()

    scene =bpy .context .scene 
    original_format =scene .render .image_settings .file_format 
    original_color_mode =scene .render .image_settings .color_mode 
    original_compression =scene .render .image_settings .compression 

    scene .render .image_settings .file_format ='PNG'
    scene .render .image_settings .color_mode ='RGBA'
    scene .render .image_settings .compression =compression 

    img .save_render (temp_output_path ,scene =scene )

    scene .render .image_settings .file_format =original_format 
    scene .render .image_settings .color_mode =original_color_mode 
    scene .render .image_settings .compression =original_compression 

    bpy .data .images .remove (img )

    with open (temp_output_path ,'rb')as f :
        image_bytes =f .read ()

    os .unlink (temp_output_path )

    return image_bytes ,final_width ,final_height 


def upload_image_to_server (image_data_bytes :bytes ,source_type :str ,context )->Optional [str ]:
    """Upload image to server and return image_id."""
    try :
        from ..api .client import api_client 
        from ..auth .manager import auth_manager 

        if not auth_manager .is_authenticated (context ):
            logger .warning ("Not authenticated, cannot upload image")
            return None 

        user_id =getattr (context .window_manager ,'vibe4d_user_id','')
        token =getattr (context .window_manager ,'vibe4d_user_token','')

        from ..utils .history_manager import history_manager 
        chat_id =history_manager .get_current_chat_id (context )

        if not chat_id :
            logger .warning ("No active chat session, cannot upload image")
            return None 

        success ,image_id =api_client .upload_image (chat_id ,image_data_bytes ,source_type ,user_id ,token )

        if success and image_id :
            logger .info (f"Successfully uploaded {source_type} image: {image_id}")
            return image_id 
        else :
            logger .warning (f"Failed to upload {source_type} image")
            return None 

    except Exception as e :
        logger .error (f"Error uploading image: {str(e)}")
        return None 

