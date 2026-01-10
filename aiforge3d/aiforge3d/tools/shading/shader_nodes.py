import bpy 
from typing import Dict ,Any 
from .management import _shader_trees 

_node_counters ={}

def _get_node_id (node_type :str ,custom_id :str =None )->str :
    if custom_id :
        return custom_id 
    _node_counters [node_type ]=_node_counters .get (node_type ,0 )+1 
    return f"{node_type}_{_node_counters[node_type]}"

def principled_bsdf_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('principled_bsdf',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeBsdfPrincipled')
    node .name =node_id 

    param_map ={
    'base_color':'Base Color',
    'metallic':'Metallic',
    'roughness':'Roughness',
    'ior':'IOR',
    'alpha':'Alpha',
    'transmission':'Transmission',
    'emission_color':'Emission Color',
    'emission_strength':'Emission Strength',
    'specular':'Specular IOR Level',
    'subsurface':'Subsurface Weight',
    'subsurface_radius':'Subsurface Radius',
    'subsurface_color':'Subsurface Color',
    'sheen':'Sheen Weight',
    'clearcoat':'Coat Weight',
    'clearcoat_roughness':'Coat Roughness'
    }

    for arg_key ,socket_name in param_map .items ():
        if arg_key in arguments and socket_name in node .inputs :
            node .inputs [socket_name ].default_value =arguments [arg_key ]

    return {"status":"success","result":f"Created principled_bsdf node '{node_id}'"}

def diffuse_bsdf_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('diffuse_bsdf',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeBsdfDiffuse')
    node .name =node_id 

    if 'color'in arguments :
        node .inputs ['Color'].default_value =tuple (arguments ['color'])+(1.0 ,)if len (arguments ['color'])==3 else tuple (arguments ['color'])
    if 'roughness'in arguments :
        node .inputs ['Roughness'].default_value =arguments ['roughness']

    return {"status":"success","result":f"Created diffuse_bsdf node '{node_id}'"}

def glossy_bsdf_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('glossy_bsdf',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeBsdfGlossy')
    node .name =node_id 

    if 'distribution'in arguments :
        node .distribution =arguments ['distribution']
    if 'color'in arguments :
        node .inputs ['Color'].default_value =tuple (arguments ['color'])+(1.0 ,)if len (arguments ['color'])==3 else tuple (arguments ['color'])
    if 'roughness'in arguments :
        node .inputs ['Roughness'].default_value =arguments ['roughness']

    return {"status":"success","result":f"Created glossy_bsdf node '{node_id}'"}

def transparent_bsdf_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('transparent_bsdf',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeBsdfTransparent')
    node .name =node_id 

    if 'color'in arguments :
        node .inputs ['Color'].default_value =tuple (arguments ['color'])+(1.0 ,)if len (arguments ['color'])==3 else tuple (arguments ['color'])

    return {"status":"success","result":f"Created transparent_bsdf node '{node_id}'"}

def translucent_bsdf_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('translucent_bsdf',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeBsdfTranslucent')
    node .name =node_id 

    if 'color'in arguments :
        node .inputs ['Color'].default_value =tuple (arguments ['color'])+(1.0 ,)if len (arguments ['color'])==3 else tuple (arguments ['color'])

    return {"status":"success","result":f"Created translucent_bsdf node '{node_id}'"}

def emission_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('emission',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeEmission')
    node .name =node_id 

    if 'color'in arguments :
        node .inputs ['Color'].default_value =tuple (arguments ['color'])+(1.0 ,)if len (arguments ['color'])==3 else tuple (arguments ['color'])
    if 'strength'in arguments :
        node .inputs ['Strength'].default_value =arguments ['strength']

    return {"status":"success","result":f"Created emission node '{node_id}'"}

def glass_bsdf_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('glass_bsdf',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeBsdfGlass')
    node .name =node_id 

    if 'distribution'in arguments :
        node .distribution =arguments ['distribution']
    if 'color'in arguments :
        node .inputs ['Color'].default_value =tuple (arguments ['color'])+(1.0 ,)if len (arguments ['color'])==3 else tuple (arguments ['color'])
    if 'roughness'in arguments :
        node .inputs ['Roughness'].default_value =arguments ['roughness']
    if 'ior'in arguments :
        node .inputs ['IOR'].default_value =arguments ['ior']

    return {"status":"success","result":f"Created glass_bsdf node '{node_id}'"}

def refraction_bsdf_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('refraction_bsdf',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeBsdfRefraction')
    node .name =node_id 

    if 'distribution'in arguments :
        node .distribution =arguments ['distribution']
    if 'color'in arguments :
        node .inputs ['Color'].default_value =tuple (arguments ['color'])+(1.0 ,)if len (arguments ['color'])==3 else tuple (arguments ['color'])
    if 'roughness'in arguments :
        node .inputs ['Roughness'].default_value =arguments ['roughness']
    if 'ior'in arguments :
        node .inputs ['IOR'].default_value =arguments ['ior']

    return {"status":"success","result":f"Created refraction_bsdf node '{node_id}'"}

def subsurface_scattering_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('subsurface_scattering',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeSubsurfaceScattering')
    node .name =node_id 

    if 'falloff'in arguments :
        node .falloff =arguments ['falloff']
    if 'color'in arguments :
        node .inputs ['Color'].default_value =tuple (arguments ['color'])+(1.0 ,)if len (arguments ['color'])==3 else tuple (arguments ['color'])
    if 'scale'in arguments :
        node .inputs ['Scale'].default_value =arguments ['scale']
    if 'radius'in arguments :
        node .inputs ['Radius'].default_value =tuple (arguments ['radius'])

    return {"status":"success","result":f"Created subsurface_scattering node '{node_id}'"}

def mix_shader_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('mix_shader',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeMixShader')
    node .name =node_id 

    if 'fac'in arguments :
        node .inputs ['Fac'].default_value =arguments ['fac']

    return {"status":"success","result":f"Created mix_shader node '{node_id}'"}

def add_shader_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('add_shader',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeAddShader')
    node .name =node_id 

    return {"status":"success","result":f"Created add_shader node '{node_id}'"}

def principled_volume_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('principled_volume',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeVolumePrincipled')
    node .name =node_id 

    if 'density'in arguments :
        node .inputs ['Density'].default_value =arguments ['density']
    if 'color'in arguments :
        node .inputs ['Color'].default_value =tuple (arguments ['color'])+(1.0 ,)if len (arguments ['color'])==3 else tuple (arguments ['color'])
    if 'anisotropy'in arguments :
        node .inputs ['Anisotropy'].default_value =arguments ['anisotropy']

    return {"status":"success","result":f"Created principled_volume node '{node_id}'"}

def volume_absorption_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('volume_absorption',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeVolumeAbsorption')
    node .name =node_id 

    if 'color'in arguments :
        node .inputs ['Color'].default_value =tuple (arguments ['color'])+(1.0 ,)if len (arguments ['color'])==3 else tuple (arguments ['color'])
    if 'density'in arguments :
        node .inputs ['Density'].default_value =arguments ['density']

    return {"status":"success","result":f"Created volume_absorption node '{node_id}'"}

def volume_scatter_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('volume_scatter',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeVolumeScatter')
    node .name =node_id 

    if 'color'in arguments :
        node .inputs ['Color'].default_value =tuple (arguments ['color'])+(1.0 ,)if len (arguments ['color'])==3 else tuple (arguments ['color'])
    if 'density'in arguments :
        node .inputs ['Density'].default_value =arguments ['density']
    if 'anisotropy'in arguments :
        node .inputs ['Anisotropy'].default_value =arguments ['anisotropy']

    return {"status":"success","result":f"Created volume_scatter node '{node_id}'"}

def background_shader_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('background_shader',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeBackground')
    node .name =node_id 

    if 'color'in arguments :
        node .inputs ['Color'].default_value =tuple (arguments ['color'])+(1.0 ,)if len (arguments ['color'])==3 else tuple (arguments ['color'])
    if 'strength'in arguments :
        node .inputs ['Strength'].default_value =arguments ['strength']

    return {"status":"success","result":f"Created background_shader node '{node_id}'"}

def holdout_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('holdout',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeHoldout')
    node .name =node_id 

    return {"status":"success","result":f"Created holdout node '{node_id}'"}

def anisotropic_bsdf_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('anisotropic_bsdf',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeBsdfAnisotropic')
    node .name =node_id 

    if 'distribution'in arguments :
        node .distribution =arguments ['distribution']
    if 'color'in arguments :
        node .inputs ['Color'].default_value =tuple (arguments ['color'])+(1.0 ,)if len (arguments ['color'])==3 else tuple (arguments ['color'])
    if 'roughness'in arguments :
        node .inputs ['Roughness'].default_value =arguments ['roughness']
    if 'anisotropy'in arguments :
        node .inputs ['Anisotropy'].default_value =arguments ['anisotropy']
    if 'rotation'in arguments :
        node .inputs ['Rotation'].default_value =arguments ['rotation']

    return {"status":"success","result":f"Created anisotropic_bsdf node '{node_id}'"}

def toon_bsdf_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('toon_bsdf',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeBsdfToon')
    node .name =node_id 

    if 'component'in arguments :
        node .component =arguments ['component']
    if 'color'in arguments :
        node .inputs ['Color'].default_value =tuple (arguments ['color'])+(1.0 ,)if len (arguments ['color'])==3 else tuple (arguments ['color'])
    if 'size'in arguments :
        node .inputs ['Size'].default_value =arguments ['size']
    if 'smooth'in arguments :
        node .inputs ['Smooth'].default_value =arguments ['smooth']

    return {"status":"success","result":f"Created toon_bsdf node '{node_id}'"}

def hair_bsdf_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('hair_bsdf',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeBsdfHair')
    node .name =node_id 

    if 'component'in arguments :
        node .component =arguments ['component']
    if 'color'in arguments :
        node .inputs ['Color'].default_value =tuple (arguments ['color'])+(1.0 ,)if len (arguments ['color'])==3 else tuple (arguments ['color'])
    if 'offset'in arguments :
        node .inputs ['Offset'].default_value =arguments ['offset']
    if 'roughness_u'in arguments :
        node .inputs ['RoughnessU'].default_value =arguments ['roughness_u']
    if 'roughness_v'in arguments :
        node .inputs ['RoughnessV'].default_value =arguments ['roughness_v']

    return {"status":"success","result":f"Created hair_bsdf node '{node_id}'"}

def principled_hair_bsdf_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('principled_hair_bsdf',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeBsdfHairPrincipled')
    node .name =node_id 

    if 'parametrization'in arguments :
        node .parametrization =arguments ['parametrization']
    if 'color'in arguments :
        node .inputs ['Color'].default_value =tuple (arguments ['color'])+(1.0 ,)if len (arguments ['color'])==3 else tuple (arguments ['color'])
    if 'melanin'in arguments :
        node .inputs ['Melanin'].default_value =arguments ['melanin']
    if 'roughness'in arguments :
        node .inputs ['Roughness'].default_value =arguments ['roughness']

    return {"status":"success","result":f"Created principled_hair_bsdf node '{node_id}'"}

def velvet_bsdf_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('velvet_bsdf',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeBsdfVelvet')
    node .name =node_id 

    if 'color'in arguments :
        node .inputs ['Color'].default_value =tuple (arguments ['color'])+(1.0 ,)if len (arguments ['color'])==3 else tuple (arguments ['color'])
    if 'sigma'in arguments :
        node .inputs ['Sigma'].default_value =arguments ['sigma']

    return {"status":"success","result":f"Created velvet_bsdf node '{node_id}'"}

def sheen_bsdf_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    tree_id =arguments ['shader_tree_id']
    node_id =_get_node_id ('sheen_bsdf',arguments .get ('node_id'))

    if tree_id not in _shader_trees :
        return {"status":"error","result":f"Tree {tree_id} not found"}

    tree =_shader_trees [tree_id ].node_tree 
    node =tree .nodes .new (type ='ShaderNodeBsdfSheen')
    node .name =node_id 

    if 'distribution'in arguments :
        node .distribution =arguments ['distribution']
    if 'color'in arguments :
        node .inputs ['Color'].default_value =tuple (arguments ['color'])+(1.0 ,)if len (arguments ['color'])==3 else tuple (arguments ['color'])
    if 'roughness'in arguments :
        node .inputs ['Roughness'].default_value =arguments ['roughness']

    return {"status":"success","result":f"Created sheen_bsdf node '{node_id}'"}

