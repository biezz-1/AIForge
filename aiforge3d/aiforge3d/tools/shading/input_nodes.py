import bpy 
from typing import Dict ,Any 
from .management import _shader_trees 

_node_counters ={}

def _get_node_id (node_type :str ,custom_id :str =None )->str :
    if custom_id :
        return custom_id 
    _node_counters [node_type ]=_node_counters .get (node_type ,0 )+1 
    return f"{node_type}_{_node_counters[node_type]}"

def rgb_node_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('rgb',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeRGB')
    node .name =node_id 

    if 'color'in arguments :
        color =arguments ['color']
        if len (color )>=3 :
            node .outputs [0 ].default_value =(color [0 ],color [1 ],color [2 ],1.0 )

    return {"status":"success","result":f"Created rgb node '{node_id}'"}

def value_node_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('value',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeValue')
    node .name =node_id 

    if 'value'in arguments :
        node .outputs [0 ].default_value =arguments ['value']

    return {"status":"success","result":f"Created value node '{node_id}'"}

def fresnel_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('fresnel',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeFresnel')
    node .name =node_id 

    if 'ior'in arguments :
        node .inputs ['IOR'].default_value =arguments ['ior']

    return {"status":"success","result":f"Created fresnel node '{node_id}'"}

def layer_weight_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('layer_weight',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeLayerWeight')
    node .name =node_id 

    if 'blend'in arguments :
        node .inputs ['Blend'].default_value =arguments ['blend']

    return {"status":"success","result":f"Created layer_weight node '{node_id}'"}

def tangent_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('tangent',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeTangent')
    node .name =node_id 

    if 'direction_type'in arguments :
        node .direction_type =arguments ['direction_type']
    if 'axis'in arguments :
        node .axis =arguments ['axis']

    return {"status":"success","result":f"Created tangent node '{node_id}'"}

def uv_map_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('uv_map',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeUVMap')
    node .name =node_id 

    if 'uv_map'in arguments :
        node .uv_map =arguments ['uv_map']
    if 'from_instancer'in arguments :
        node .from_instancer =arguments ['from_instancer']

    return {"status":"success","result":f"Created uv_map node '{node_id}'"}

def geometry_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('geometry',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeNewGeometry')
    node .name =node_id 

    return {"status":"success","result":f"Created geometry node '{node_id}'"}

def camera_data_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('camera_data',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeCameraData')
    node .name =node_id 

    return {"status":"success","result":f"Created camera_data node '{node_id}'"}

def object_info_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('object_info',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeObjectInfo')
    node .name =node_id 

    return {"status":"success","result":f"Created object_info node '{node_id}'"}

def particle_info_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('particle_info',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeParticleInfo')
    node .name =node_id 

    return {"status":"success","result":f"Created particle_info node '{node_id}'"}

def hair_info_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('hair_info',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeHairInfo')
    node .name =node_id 

    return {"status":"success","result":f"Created hair_info node '{node_id}'"}

def volume_info_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('volume_info',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeVolumeInfo')
    node .name =node_id 

    return {"status":"success","result":f"Created volume_info node '{node_id}'"}

def attribute_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('attribute',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeAttribute')
    node .name =node_id 

    if 'attribute_name'in arguments :
        node .attribute_name =arguments ['attribute_name']
    if 'attribute_type'in arguments :
        node .attribute_type =arguments ['attribute_type']

    return {"status":"success","result":f"Created attribute node '{node_id}'"}

def vertex_color_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('vertex_color',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeVertexColor')
    node .name =node_id 

    if 'layer_name'in arguments :
        node .layer_name =arguments ['layer_name']

    return {"status":"success","result":f"Created vertex_color node '{node_id}'"}

