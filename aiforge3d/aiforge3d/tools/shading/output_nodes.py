import bpy 
from typing import Dict ,Any 
from .management import _shader_trees 

_node_counters ={}

def _get_node_id (node_type :str ,custom_id :str =None )->str :
    if custom_id :
        return custom_id 
    _node_counters [node_type ]=_node_counters .get (node_type ,0 )+1 
    return f"{node_type}_{_node_counters[node_type]}"

def material_output_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('material_output',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeOutputMaterial')
    node .name =node_id 

    if 'is_active_output'in arguments :
        node .is_active_output =arguments ['is_active_output']
    if 'target'in arguments :
        node .target =arguments ['target']

    return {"status":"success","result":f"Created material_output node '{node_id}'"}

