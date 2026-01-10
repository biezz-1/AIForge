import bpy 
from typing import Dict ,Any 
from .management import _compositor_trees 

_node_counters ={}

def _get_node_id (node_type :str ,custom_id :str =None )->str :
    if custom_id :
        return custom_id 
    _node_counters [node_type ]=_node_counters .get (node_type ,0 )+1 
    return f"{node_type}_{_node_counters[node_type]}"

def keying_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('keying',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeKeying')
    node .name =node_id 

    if 'screen_balance'in arguments :
        node .screen_balance =arguments ['screen_balance']
    if 'despill_factor'in arguments :
        node .despill_factor =arguments ['despill_factor']
    if 'despill_balance'in arguments :
        node .despill_balance =arguments ['despill_balance']
    if 'edge_kernel_radius'in arguments :
        node .edge_kernel_radius =arguments ['edge_kernel_radius']
    if 'edge_kernel_tolerance'in arguments :
        node .edge_kernel_tolerance =arguments ['edge_kernel_tolerance']

    return {"status":"success","result":f"Created keying node '{node_id}'"}

def channel_key_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('channel_key',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeChannelMatte')
    node .name =node_id 

    if 'color_space'in arguments :
        node .color_space =arguments ['color_space']
    if 'matte_channel'in arguments :
        node .matte_channel =arguments ['matte_channel']
    if 'limit_method'in arguments :
        node .limit_method =arguments ['limit_method']
    if 'limit_max'in arguments :
        node .limit_max =arguments ['limit_max']
    if 'limit_min'in arguments :
        node .limit_min =arguments ['limit_min']

    return {"status":"success","result":f"Created channel_key node '{node_id}'"}

def color_key_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('color_key',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeColorMatte')
    node .name =node_id 

    if 'hue'in arguments :
        node .inputs ['Hue'].default_value =arguments ['hue']
    if 'saturation'in arguments :
        node .inputs ['Saturation'].default_value =arguments ['saturation']
    if 'value'in arguments :
        node .inputs ['Value'].default_value =arguments ['value']

    return {"status":"success","result":f"Created color_key node '{node_id}'"}

def difference_key_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('difference_key',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeDiffMatte')
    node .name =node_id 

    if 'tolerance'in arguments :
        node .tolerance =arguments ['tolerance']
    if 'falloff'in arguments :
        node .falloff =arguments ['falloff']

    return {"status":"success","result":f"Created difference_key node '{node_id}'"}

def alpha_over_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('alpha_over',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeAlphaOver')
    node .name =node_id 

    if 'use_premultiply'in arguments :
        node .use_premultiply =arguments ['use_premultiply']
    if 'premul'in arguments :
        node .premul =arguments ['premul']

    return {"status":"success","result":f"Created alpha_over node '{node_id}'"}

