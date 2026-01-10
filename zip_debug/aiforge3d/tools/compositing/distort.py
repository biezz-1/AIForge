import bpy 
from typing import Dict ,Any 
from .management import _compositor_trees 

_node_counters ={}

def _get_node_id (node_type :str ,custom_id :str =None )->str :
    if custom_id :
        return custom_id 
    _node_counters [node_type ]=_node_counters .get (node_type ,0 )+1 
    return f"{node_type}_{_node_counters[node_type]}"

def lens_distortion_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('lens_distortion',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeLensdist')
    node .name =node_id 

    if 'use_projector'in arguments :
        node .use_projector =arguments ['use_projector']
    if 'use_jitter'in arguments :
        node .use_jitter =arguments ['use_jitter']
    if 'use_fit'in arguments :
        node .use_fit =arguments ['use_fit']
    if 'distortion'in arguments :
        node .inputs ['Distort'].default_value =arguments ['distortion']
    if 'dispersion'in arguments :
        node .inputs ['Dispersion'].default_value =arguments ['dispersion']

    return {"status":"success","result":f"Created lens_distortion node '{node_id}'"}

def movie_distortion_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('movie_distortion',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeMovieDistortion')
    node .name =node_id 

    if 'distortion_type'in arguments :
        node .distortion_type =arguments ['distortion_type']
    if 'clip'in arguments :
        clip =bpy .data .movieclips .get (arguments ['clip'])
        if clip :
            node .clip =clip 

    return {"status":"success","result":f"Created movie_distortion node '{node_id}'"}

