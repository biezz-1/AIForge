import bpy 
from typing import Dict ,Any 
from .management import _compositor_trees 

_node_counters ={}

def _get_node_id (node_type :str ,custom_id :str =None )->str :
    if custom_id :
        return custom_id 
    _node_counters [node_type ]=_node_counters .get (node_type ,0 )+1 
    return f"{node_type}_{_node_counters[node_type]}"

def rgb_curves_comp_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('rgb_curves_comp',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeCurveRGB')
    node .name =node_id 

    return {"status":"success","result":f"Created rgb_curves_comp node '{node_id}'"}

def color_balance_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('color_balance',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeColorBalance')
    node .name =node_id 

    if 'correction_method'in arguments :
        node .correction_method =arguments ['correction_method']

    return {"status":"success","result":f"Created color_balance node '{node_id}'"}

def hue_saturation_comp_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('hue_saturation_comp',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeHueSat')
    node .name =node_id 

    if 'hue'in arguments :
        node .inputs ['Hue'].default_value =arguments ['hue']
    if 'saturation'in arguments :
        node .inputs ['Saturation'].default_value =arguments ['saturation']
    if 'value'in arguments :
        node .inputs ['Value'].default_value =arguments ['value']

    return {"status":"success","result":f"Created hue_saturation_comp node '{node_id}'"}

def bright_contrast_comp_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('bright_contrast_comp',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeBrightContrast')
    node .name =node_id 

    if 'bright'in arguments :
        node .inputs ['Bright'].default_value =arguments ['bright']
    if 'contrast'in arguments :
        node .inputs ['Contrast'].default_value =arguments ['contrast']

    return {"status":"success","result":f"Created bright_contrast_comp node '{node_id}'"}

def gamma_comp_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('gamma_comp',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeGamma')
    node .name =node_id 

    if 'gamma'in arguments :
        node .inputs ['Gamma'].default_value =arguments ['gamma']

    return {"status":"success","result":f"Created gamma_comp node '{node_id}'"}

def color_correction_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('color_correction',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeColorCorrection')
    node .name =node_id 

    return {"status":"success","result":f"Created color_correction node '{node_id}'"}

def color_ramp_comp_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('color_ramp_comp',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeValToRGB')
    node .name =node_id 

    return {"status":"success","result":f"Created color_ramp_comp node '{node_id}'"}

def tonemap_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('tonemap',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeTonemap')
    node .name =node_id 

    if 'tonemap_type'in arguments :
        node .tonemap_type =arguments ['tonemap_type']
    if 'key'in arguments :
        node .key =arguments ['key']
    if 'offset'in arguments :
        node .offset =arguments ['offset']
    if 'gamma'in arguments :
        node .gamma =arguments ['gamma']

    return {"status":"success","result":f"Created tonemap node '{node_id}'"}

