import bpy 
from typing import Dict ,Any 

def insert_keyframe_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']
    data_path =arguments ['data_path']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    frame =arguments .get ('frame',context .scene .frame_current )
    index =arguments .get ('index',-1 )

    try :
        obj .keyframe_insert (data_path =data_path ,frame =frame ,index =index )
        return {"status":"success","result":f"Inserted keyframe at frame {frame} for {data_path}"}
    except Exception as e :
        return {"status":"error","result":f"Failed to insert keyframe: {str(e)}"}

def delete_keyframe_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']
    data_path =arguments ['data_path']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    frame =arguments .get ('frame',context .scene .frame_current )
    index =arguments .get ('index',-1 )

    try :
        obj .keyframe_delete (data_path =data_path ,frame =frame ,index =index )
        return {"status":"success","result":f"Deleted keyframe at frame {frame} for {data_path}"}
    except Exception as e :
        return {"status":"error","result":f"Failed to delete keyframe: {str(e)}"}

def set_interpolation_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']
    interpolation =arguments ['interpolation']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    if not obj .animation_data or not obj .animation_data .action :
        return {"status":"error","result":f"Object '{obj_name}' has no animation data"}

    data_path =arguments .get ('data_path')

    for fcurve in obj .animation_data .action .fcurves :
        if data_path is None or fcurve .data_path ==data_path :
            for keyframe in fcurve .keyframe_points :
                keyframe .interpolation =interpolation 

    return {"status":"success","result":f"Set interpolation to {interpolation}"}

def bake_animation_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    frame_start =arguments .get ('frame_start',context .scene .frame_start )
    frame_end =arguments .get ('frame_end',context .scene .frame_end )
    step =arguments .get ('step',1 )
    only_selected =arguments .get ('only_selected',False )
    do_pose =arguments .get ('do_pose',True )
    do_object =arguments .get ('do_object',True )

    context .view_layer .objects .active =obj 
    obj .select_set (True )

    try :
        bpy .ops .nla .bake (
        frame_start =frame_start ,
        frame_end =frame_end ,
        step =step ,
        only_selected =only_selected ,
        visual_keying =True ,
        clear_constraints =False ,
        clear_parents =False ,
        use_current_action =True ,
        bake_types ={'POSE'}if do_pose else {'OBJECT'}if do_object else set ()
        )
        return {"status":"success","result":f"Baked animation from frame {frame_start} to {frame_end}"}
    except Exception as e :
        return {"status":"error","result":f"Failed to bake animation: {str(e)}"}

