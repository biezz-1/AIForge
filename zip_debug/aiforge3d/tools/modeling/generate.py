from typing import Dict ,Any 
import bpy 


def array_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Array",type ='ARRAY')

    if "count"in arguments :
        mod .count =arguments ["count"]
    if "use_relative_offset"in arguments :
        mod .use_relative_offset =arguments ["use_relative_offset"]
    if "use_constant_offset"in arguments :
        mod .use_constant_offset =arguments ["use_constant_offset"]
    if "use_object_offset"in arguments :
        mod .use_object_offset =arguments ["use_object_offset"]
    if "relative_offset_displace"in arguments :
        offset =arguments ["relative_offset_displace"]
        if len (offset )>=3 :
            mod .relative_offset_displace =offset 
    if "constant_offset_displace"in arguments :
        offset =arguments ["constant_offset_displace"]
        if len (offset )>=3 :
            mod .constant_offset_displace =offset 
    if "offset_object"in arguments :
        offset_obj_name =arguments ["offset_object"]
        if offset_obj_name in bpy .data .objects :
            mod .offset_object =bpy .data .objects [offset_obj_name ]
    if "fit_type"in arguments :
        mod .fit_type =arguments ["fit_type"]
    if "fit_length"in arguments :
        mod .fit_length =arguments ["fit_length"]
    if "use_merge_vertices"in arguments :
        mod .use_merge_vertices =arguments ["use_merge_vertices"]
    if "merge_threshold"in arguments :
        mod .merge_threshold =arguments ["merge_threshold"]

    return {"status":"success","result":f"Added Array modifier to '{obj_name}'"}


def mirror_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Mirror",type ='MIRROR')

    if "use_axis"in arguments :
        axis =arguments ["use_axis"]
        if len (axis )>=3 :
            mod .use_axis [0 ]=axis [0 ]
            mod .use_axis [1 ]=axis [1 ]
            mod .use_axis [2 ]=axis [2 ]
    if "use_bisect_axis"in arguments :
        axis =arguments ["use_bisect_axis"]
        if len (axis )>=3 :
            mod .use_bisect_axis [0 ]=axis [0 ]
            mod .use_bisect_axis [1 ]=axis [1 ]
            mod .use_bisect_axis [2 ]=axis [2 ]
    if "use_bisect_flip_axis"in arguments :
        axis =arguments ["use_bisect_flip_axis"]
        if len (axis )>=3 :
            mod .use_bisect_flip_axis [0 ]=axis [0 ]
            mod .use_bisect_flip_axis [1 ]=axis [1 ]
            mod .use_bisect_flip_axis [2 ]=axis [2 ]
    if "mirror_object"in arguments :
        mirror_obj_name =arguments ["mirror_object"]
        if mirror_obj_name in bpy .data .objects :
            mod .mirror_object =bpy .data .objects [mirror_obj_name ]
    if "use_clip"in arguments :
        mod .use_clip =arguments ["use_clip"]
    if "use_mirror_merge"in arguments :
        mod .use_mirror_merge =arguments ["use_mirror_merge"]
    if "merge_threshold"in arguments :
        mod .merge_threshold =arguments ["merge_threshold"]
    if "use_mirror_u"in arguments :
        mod .use_mirror_u =arguments ["use_mirror_u"]
    if "use_mirror_v"in arguments :
        mod .use_mirror_v =arguments ["use_mirror_v"]

    return {"status":"success","result":f"Added Mirror modifier to '{obj_name}'"}


def screw_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Screw",type ='SCREW')

    if "axis"in arguments :
        mod .axis =arguments ["axis"]
    if "steps"in arguments :
        mod .steps =arguments ["steps"]
    if "render_steps"in arguments :
        mod .render_steps =arguments ["render_steps"]
    if "screw_offset"in arguments :
        mod .screw_offset =arguments ["screw_offset"]
    if "angle"in arguments :
        mod .angle =arguments ["angle"]
    if "iterations"in arguments :
        mod .iterations =arguments ["iterations"]
    if "use_smooth_shade"in arguments :
        mod .use_smooth_shade =arguments ["use_smooth_shade"]
    if "use_merge_vertices"in arguments :
        mod .use_merge_vertices =arguments ["use_merge_vertices"]
    if "merge_threshold"in arguments :
        mod .merge_threshold =arguments ["merge_threshold"]
    if "use_normal_calculate"in arguments :
        mod .use_normal_calculate =arguments ["use_normal_calculate"]
    if "use_normal_flip"in arguments :
        mod .use_normal_flip =arguments ["use_normal_flip"]
    if "use_object_screw_offset"in arguments :
        mod .use_object_screw_offset =arguments ["use_object_screw_offset"]

    return {"status":"success","result":f"Added Screw modifier to '{obj_name}'"}


def build_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Build",type ='BUILD')

    if "frame_start"in arguments :
        mod .frame_start =arguments ["frame_start"]
    if "frame_duration"in arguments :
        mod .frame_duration =arguments ["frame_duration"]
    if "use_reverse"in arguments :
        mod .use_reverse =arguments ["use_reverse"]
    if "use_random_order"in arguments :
        mod .use_random_order =arguments ["use_random_order"]
    if "seed"in arguments :
        mod .seed =arguments ["seed"]

    return {"status":"success","result":f"Added Build modifier to '{obj_name}'"}


def mask_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Mask",type ='MASK')

    if "mode"in arguments :
        mod .mode =arguments ["mode"]
    if "vertex_group"in arguments :
        mod .vertex_group =arguments ["vertex_group"]
    if "armature"in arguments :
        armature_name =arguments ["armature"]
        if armature_name in bpy .data .objects :
            mod .armature =bpy .data .objects [armature_name ]
    if "invert_vertex_group"in arguments :
        mod .invert_vertex_group =arguments ["invert_vertex_group"]
    if "threshold"in arguments :
        mod .threshold =arguments ["threshold"]

    return {"status":"success","result":f"Added Mask modifier to '{obj_name}'"}

