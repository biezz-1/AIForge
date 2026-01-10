import bpy 
from typing import Dict ,Any 
from .management import _compositor_trees 

_node_counters ={}

def _get_node_id (node_type :str ,custom_id :str =None )->str :
    if custom_id :
        return custom_id 
    _node_counters [node_type ]=_node_counters .get (node_type ,0 )+1 
    return f"{node_type}_{_node_counters[node_type]}"

def vector_blur_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('vector_blur',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeVecBlur')
    node .name =node_id 

    if 'samples'in arguments :
        node .samples =arguments ['samples']
    if 'speed_min'in arguments :
        node .speed_min =arguments ['speed_min']
    if 'speed_max'in arguments :
        node .speed_max =arguments ['speed_max']
    if 'factor'in arguments :
        node .factor =arguments ['factor']

    return {"status":"success","result":f"Created vector_blur node '{node_id}'"}

def map_uv_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('map_uv',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeMapUV')
    node .name =node_id 

    if 'alpha'in arguments :
        node .alpha =arguments ['alpha']

    return {"status":"success","result":f"Created map_uv node '{node_id}'"}

def transform_comp_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('transform_comp',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeTransform')
    node .name =node_id 

    if 'filter_type'in arguments :
        node .filter_type =arguments ['filter_type']
    if 'x'in arguments :
        node .inputs ['X'].default_value =arguments ['x']
    if 'y'in arguments :
        node .inputs ['Y'].default_value =arguments ['y']
    if 'angle'in arguments :
        node .inputs ['Angle'].default_value =arguments ['angle']
    if 'scale'in arguments :
        node .inputs ['Scale'].default_value =arguments ['scale']

    return {"status":"success","result":f"Created transform_comp node '{node_id}'"}

def scale_comp_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('scale_comp',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeScale')
    node .name =node_id 

    if 'space'in arguments :
        node .space =arguments ['space']
    if 'x'in arguments :
        node .inputs ['X'].default_value =arguments ['x']
    if 'y'in arguments :
        node .inputs ['Y'].default_value =arguments ['y']

    return {"status":"success","result":f"Created scale_comp node '{node_id}'"}

def rotate_comp_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('rotate_comp',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeRotate')
    node .name =node_id 

    if 'filter_type'in arguments :
        node .filter_type =arguments ['filter_type']
    if 'angle'in arguments :
        node .inputs ['Degr'].default_value =arguments ['angle']

    return {"status":"success","result":f"Created rotate_comp node '{node_id}'"}

def translate_comp_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('translate_comp',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeTranslate')
    node .name =node_id 

    if 'use_relative'in arguments :
        node .use_relative =arguments ['use_relative']
    if 'x'in arguments :
        node .inputs ['X'].default_value =arguments ['x']
    if 'y'in arguments :
        node .inputs ['Y'].default_value =arguments ['y']

    return {"status":"success","result":f"Created translate_comp node '{node_id}'"}

def flip_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('flip',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeFlip')
    node .name =node_id 

    if 'axis'in arguments :
        node .axis =arguments ['axis']

    return {"status":"success","result":f"Created flip node '{node_id}'"}

def displace_comp_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('displace_comp',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeDisplace')
    node .name =node_id 

    return {"status":"success","result":f"Created displace_comp node '{node_id}'"}

