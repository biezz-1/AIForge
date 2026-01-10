import bpy 
from typing import Dict ,Any 
from .management import _compositor_trees 

_node_counters ={}

def _get_node_id (node_type :str ,custom_id :str =None )->str :
    if custom_id :
        return custom_id 
    _node_counters [node_type ]=_node_counters .get (node_type ,0 )+1 
    return f"{node_type}_{_node_counters[node_type]}"

def blur_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('blur',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeBlur')
    node .name =node_id 

    if 'filter_type'in arguments :
        node .filter_type =arguments ['filter_type']
    if 'size_x'in arguments :
        node .size_x =arguments ['size_x']
    if 'size_y'in arguments :
        node .size_y =arguments ['size_y']
    if 'use_relative'in arguments :
        node .use_relative =arguments ['use_relative']
    if 'use_bokeh'in arguments :
        node .use_bokeh =arguments ['use_bokeh']
    if 'use_gamma_correction'in arguments :
        node .use_gamma_correction =arguments ['use_gamma_correction']

    return {"status":"success","result":f"Created blur node '{node_id}'"}

def bilateral_blur_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('bilateral_blur',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeBilateralblur')
    node .name =node_id 

    if 'iterations'in arguments :
        node .iterations =arguments ['iterations']
    if 'sigma_color'in arguments :
        node .sigma_color =arguments ['sigma_color']
    if 'sigma_space'in arguments :
        node .sigma_space =arguments ['sigma_space']

    return {"status":"success","result":f"Created bilateral_blur node '{node_id}'"}

def dilate_erode_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('dilate_erode',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeDilateErode')
    node .name =node_id 

    if 'mode'in arguments :
        node .mode =arguments ['mode']
    if 'distance'in arguments :
        node .distance =arguments ['distance']

    return {"status":"success","result":f"Created dilate_erode node '{node_id}'"}

def filter_comp_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('filter_comp',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeFilter')
    node .name =node_id 

    if 'filter_type'in arguments :
        node .filter_type =arguments ['filter_type']

    return {"status":"success","result":f"Created filter_comp node '{node_id}'"}

def glare_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('glare',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeGlare')
    node .name =node_id 

    if 'glare_type'in arguments :
        node .glare_type =arguments ['glare_type']
    if 'quality'in arguments :
        node .quality =arguments ['quality']
    if 'mix'in arguments :
        node .mix =arguments ['mix']
    if 'threshold'in arguments :
        node .threshold =arguments ['threshold']

    return {"status":"success","result":f"Created glare node '{node_id}'"}

def defocus_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['compositor_tree_id']
    node_id =_get_node_id ('defocus',arguments .get ('node_id'))

    if tree_id not in _compositor_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_compositor_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='CompositorNodeDefocus')
    node .name =node_id 

    if 'use_zbuffer'in arguments :
        node .use_zbuffer =arguments ['use_zbuffer']
    if 'f_stop'in arguments :
        node .f_stop =arguments ['f_stop']
    if 'blur_max'in arguments :
        node .blur_max =arguments ['blur_max']
    if 'threshold'in arguments :
        node .threshold =arguments ['threshold']

    return {"status":"success","result":f"Created defocus node '{node_id}'"}

