import bpy 
from typing import Dict ,Any 
from .management import _shader_trees 

_node_counters ={}

def _get_node_id (node_type :str ,custom_id :str =None )->str :
    if custom_id :
        return custom_id 
    _node_counters [node_type ]=_node_counters .get (node_type ,0 )+1 
    return f"{node_type}_{_node_counters[node_type]}"

def texture_image_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('texture_image',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeTexImage')
    node .name =node_id 

    if 'image'in arguments :
        img =bpy .data .images .get (arguments ['image'])
        if img :
            node .image =img 
    if 'interpolation'in arguments :
        node .interpolation =arguments ['interpolation']
    if 'projection'in arguments :
        node .projection =arguments ['projection']
    if 'extension'in arguments :
        node .extension =arguments ['extension']

    return {"status":"success","result":f"Created texture_image node '{node_id}'"}

def texture_noise_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('texture_noise',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeTexNoise')
    node .name =node_id 

    if 'scale'in arguments :
        node .inputs ['Scale'].default_value =arguments ['scale']
    if 'detail'in arguments :
        node .inputs ['Detail'].default_value =arguments ['detail']
    if 'roughness'in arguments :
        node .inputs ['Roughness'].default_value =arguments ['roughness']
    if 'distortion'in arguments :
        node .inputs ['Distortion'].default_value =arguments ['distortion']

    return {"status":"success","result":f"Created texture_noise node '{node_id}'"}

def texture_voronoi_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('texture_voronoi',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeTexVoronoi')
    node .name =node_id 

    if 'distance'in arguments :
        node .distance =arguments ['distance']
    if 'feature'in arguments :
        node .feature =arguments ['feature']
    if 'scale'in arguments :
        node .inputs ['Scale'].default_value =arguments ['scale']
    if 'randomness'in arguments :
        node .inputs ['Randomness'].default_value =arguments ['randomness']

    return {"status":"success","result":f"Created texture_voronoi node '{node_id}'"}

def texture_wave_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('texture_wave',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeTexWave')
    node .name =node_id 

    if 'wave_type'in arguments :
        node .wave_type =arguments ['wave_type']
    if 'wave_profile'in arguments :
        node .wave_profile =arguments ['wave_profile']
    if 'scale'in arguments :
        node .inputs ['Scale'].default_value =arguments ['scale']
    if 'distortion'in arguments :
        node .inputs ['Distortion'].default_value =arguments ['distortion']
    if 'detail'in arguments :
        node .inputs ['Detail'].default_value =arguments ['detail']
    if 'detail_scale'in arguments :
        node .inputs ['Detail Scale'].default_value =arguments ['detail_scale']

    return {"status":"success","result":f"Created texture_wave node '{node_id}'"}

def texture_musgrave_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('texture_musgrave',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeTexMusgrave')
    node .name =node_id 

    if 'musgrave_type'in arguments :
        node .musgrave_type =arguments ['musgrave_type']
    if 'scale'in arguments :
        node .inputs ['Scale'].default_value =arguments ['scale']
    if 'detail'in arguments :
        node .inputs ['Detail'].default_value =arguments ['detail']
    if 'dimension'in arguments :
        node .inputs ['Dimension'].default_value =arguments ['dimension']
    if 'lacunarity'in arguments :
        node .inputs ['Lacunarity'].default_value =arguments ['lacunarity']

    return {"status":"success","result":f"Created texture_musgrave node '{node_id}'"}

def texture_gradient_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('texture_gradient',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeTexGradient')
    node .name =node_id 

    if 'gradient_type'in arguments :
        node .gradient_type =arguments ['gradient_type']

    return {"status":"success","result":f"Created texture_gradient node '{node_id}'"}

def texture_checker_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('texture_checker',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeTexChecker')
    node .name =node_id 

    if 'scale'in arguments :
        node .inputs ['Scale'].default_value =arguments ['scale']

    return {"status":"success","result":f"Created texture_checker node '{node_id}'"}

def texture_brick_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('texture_brick',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeTexBrick')
    node .name =node_id 

    if 'offset'in arguments :
        node .offset =arguments ['offset']
    if 'offset_frequency'in arguments :
        node .offset_frequency =arguments ['offset_frequency']
    if 'squash'in arguments :
        node .squash =arguments ['squash']
    if 'squash_frequency'in arguments :
        node .squash_frequency =arguments ['squash_frequency']

    return {"status":"success","result":f"Created texture_brick node '{node_id}'"}

def texture_magic_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('texture_magic',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeTexMagic')
    node .name =node_id 

    if 'turbulence_depth'in arguments :
        node .turbulence_depth =arguments ['turbulence_depth']

    return {"status":"success","result":f"Created texture_magic node '{node_id}'"}

def texture_white_noise_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('texture_white_noise',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeTexWhiteNoise')
    node .name =node_id 

    return {"status":"success","result":f"Created texture_white_noise node '{node_id}'"}

def texture_environment_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('texture_environment',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeTexEnvironment')
    node .name =node_id 

    if 'image'in arguments :
        img =bpy .data .images .get (arguments ['image'])
        if img :
            node .image =img 
    if 'interpolation'in arguments :
        node .interpolation =arguments ['interpolation']
    if 'projection'in arguments :
        node .projection =arguments ['projection']

    return {"status":"success","result":f"Created texture_environment node '{node_id}'"}

def texture_gabor_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('texture_gabor',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeTexGabor')
    node .name =node_id 

    if 'gabor_type'in arguments :
        node .gabor_type =arguments ['gabor_type']

    return {"status":"success","result":f"Created texture_gabor node '{node_id}'"}

def texture_ies_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('texture_ies',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeTexIES')
    node .name =node_id 

    if 'filepath'in arguments :
        node .filepath =arguments ['filepath']
    if 'mode'in arguments :
        node .mode =arguments ['mode']

    return {"status":"success","result":f"Created texture_ies node '{node_id}'"}

def texture_pointdensity_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('texture_pointdensity',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeTexPointDensity')
    node .name =node_id 

    if 'point_source'in arguments :
        node .point_source =arguments ['point_source']
    if 'object'in arguments :
        obj =bpy .data .objects .get (arguments ['object'])
        if obj :
            node .object =obj 
    if 'space'in arguments :
        node .space =arguments ['space']
    if 'radius'in arguments :
        node .radius =arguments ['radius']

    return {"status":"success","result":f"Created texture_pointdensity node '{node_id}'"}

