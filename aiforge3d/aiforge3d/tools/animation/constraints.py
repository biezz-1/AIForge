import bpy 
from typing import Dict ,Any 

def copy_location_constraint_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']
    target_name =arguments ['target']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    target =bpy .data .objects .get (target_name )
    if not target :
        return {"status":"error","result":f"Target '{target_name}' not found"}

    constraint =obj .constraints .new (type ='COPY_LOCATION')
    constraint .target =target 

    if 'use_x'in arguments :
        constraint .use_x =arguments ['use_x']
    if 'use_y'in arguments :
        constraint .use_y =arguments ['use_y']
    if 'use_z'in arguments :
        constraint .use_z =arguments ['use_z']
    if 'invert_x'in arguments :
        constraint .invert_x =arguments ['invert_x']
    if 'invert_y'in arguments :
        constraint .invert_y =arguments ['invert_y']
    if 'invert_z'in arguments :
        constraint .invert_z =arguments ['invert_z']
    if 'influence'in arguments :
        constraint .influence =arguments ['influence']
    if 'use_offset'in arguments :
        constraint .use_offset =arguments ['use_offset']

    return {"status":"success","result":f"Added Copy Location constraint from '{obj_name}' to '{target_name}'"}

def copy_rotation_constraint_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']
    target_name =arguments ['target']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    target =bpy .data .objects .get (target_name )
    if not target :
        return {"status":"error","result":f"Target '{target_name}' not found"}

    constraint =obj .constraints .new (type ='COPY_ROTATION')
    constraint .target =target 

    if 'use_x'in arguments :
        constraint .use_x =arguments ['use_x']
    if 'use_y'in arguments :
        constraint .use_y =arguments ['use_y']
    if 'use_z'in arguments :
        constraint .use_z =arguments ['use_z']
    if 'invert_x'in arguments :
        constraint .invert_x =arguments ['invert_x']
    if 'invert_y'in arguments :
        constraint .invert_y =arguments ['invert_y']
    if 'invert_z'in arguments :
        constraint .invert_z =arguments ['invert_z']
    if 'influence'in arguments :
        constraint .influence =arguments ['influence']
    if 'mix_mode'in arguments :
        constraint .mix_mode =arguments ['mix_mode']

    return {"status":"success","result":f"Added Copy Rotation constraint from '{obj_name}' to '{target_name}'"}

def copy_scale_constraint_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']
    target_name =arguments ['target']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    target =bpy .data .objects .get (target_name )
    if not target :
        return {"status":"error","result":f"Target '{target_name}' not found"}

    constraint =obj .constraints .new (type ='COPY_SCALE')
    constraint .target =target 

    if 'use_x'in arguments :
        constraint .use_x =arguments ['use_x']
    if 'use_y'in arguments :
        constraint .use_y =arguments ['use_y']
    if 'use_z'in arguments :
        constraint .use_z =arguments ['use_z']
    if 'influence'in arguments :
        constraint .influence =arguments ['influence']
    if 'use_offset'in arguments :
        constraint .use_offset =arguments ['use_offset']

    return {"status":"success","result":f"Added Copy Scale constraint from '{obj_name}' to '{target_name}'"}

def copy_transforms_constraint_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']
    target_name =arguments ['target']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    target =bpy .data .objects .get (target_name )
    if not target :
        return {"status":"error","result":f"Target '{target_name}' not found"}

    constraint =obj .constraints .new (type ='COPY_TRANSFORMS')
    constraint .target =target 

    if 'influence'in arguments :
        constraint .influence =arguments ['influence']
    if 'mix_mode'in arguments :
        constraint .mix_mode =arguments ['mix_mode']

    return {"status":"success","result":f"Added Copy Transforms constraint from '{obj_name}' to '{target_name}'"}

def track_to_constraint_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']
    target_name =arguments ['target']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    target =bpy .data .objects .get (target_name )
    if not target :
        return {"status":"error","result":f"Target '{target_name}' not found"}

    constraint =obj .constraints .new (type ='TRACK_TO')
    constraint .target =target 

    if 'track_axis'in arguments :
        constraint .track_axis =arguments ['track_axis']
    if 'up_axis'in arguments :
        constraint .up_axis =arguments ['up_axis']
    if 'influence'in arguments :
        constraint .influence =arguments ['influence']

    return {"status":"success","result":f"Added Track To constraint from '{obj_name}' to '{target_name}'"}

def limit_location_constraint_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    constraint =obj .constraints .new (type ='LIMIT_LOCATION')

    if 'use_min_x'in arguments :
        constraint .use_min_x =arguments ['use_min_x']
    if 'use_max_x'in arguments :
        constraint .use_max_x =arguments ['use_max_x']
    if 'use_min_y'in arguments :
        constraint .use_min_y =arguments ['use_min_y']
    if 'use_max_y'in arguments :
        constraint .use_max_y =arguments ['use_max_y']
    if 'use_min_z'in arguments :
        constraint .use_min_z =arguments ['use_min_z']
    if 'use_max_z'in arguments :
        constraint .use_max_z =arguments ['use_max_z']
    if 'min_x'in arguments :
        constraint .min_x =arguments ['min_x']
    if 'max_x'in arguments :
        constraint .max_x =arguments ['max_x']
    if 'min_y'in arguments :
        constraint .min_y =arguments ['min_y']
    if 'max_y'in arguments :
        constraint .max_y =arguments ['max_y']
    if 'min_z'in arguments :
        constraint .min_z =arguments ['min_z']
    if 'max_z'in arguments :
        constraint .max_z =arguments ['max_z']

    return {"status":"success","result":f"Added Limit Location constraint to '{obj_name}'"}

def limit_rotation_constraint_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    constraint =obj .constraints .new (type ='LIMIT_ROTATION')

    if 'use_limit_x'in arguments :
        constraint .use_limit_x =arguments ['use_limit_x']
    if 'use_limit_y'in arguments :
        constraint .use_limit_y =arguments ['use_limit_y']
    if 'use_limit_z'in arguments :
        constraint .use_limit_z =arguments ['use_limit_z']
    if 'min_x'in arguments :
        constraint .min_x =arguments ['min_x']
    if 'max_x'in arguments :
        constraint .max_x =arguments ['max_x']
    if 'min_y'in arguments :
        constraint .min_y =arguments ['min_y']
    if 'max_y'in arguments :
        constraint .max_y =arguments ['max_y']
    if 'min_z'in arguments :
        constraint .min_z =arguments ['min_z']
    if 'max_z'in arguments :
        constraint .max_z =arguments ['max_z']

    return {"status":"success","result":f"Added Limit Rotation constraint to '{obj_name}'"}

def limit_scale_constraint_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    constraint =obj .constraints .new (type ='LIMIT_SCALE')

    if 'use_min_x'in arguments :
        constraint .use_min_x =arguments ['use_min_x']
    if 'use_max_x'in arguments :
        constraint .use_max_x =arguments ['use_max_x']
    if 'use_min_y'in arguments :
        constraint .use_min_y =arguments ['use_min_y']
    if 'use_max_y'in arguments :
        constraint .use_max_y =arguments ['use_max_y']
    if 'use_min_z'in arguments :
        constraint .use_min_z =arguments ['use_min_z']
    if 'use_max_z'in arguments :
        constraint .use_max_z =arguments ['use_max_z']
    if 'min_x'in arguments :
        constraint .min_x =arguments ['min_x']
    if 'max_x'in arguments :
        constraint .max_x =arguments ['max_x']
    if 'min_y'in arguments :
        constraint .min_y =arguments ['min_y']
    if 'max_y'in arguments :
        constraint .max_y =arguments ['max_y']
    if 'min_z'in arguments :
        constraint .min_z =arguments ['min_z']
    if 'max_z'in arguments :
        constraint .max_z =arguments ['max_z']

    return {"status":"success","result":f"Added Limit Scale constraint to '{obj_name}'"}

def floor_constraint_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']
    target_name =arguments ['target']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    target =bpy .data .objects .get (target_name )
    if not target :
        return {"status":"error","result":f"Target '{target_name}' not found"}

    constraint =obj .constraints .new (type ='FLOOR')
    constraint .target =target 

    if 'floor_location'in arguments :
        constraint .floor_location =arguments ['floor_location']
    if 'offset'in arguments :
        constraint .offset =arguments ['offset']
    if 'use_rotation'in arguments :
        constraint .use_rotation =arguments ['use_rotation']

    return {"status":"success","result":f"Added Floor constraint from '{obj_name}' to '{target_name}'"}

def child_of_constraint_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']
    target_name =arguments ['target']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    target =bpy .data .objects .get (target_name )
    if not target :
        return {"status":"error","result":f"Target '{target_name}' not found"}

    constraint =obj .constraints .new (type ='CHILD_OF')
    constraint .target =target 

    if 'influence'in arguments :
        constraint .influence =arguments ['influence']
    if 'use_location_x'in arguments :
        constraint .use_location_x =arguments ['use_location_x']
    if 'use_location_y'in arguments :
        constraint .use_location_y =arguments ['use_location_y']
    if 'use_location_z'in arguments :
        constraint .use_location_z =arguments ['use_location_z']
    if 'use_rotation_x'in arguments :
        constraint .use_rotation_x =arguments ['use_rotation_x']
    if 'use_rotation_y'in arguments :
        constraint .use_rotation_y =arguments ['use_rotation_y']
    if 'use_rotation_z'in arguments :
        constraint .use_rotation_z =arguments ['use_rotation_z']
    if 'use_scale_x'in arguments :
        constraint .use_scale_x =arguments ['use_scale_x']
    if 'use_scale_y'in arguments :
        constraint .use_scale_y =arguments ['use_scale_y']
    if 'use_scale_z'in arguments :
        constraint .use_scale_z =arguments ['use_scale_z']

    return {"status":"success","result":f"Added Child Of constraint from '{obj_name}' to '{target_name}'"}

def follow_path_constraint_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']
    target_name =arguments ['target']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    target =bpy .data .objects .get (target_name )
    if not target :
        return {"status":"error","result":f"Target '{target_name}' not found"}

    constraint =obj .constraints .new (type ='FOLLOW_PATH')
    constraint .target =target 

    if 'forward_axis'in arguments :
        constraint .forward_axis =arguments ['forward_axis']
    if 'up_axis'in arguments :
        constraint .up_axis =arguments ['up_axis']
    if 'use_curve_follow'in arguments :
        constraint .use_curve_follow =arguments ['use_curve_follow']
    if 'use_fixed_location'in arguments :
        constraint .use_fixed_location =arguments ['use_fixed_location']
    if 'offset_factor'in arguments :
        constraint .offset_factor =arguments ['offset_factor']

    return {"status":"success","result":f"Added Follow Path constraint from '{obj_name}' to '{target_name}'"}

