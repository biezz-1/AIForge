import bpy 
from typing import Dict ,Any 

def set_world_color_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    color =arguments ['color']

    world =context .scene .world 
    if not world :
        world =bpy .data .worlds .new ("World")
        context .scene .world =world 

    if not world .use_nodes :
        world .use_nodes =True 

    bg_node =None 
    for node in world .node_tree .nodes :
        if node .type =='BACKGROUND':
            bg_node =node 
            break 

    if not bg_node :
        bg_node =world .node_tree .nodes .new (type ='ShaderNodeBackground')
        output_node =None 
        for node in world .node_tree .nodes :
            if node .type =='OUTPUT_WORLD':
                output_node =node 
                break 
        if output_node :
            world .node_tree .links .new (bg_node .outputs ['Background'],output_node .inputs ['Surface'])

    bg_node .inputs ['Color'].default_value =tuple (color )+(1.0 ,)if len (color )==3 else tuple (color )

    return {"status":"success","result":f"Set world color to {color}"}

def set_world_strength_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    strength =arguments ['strength']

    world =context .scene .world 
    if not world :
        world =bpy .data .worlds .new ("World")
        context .scene .world =world 

    if not world .use_nodes :
        world .use_nodes =True 

    bg_node =None 
    for node in world .node_tree .nodes :
        if node .type =='BACKGROUND':
            bg_node =node 
            break 

    if not bg_node :
        bg_node =world .node_tree .nodes .new (type ='ShaderNodeBackground')
        output_node =None 
        for node in world .node_tree .nodes :
            if node .type =='OUTPUT_WORLD':
                output_node =node 
                break 
        if output_node :
            world .node_tree .links .new (bg_node .outputs ['Background'],output_node .inputs ['Surface'])

    bg_node .inputs ['Strength'].default_value =strength 

    return {"status":"success","result":f"Set world strength to {strength}"}

def set_world_hdri_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    hdri_path =arguments ['hdri_path']

    world =context .scene .world 
    if not world :
        world =bpy .data .worlds .new ("World")
        context .scene .world =world 

    if not world .use_nodes :
        world .use_nodes =True 

    tree =world .node_tree 
    nodes =tree .nodes 
    links =tree .links 

    nodes .clear ()

    tex_coord =nodes .new (type ='ShaderNodeTexCoord')
    mapping =nodes .new (type ='ShaderNodeMapping')
    env_tex =nodes .new (type ='ShaderNodeTexEnvironment')
    background =nodes .new (type ='ShaderNodeBackground')
    output =nodes .new (type ='ShaderNodeOutputWorld')

    links .new (tex_coord .outputs ['Generated'],mapping .inputs ['Vector'])
    links .new (mapping .outputs ['Vector'],env_tex .inputs ['Vector'])
    links .new (env_tex .outputs ['Color'],background .inputs ['Color'])
    links .new (background .outputs ['Background'],output .inputs ['Surface'])

    try :
        img =bpy .data .images .load (hdri_path )
        env_tex .image =img 
    except Exception as e :
        return {"status":"error","result":f"Failed to load HDRI: {str(e)}"}

    if 'strength'in arguments :
        background .inputs ['Strength'].default_value =arguments ['strength']
    if 'rotation'in arguments :
        mapping .inputs ['Rotation'].default_value =tuple (arguments ['rotation'])

    return {"status":"success","result":f"Set world HDRI to {hdri_path}"}

