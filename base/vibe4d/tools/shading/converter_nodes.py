import bpy 
from typing import Dict ,Any 
from .management import _shader_trees 

_node_counters ={}

def _get_node_id (node_type :str ,custom_id :str =None )->str :
    if custom_id :
        return custom_id 
    _node_counters [node_type ]=_node_counters .get (node_type ,0 )+1 
    return f"{node_type}_{_node_counters[node_type]}"

def math_node_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('math_node',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeMath')
    node .name =node_id 

    if 'operation'in arguments :
        node .operation =arguments ['operation']
    if 'use_clamp'in arguments :
        node .use_clamp =arguments ['use_clamp']

    return {"status":"success","result":f"Created math_node node '{node_id}'"}

def color_to_bw_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('color_to_bw',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeRGBToBW')
    node .name =node_id 

    return {"status":"success","result":f"Created color_to_bw node '{node_id}'"}

def separate_xyz_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('separate_xyz',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeSeparateXYZ')
    node .name =node_id 

    return {"status":"success","result":f"Created separate_xyz node '{node_id}'"}

def combine_xyz_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('combine_xyz',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeCombineXYZ')
    node .name =node_id 

    if 'x'in arguments :
        node .inputs ['X'].default_value =arguments ['x']
    if 'y'in arguments :
        node .inputs ['Y'].default_value =arguments ['y']
    if 'z'in arguments :
        node .inputs ['Z'].default_value =arguments ['z']

    return {"status":"success","result":f"Created combine_xyz node '{node_id}'"}

def map_range_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('map_range',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeMapRange')
    node .name =node_id 

    if 'data_type'in arguments :
        node .data_type =arguments ['data_type']
    if 'interpolation_type'in arguments :
        node .interpolation_type =arguments ['interpolation_type']
    if 'clamp'in arguments :
        node .clamp =arguments ['clamp']
    if 'from_min'in arguments :
        node .inputs ['From Min'].default_value =arguments ['from_min']
    if 'from_max'in arguments :
        node .inputs ['From Max'].default_value =arguments ['from_max']
    if 'to_min'in arguments :
        node .inputs ['To Min'].default_value =arguments ['to_min']
    if 'to_max'in arguments :
        node .inputs ['To Max'].default_value =arguments ['to_max']

    return {"status":"success","result":f"Created map_range node '{node_id}'"}

def clamp_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('clamp',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeClamp')
    node .name =node_id 

    if 'clamp_type'in arguments :
        node .clamp_type =arguments ['clamp_type']
    if 'min'in arguments :
        node .inputs ['Min'].default_value =arguments ['min']
    if 'max'in arguments :
        node .inputs ['Max'].default_value =arguments ['max']

    return {"status":"success","result":f"Created clamp node '{node_id}'"}

def wavelength_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('wavelength',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeWavelength')
    node .name =node_id 

    if 'wavelength'in arguments :
        node .inputs ['Wavelength'].default_value =arguments ['wavelength']

    return {"status":"success","result":f"Created wavelength node '{node_id}'"}

def blackbody_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('blackbody',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeBlackbody')
    node .name =node_id 

    if 'temperature'in arguments :
        node .inputs ['Temperature'].default_value =arguments ['temperature']

    return {"status":"success","result":f"Created blackbody node '{node_id}'"}

def shader_to_rgb_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('shader_to_rgb',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeShaderToRGB')
    node .name =node_id 

    return {"status":"success","result":f"Created shader_to_rgb node '{node_id}'"}

