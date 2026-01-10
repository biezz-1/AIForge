import bpy 
from typing import Dict ,Any 
from .management import _compositor_trees 

_node_counters ={}

def _get_node_id (node_type :str ,custom_id :str =None )->str :
    if custom_id :
        return custom_id 
    _node_counters [node_type ]=_node_counters .get (node_type ,0 )+1 
    return f"{node_type}_{_node_counters[node_type]}"

def render_layers_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('render_layers',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeRLayers')
    node .name =node_id 

    if 'scene'in arguments :
        scene =bpy .data .scenes .get (arguments ['scene'])
        if scene :
            node .scene =scene 
    if 'layer'in arguments :
        node .layer =arguments ['layer']

    return {"status":"success","result":f"Created render_layers node '{node_id}'"}

def image_input_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('image_input',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeImage')
    node .name =node_id 

    if 'image'in arguments :
        img =bpy .data .images .get (arguments ['image'])
        if img :
            node .image =img 

    return {"status":"success","result":f"Created image_input node '{node_id}'"}

def composite_output_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('composite_output',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeComposite')
    node .name =node_id 

    if 'use_alpha'in arguments :
        node .use_alpha =arguments ['use_alpha']

    return {"status":"success","result":f"Created composite_output node '{node_id}'"}

def viewer_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('viewer',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeViewer')
    node .name =node_id 

    if 'use_alpha'in arguments :
        node .use_alpha =arguments ['use_alpha']

    return {"status":"success","result":f"Created viewer node '{node_id}'"}

def file_output_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('file_output',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeOutputFile')
    node .name =node_id 

    if 'base_path'in arguments :
        node .base_path =arguments ['base_path']
    if 'format'in arguments :
        node .format .file_format =arguments ['format']

    return {"status":"success","result":f"Created file_output node '{node_id}'"}

