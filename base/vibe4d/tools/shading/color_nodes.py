import bpy 
from typing import Dict ,Any 
from .management import _shader_trees 

_node_counters ={}

def _get_node_id (node_type :str ,custom_id :str =None )->str :
    if custom_id :
        return custom_id 
    _node_counters [node_type ]=_node_counters .get (node_type ,0 )+1 
    return f"{node_type}_{_node_counters[node_type]}"

def mix_rgb_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('mix_rgb',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeMix')
    node .name =node_id 
    node .data_type ='RGBA'

    if 'blend_type'in arguments :
        node .blend_type =arguments ['blend_type']
    if 'factor'in arguments :
        node .inputs ['Factor'].default_value =arguments ['factor']

    return {"status":"success","result":f"Created mix_rgb node '{node_id}'"}

def color_ramp_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('color_ramp',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeValToRGB')
    node .name =node_id 

    if 'interpolation'in arguments :
        node .color_ramp .interpolation =arguments ['interpolation']

    return {"status":"success","result":f"Created color_ramp node '{node_id}'"}

def invert_color_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('invert_color',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeInvert')
    node .name =node_id 

    if 'fac'in arguments :
        node .inputs ['Fac'].default_value =arguments ['fac']

    return {"status":"success","result":f"Created invert_color node '{node_id}'"}

def hue_saturation_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('hue_saturation',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeHueSaturation')
    node .name =node_id 

    if 'hue'in arguments :
        node .inputs ['Hue'].default_value =arguments ['hue']
    if 'saturation'in arguments :
        node .inputs ['Saturation'].default_value =arguments ['saturation']
    if 'value'in arguments :
        node .inputs ['Value'].default_value =arguments ['value']
    if 'fac'in arguments :
        node .inputs ['Fac'].default_value =arguments ['fac']

    return {"status":"success","result":f"Created hue_saturation node '{node_id}'"}

def bright_contrast_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('bright_contrast',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeBrightContrast')
    node .name =node_id 

    if 'bright'in arguments :
        node .inputs ['Bright'].default_value =arguments ['bright']
    if 'contrast'in arguments :
        node .inputs ['Contrast'].default_value =arguments ['contrast']

    return {"status":"success","result":f"Created bright_contrast node '{node_id}'"}

def gamma_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('gamma',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeGamma')
    node .name =node_id 

    if 'gamma'in arguments :
        node .inputs ['Gamma'].default_value =arguments ['gamma']

    return {"status":"success","result":f"Created gamma node '{node_id}'"}

def rgb_curves_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('rgb_curves',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeRGBCurve')
    node .name =node_id 

    if 'fac'in arguments :
        node .inputs ['Fac'].default_value =arguments ['fac']

    return {"status":"success","result":f"Created rgb_curves node '{node_id}'"}

def combine_color_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('combine_color',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeCombineColor')
    node .name =node_id 

    if 'mode'in arguments :
        node .mode =arguments ['mode']
    if 'red'in arguments :
        node .inputs [0 ].default_value =arguments ['red']
    if 'green'in arguments :
        node .inputs [1 ].default_value =arguments ['green']
    if 'blue'in arguments :
        node .inputs [2 ].default_value =arguments ['blue']

    return {"status":"success","result":f"Created combine_color node '{node_id}'"}

def separate_color_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('separate_color',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeSeparateColor')
    node .name =node_id 

    if 'mode'in arguments :
        node .mode =arguments ['mode']

    return {"status":"success","result":f"Created separate_color node '{node_id}'"}

