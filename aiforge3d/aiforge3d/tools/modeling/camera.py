from typing import Dict ,Any 
import bpy 
import math 
from mathutils import Vector ,Euler ,Quaternion 


def move_viewport_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    view3d_area =None 
    for area in context .screen .areas :
        if area .type =='VIEW_3D':
            view3d_area =area 
            break 

    if not view3d_area :
        return {"status":"error","result":"No 3D viewport found"}

    region_3d =None 
    for space in view3d_area .spaces :
        if space .type =='VIEW_3D':
            region_3d =space .region_3d 
            break 

    if not region_3d :
        return {"status":"error","result":"Could not access viewport 3D region"}

    if "target_object"in arguments :
        target_name =arguments ["target_object"]
        if target_name not in bpy .data .objects :
            return {"status":"error","result":f"Target object '{target_name}' not found"}

        target =bpy .data .objects [target_name ]
        distance =arguments .get ("distance",10.0 )
        angle =arguments .get ("angle",45.0 )
        height_offset =arguments .get ("height_offset",0.0 )

        target_location =target .location .copy ()
        target_location .z +=height_offset 

        angle_rad =math .radians (angle )
        elevation_rad =math .radians (30 )

        region_3d .view_location =target_location 
        region_3d .view_distance =distance 

        rot_z =Quaternion ((0 ,0 ,1 ),angle_rad )
        rot_x =Quaternion ((1 ,0 ,0 ),elevation_rad )
        region_3d .view_rotation =rot_z @rot_x 

        region_3d .view_perspective ='PERSP'

        return {"status":"success","result":f"Viewport focused on '{target_name}' at distance {distance}"}

    if "location"in arguments :
        location =arguments ["location"]
        if len (location )>=3 :
            region_3d .view_location =Vector (location )

    if "distance"in arguments :
        region_3d .view_distance =arguments ["distance"]

    if "rotation_euler"in arguments :
        rotation =arguments ["rotation_euler"]
        if len (rotation )>=3 :
            euler =Euler (rotation ,'XYZ')
            region_3d .view_rotation =euler .to_quaternion ()

    region_3d .view_perspective ='PERSP'

    return {"status":"success","result":"Viewport position updated"}
