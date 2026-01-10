import bpy 
from typing import Dict ,Any 
from .management import _compositor_trees 

_node_counters ={}

def _get_node_id (node_type :str ,custom_id :str =None )->str :
    if custom_id :
        return custom_id 
    _node_counters [node_type ]=_node_counters .get (node_type ,0 )+1 
    return f"{node_type}_{_node_counters[node_type]}"

def invert_comp_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('invert_comp',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeInvert')
    node .name =node_id 

    if 'invert_rgb'in arguments :
        node .invert_rgb =arguments ['invert_rgb']
    if 'invert_alpha'in arguments :
        node .invert_alpha =arguments ['invert_alpha']

    return {"status":"success","result":f"Created invert_comp node '{node_id}'"}

def separate_rgba_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('separate_rgba',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeSepRGBA')
    node .name =node_id 

    return {"status":"success","result":f"Created separate_rgba node '{node_id}'"}

def combine_rgba_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('combine_rgba',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeCombRGBA')
    node .name =node_id 

    if 'r'in arguments :
        node .inputs ['R'].default_value =arguments ['r']
    if 'g'in arguments :
        node .inputs ['G'].default_value =arguments ['g']
    if 'b'in arguments :
        node .inputs ['B'].default_value =arguments ['b']
    if 'a'in arguments :
        node .inputs ['A'].default_value =arguments ['a']

    return {"status":"success","result":f"Created combine_rgba node '{node_id}'"}

def math_comp_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('math_comp',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeMath')
    node .name =node_id 

    if 'operation'in arguments :
        node .operation =arguments ['operation']
    if 'use_clamp'in arguments :
        node .use_clamp =arguments ['use_clamp']

    return {"status":"success","result":f"Created math_comp node '{node_id}'"}

def levels_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('levels',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeLevels')
    node .name =node_id 

    if 'channel'in arguments :
        node .channel =arguments ['channel']

    return {"status":"success","result":f"Created levels node '{node_id}'"}

def rgb_to_bw_comp_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('rgb_to_bw_comp',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeRGBToBW')
    node .name =node_id 

    return {"status":"success","result":f"Created rgb_to_bw_comp node '{node_id}'"}

def set_alpha_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('set_alpha',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeSetAlpha')
    node .name =node_id 

    if 'mode'in arguments :
        node .mode =arguments ['mode']

    return {"status":"success","result":f"Created set_alpha node '{node_id}'"}

def switch_comp_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('switch_comp',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeSwitch')
    node .name =node_id 

    if 'check'in arguments :
        node .check =arguments ['check']

    return {"status":"success","result":f"Created switch_comp node '{node_id}'"}

def mix_comp_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('mix_comp',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeMixRGB')
    node .name =node_id 

    if 'blend_type'in arguments :
        node .blend_type =arguments ['blend_type']
    if 'use_alpha'in arguments :
        node .use_alpha =arguments ['use_alpha']
    if 'use_clamp'in arguments :
        node .use_clamp =arguments ['use_clamp']

    return {"status":"success","result":f"Created mix_comp node '{node_id}'"}

