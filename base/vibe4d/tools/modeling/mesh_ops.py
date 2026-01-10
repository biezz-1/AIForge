from typing import Dict ,Any 
import bpy 


def boolean_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    operand_name =arguments .get ("operand_object")
    if not operand_name or operand_name not in bpy .data .objects :
        return {"status":"error","result":f"Operand object '{operand_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Boolean",type ='BOOLEAN')

    mod .operation =arguments .get ("operation","DIFFERENCE")
    mod .object =bpy .data .objects [operand_name ]

    if "solver"in arguments :
        mod .solver =arguments ["solver"]
    if "use_self"in arguments :
        mod .use_self =arguments ["use_self"]
    if "use_hole_tolerant"in arguments :
        mod .use_hole_tolerant =arguments ["use_hole_tolerant"]

    return {"status":"success","result":f"Added Boolean modifier to '{obj_name}'"}


def remesh_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Remesh",type ='REMESH')

    if "mode"in arguments :
        mod .mode =arguments ["mode"]
    if "voxel_size"in arguments :
        mod .voxel_size =arguments ["voxel_size"]
    if "adaptivity"in arguments :
        mod .adaptivity =arguments ["adaptivity"]
    if "octree_depth"in arguments :
        mod .octree_depth =arguments ["octree_depth"]
    if "scale"in arguments :
        mod .scale =arguments ["scale"]
    if "sharpness"in arguments :
        mod .sharpness =arguments ["sharpness"]
    if "use_remove_disconnected"in arguments :
        mod .use_remove_disconnected =arguments ["use_remove_disconnected"]
    if "use_smooth_shade"in arguments :
        mod .use_smooth_shade =arguments ["use_smooth_shade"]

    return {"status":"success","result":f"Added Remesh modifier to '{obj_name}'"}


def decimate_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Decimate",type ='DECIMATE')

    if "decimate_type"in arguments :
        mod .decimate_type =arguments ["decimate_type"]
    if "ratio"in arguments :
        mod .ratio =arguments ["ratio"]
    if "iterations"in arguments :
        mod .iterations =arguments ["iterations"]
    if "angle_limit"in arguments :
        mod .angle_limit =arguments ["angle_limit"]
    if "use_collapse_triangulate"in arguments :
        mod .use_collapse_triangulate =arguments ["use_collapse_triangulate"]
    if "use_symmetry"in arguments :
        mod .use_symmetry =arguments ["use_symmetry"]
    if "symmetry_axis"in arguments :
        mod .symmetry_axis =arguments ["symmetry_axis"]

    return {"status":"success","result":f"Added Decimate modifier to '{obj_name}'"}


def weld_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Weld",type ='WELD')

    if "mode"in arguments :
        mod .mode =arguments ["mode"]
    if "merge_threshold"in arguments :
        mod .merge_threshold =arguments ["merge_threshold"]
    if "duplicate_limit"in arguments :
        mod .max_interactions =arguments ["duplicate_limit"]

    return {"status":"success","result":f"Added Weld modifier to '{obj_name}'"}


def edge_split_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Edge Split",type ='EDGE_SPLIT')

    if "use_edge_angle"in arguments :
        mod .use_edge_angle =arguments ["use_edge_angle"]
    if "split_angle"in arguments :
        mod .split_angle =arguments ["split_angle"]
    if "use_edge_sharp"in arguments :
        mod .use_edge_sharp =arguments ["use_edge_sharp"]

    return {"status":"success","result":f"Added Edge Split modifier to '{obj_name}'"}


def triangulate_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments .get ("object")
    if not obj_name or obj_name not in bpy .data .objects :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    obj =bpy .data .objects [obj_name ]
    mod =obj .modifiers .new (name ="Triangulate",type ='TRIANGULATE')

    if "quad_method"in arguments :
        mod .quad_method =arguments ["quad_method"]
    if "ngon_method"in arguments :
        mod .ngon_method =arguments ["ngon_method"]
    if "min_vertices"in arguments :
        mod .min_vertices =arguments ["min_vertices"]
    if "keep_custom_normals"in arguments :
        mod .keep_custom_normals =arguments ["keep_custom_normals"]

    return {"status":"success","result":f"Added Triangulate modifier to '{obj_name}'"}

