from typing import Dict ,Any 
import bpy 


def weighted_normal_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Weighted Normal",type ='WEIGHTED_NORMAL')

    if "weight"in arguments :
        mod .weight =arguments ["weight"]
    if "thresh"in arguments :
        mod .thresh =arguments ["thresh"]
    if "keep_sharp"in arguments :
        mod .keep_sharp =arguments ["keep_sharp"]
    if "use_face_influence"in arguments :
        mod .use_face_influence =arguments ["use_face_influence"]

    return {"status":"success","result":f"Added Weighted Normal modifier to '{obj_name}'"}


def normal_edit_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Normal Edit",type ='NORMAL_EDIT')

    if "mode"in arguments :
        mod .mode =arguments ["mode"]
    if "target"in arguments :
        target_name =arguments ["target"]
        if target_name in bpy .data .objects :
            mod .target =bpy .data .objects [target_name ]
    if "mix_mode"in arguments :
        mod .mix_mode =arguments ["mix_mode"]
    if "mix_factor"in arguments :
        mod .mix_factor =arguments ["mix_factor"]
    if "mix_limit"in arguments :
        mod .mix_limit =arguments ["mix_limit"]
    if "use_direction_parallel"in arguments :
        mod .use_direction_parallel =arguments ["use_direction_parallel"]

    return {"status":"success","result":f"Added Normal Edit modifier to '{obj_name}'"}


def vertex_weight_edit_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    vertex_group =arguments .get ("vertex_group")
    if not vertex_group :
        return {"status":"error","result":"Vertex group name required"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Vertex Weight Edit",type ='VERTEX_WEIGHT_EDIT')

    mod .vertex_group =vertex_group 

    if "falloff_type"in arguments :
        mod .falloff_type =arguments ["falloff_type"]
    if "use_add"in arguments :
        mod .use_add =arguments ["use_add"]
    if "use_remove"in arguments :
        mod .use_remove =arguments ["use_remove"]
    if "default_weight"in arguments :
        mod .default_weight =arguments ["default_weight"]
    if "add_threshold"in arguments :
        mod .add_threshold =arguments ["add_threshold"]
    if "remove_threshold"in arguments :
        mod .remove_threshold =arguments ["remove_threshold"]
    if "mask_constant"in arguments :
        mod .mask_constant =arguments ["mask_constant"]

    return {"status":"success","result":f"Added Vertex Weight Edit modifier to '{obj_name}'"}


def vertex_weight_mix_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    vertex_group_a =arguments .get ("vertex_group_a")
    vertex_group_b =arguments .get ("vertex_group_b")
    if not vertex_group_a or not vertex_group_b :
        return {"status":"error","result":"Both vertex groups required"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Vertex Weight Mix",type ='VERTEX_WEIGHT_MIX')

    mod .vertex_group_a =vertex_group_a 
    mod .vertex_group_b =vertex_group_b 

    if "mix_mode"in arguments :
        mod .mix_mode =arguments ["mix_mode"]
    if "mix_set"in arguments :
        mod .mix_set =arguments ["mix_set"]
    if "default_weight_a"in arguments :
        mod .default_weight_a =arguments ["default_weight_a"]
    if "default_weight_b"in arguments :
        mod .default_weight_b =arguments ["default_weight_b"]

    return {"status":"success","result":f"Added Vertex Weight Mix modifier to '{obj_name}'"}


def vertex_weight_proximity_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    vertex_group =arguments .get ("vertex_group")
    if not vertex_group :
        return {"status":"error","result":"Vertex group name required"}

    target_name =arguments .get ("target")
    if not target_name or target_name not in bpy .data .objects :
        return {"status":"error","result":f"Target object '{target_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Vertex Weight Proximity",type ='VERTEX_WEIGHT_PROXIMITY')

    mod .vertex_group =vertex_group 
    mod .target =bpy .data .objects [target_name ]

    if "proximity_mode"in arguments :
        mod .proximity_mode =arguments ["proximity_mode"]
    if "proximity_geometry"in arguments :
        mod .proximity_geometry ={arguments ["proximity_geometry"]}
    if "min_dist"in arguments :
        mod .min_dist =arguments ["min_dist"]
    if "max_dist"in arguments :
        mod .max_dist =arguments ["max_dist"]
    if "falloff_type"in arguments :
        mod .falloff_type =arguments ["falloff_type"]

    return {"status":"success","result":f"Added Vertex Weight Proximity modifier to '{obj_name}'"}

