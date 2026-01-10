from typing import Dict ,Any 
import bpy 


def bevel_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Bevel",type ='BEVEL')

    if "width"in arguments :
        mod .width =arguments ["width"]
    if "segments"in arguments :
        mod .segments =arguments ["segments"]
    if "profile"in arguments :
        mod .profile =arguments ["profile"]
    if "limit_method"in arguments :
        mod .limit_method =arguments ["limit_method"]
    if "angle_limit"in arguments :
        mod .angle_limit =arguments ["angle_limit"]
    if "offset_type"in arguments :
        mod .offset_type =arguments ["offset_type"]
    if "miter_outer"in arguments :
        mod .miter_outer =arguments ["miter_outer"]
    if "miter_inner"in arguments :
        mod .miter_inner =arguments ["miter_inner"]
    if "harden_normals"in arguments :
        mod .harden_normals =arguments ["harden_normals"]
    if "clamp_overlap"in arguments :
        mod .clamp_overlap =arguments ["clamp_overlap"]
    if "loop_slide"in arguments :
        mod .loop_slide =arguments ["loop_slide"]

    return {"status":"success","result":f"Added Bevel modifier to '{obj_name}'"}


def smooth_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Smooth",type ='SMOOTH')

    if "factor"in arguments :
        mod .factor =arguments ["factor"]
    if "iterations"in arguments :
        mod .iterations =arguments ["iterations"]
    if "use_x"in arguments :
        mod .use_x =arguments ["use_x"]
    if "use_y"in arguments :
        mod .use_y =arguments ["use_y"]
    if "use_z"in arguments :
        mod .use_z =arguments ["use_z"]

    return {"status":"success","result":f"Added Smooth modifier to '{obj_name}'"}


def displace_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Displace",type ='DISPLACE')

    if "texture"in arguments :
        tex_name =arguments ["texture"]
        if tex_name in bpy .data .textures :
            mod .texture =bpy .data .textures [tex_name ]
    if "strength"in arguments :
        mod .strength =arguments ["strength"]
    if "direction"in arguments :
        mod .direction =arguments ["direction"]
    if "mid_level"in arguments :
        mod .mid_level =arguments ["mid_level"]
    if "space"in arguments :
        mod .space =arguments ["space"]

    return {"status":"success","result":f"Added Displace modifier to '{obj_name}'"}


def simple_deform_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Simple Deform",type ='SIMPLE_DEFORM')

    if "deform_method"in arguments :
        mod .deform_method =arguments ["deform_method"]
    if "angle"in arguments :
        mod .angle =arguments ["angle"]
    if "factor"in arguments :
        mod .factor =arguments ["factor"]
    if "deform_axis"in arguments :
        mod .deform_axis =arguments ["deform_axis"]
    if "origin"in arguments :
        origin_name =arguments ["origin"]
        if origin_name in bpy .data .objects :
            mod .origin =bpy .data .objects [origin_name ]
    if "limits"in arguments :
        limits =arguments ["limits"]
        if len (limits )>=2 :
            mod .limits [0 ]=limits [0 ]
            mod .limits [1 ]=limits [1 ]
    if "lock_x"in arguments :
        mod .lock_x =arguments ["lock_x"]
    if "lock_y"in arguments :
        mod .lock_y =arguments ["lock_y"]

    return {"status":"success","result":f"Added Simple Deform modifier to '{obj_name}'"}


def lattice_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    lattice_name =arguments .get ("lattice_object")
    if not lattice_name or lattice_name not in bpy .data .objects :
        return {"status":"error","result":f"Lattice object '{lattice_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Lattice",type ='LATTICE')

    mod .object =bpy .data .objects [lattice_name ]
    if "strength"in arguments :
        mod .strength =arguments ["strength"]

    return {"status":"success","result":f"Added Lattice modifier to '{obj_name}'"}


def shrinkwrap_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    target_name =arguments .get ("target")
    if not target_name or target_name not in bpy .data .objects :
        return {"status":"error","result":f"Target object '{target_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Shrinkwrap",type ='SHRINKWRAP')

    mod .target =bpy .data .objects [target_name ]
    if "wrap_method"in arguments :
        mod .wrap_method =arguments ["wrap_method"]
    if "offset"in arguments :
        mod .offset =arguments ["offset"]
    if "project_limit"in arguments :
        mod .project_limit =arguments ["project_limit"]
    if "use_positive_direction"in arguments :
        mod .use_positive_direction =arguments ["use_positive_direction"]
    if "use_negative_direction"in arguments :
        mod .use_negative_direction =arguments ["use_negative_direction"]
    if "use_project_x"in arguments :
        mod .use_project_x =arguments ["use_project_x"]
    if "use_project_y"in arguments :
        mod .use_project_y =arguments ["use_project_y"]
    if "use_project_z"in arguments :
        mod .use_project_z =arguments ["use_project_z"]

    return {"status":"success","result":f"Added Shrinkwrap modifier to '{obj_name}'"}


def cast_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Cast",type ='CAST')

    if "cast_type"in arguments :
        mod .cast_type =arguments ["cast_type"]
    if "factor"in arguments :
        mod .factor =arguments ["factor"]
    if "radius"in arguments :
        mod .radius =arguments ["radius"]
    if "size"in arguments :
        mod .size =arguments ["size"]
    if "use_x"in arguments :
        mod .use_x =arguments ["use_x"]
    if "use_y"in arguments :
        mod .use_y =arguments ["use_y"]
    if "use_z"in arguments :
        mod .use_z =arguments ["use_z"]
    if "use_radius_as_size"in arguments :
        mod .use_radius_as_size =arguments ["use_radius_as_size"]

    return {"status":"success","result":f"Added Cast modifier to '{obj_name}'"}


def curve_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    curve_name =arguments .get ("curve_object")
    if not curve_name or curve_name not in bpy .data .objects :
        return {"status":"error","result":f"Curve object '{curve_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Curve",type ='CURVE')

    mod .object =bpy .data .objects [curve_name ]
    if "deform_axis"in arguments :
        mod .deform_axis =arguments ["deform_axis"]

    return {"status":"success","result":f"Added Curve modifier to '{obj_name}'"}


def wave_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Wave",type ='WAVE')

    if "use_x"in arguments :
        mod .use_x =arguments ["use_x"]
    if "use_y"in arguments :
        mod .use_y =arguments ["use_y"]
    if "use_cyclic"in arguments :
        mod .use_cyclic =arguments ["use_cyclic"]
    if "use_normal"in arguments :
        mod .use_normal =arguments ["use_normal"]
    if "use_normal_x"in arguments :
        mod .use_normal_x =arguments ["use_normal_x"]
    if "use_normal_y"in arguments :
        mod .use_normal_y =arguments ["use_normal_y"]
    if "use_normal_z"in arguments :
        mod .use_normal_z =arguments ["use_normal_z"]
    if "time_offset"in arguments :
        mod .time_offset =arguments ["time_offset"]
    if "lifetime"in arguments :
        mod .lifetime =arguments ["lifetime"]
    if "damping_time"in arguments :
        mod .damping_time =arguments ["damping_time"]
    if "falloff_radius"in arguments :
        mod .falloff_radius =arguments ["falloff_radius"]
    if "start_position_x"in arguments :
        mod .start_position_x =arguments ["start_position_x"]
    if "start_position_y"in arguments :
        mod .start_position_y =arguments ["start_position_y"]
    if "height"in arguments :
        mod .height =arguments ["height"]
    if "width"in arguments :
        mod .width =arguments ["width"]
    if "narrowness"in arguments :
        mod .narrowness =arguments ["narrowness"]

    return {"status":"success","result":f"Added Wave modifier to '{obj_name}'"}

