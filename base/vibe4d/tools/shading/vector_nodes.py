import bpy 
from typing import Dict ,Any 
from .management import _shader_trees 

_node_counters ={}

def _get_node_id (node_type :str ,custom_id :str =None )->str :
    if custom_id :
        return custom_id 
    _node_counters [node_type ]=_node_counters .get (node_type ,0 )+1 
    return f"{node_type}_{_node_counters[node_type]}"

def mapping_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('mapping',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeMapping')
    node .name =node_id 

    if 'vector_type'in arguments :
        node .vector_type =arguments ['vector_type']
    if 'location'in arguments :
        node .inputs ['Location'].default_value =tuple (arguments ['location'])
    if 'rotation'in arguments :
        node .inputs ['Rotation'].default_value =tuple (arguments ['rotation'])
    if 'scale'in arguments :
        node .inputs ['Scale'].default_value =tuple (arguments ['scale'])

    return {"status":"success","result":f"Created mapping node '{node_id}'"}

def normal_map_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('normal_map',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeNormalMap')
    node .name =node_id 

    if 'space'in arguments :
        node .space =arguments ['space']
    if 'uv_map'in arguments :
        node .uv_map =arguments ['uv_map']
    if 'strength'in arguments :
        node .inputs ['Strength'].default_value =arguments ['strength']

    return {"status":"success","result":f"Created normal_map node '{node_id}'"}

def bump_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('bump',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeBump')
    node .name =node_id 

    if 'invert'in arguments :
        node .invert =arguments ['invert']
    if 'strength'in arguments :
        node .inputs ['Strength'].default_value =arguments ['strength']
    if 'distance'in arguments :
        node .inputs ['Distance'].default_value =arguments ['distance']

    return {"status":"success","result":f"Created bump node '{node_id}'"}

def vector_math_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('vector_math',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeVectorMath')
    node .name =node_id 

    if 'operation'in arguments :
        node .operation =arguments ['operation']

    return {"status":"success","result":f"Created vector_math node '{node_id}'"}

def vector_curves_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('vector_curves',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeVectorCurve')
    node .name =node_id 

    if 'fac'in arguments :
        node .inputs ['Fac'].default_value =arguments ['fac']

    return {"status":"success","result":f"Created vector_curves node '{node_id}'"}

def vector_transform_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('vector_transform',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeVectorTransform')
    node .name =node_id 

    if 'vector_type'in arguments :
        node .vector_type =arguments ['vector_type']
    if 'convert_from'in arguments :
        node .convert_from =arguments ['convert_from']
    if 'convert_to'in arguments :
        node .convert_to =arguments ['convert_to']

    return {"status":"success","result":f"Created vector_transform node '{node_id}'"}

def vector_rotate_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('vector_rotate',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeVectorRotate')
    node .name =node_id 

    if 'rotation_type'in arguments :
        node .rotation_type =arguments ['rotation_type']
    if 'invert'in arguments :
        node .invert =arguments ['invert']

    return {"status":"success","result":f"Created vector_rotate node '{node_id}'"}

def displacement_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('displacement',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeDisplacement')
    node .name =node_id 

    if 'space'in arguments :
        node .space =arguments ['space']
    if 'height'in arguments :
        node .inputs ['Height'].default_value =arguments ['height']
    if 'midlevel'in arguments :
        node .inputs ['Midlevel'].default_value =arguments ['midlevel']
    if 'scale'in arguments :
        node .inputs ['Scale'].default_value =arguments ['scale']

    return {"status":"success","result":f"Created displacement node '{node_id}'"}

def normal_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('normal',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeNormal')
    node .name =node_id 

    if 'normal'in arguments :
        node .outputs ['Normal'].default_value =tuple (arguments ['normal'])

    return {"status":"success","result":f"Created normal node '{node_id}'"}

