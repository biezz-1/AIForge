import bpy 
from typing import Dict ,Any 

def create_point_light_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    name =arguments ['name']

    light_data =bpy .data .lights .new (name =name ,type ='POINT')
    light_obj =bpy .data .objects .new (name =name ,object_data =light_data )
    context .collection .objects .link (light_obj )

    if 'location'in arguments :
        light_obj .location =tuple (arguments ['location'])
    if 'energy'in arguments :
        light_data .energy =arguments ['energy']
    if 'color'in arguments :
        light_data .color =tuple (arguments ['color'])

    return {"status":"success","result":f"Created point light '{name}'"}

def create_sun_light_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    name =arguments ['name']

    light_data =bpy .data .lights .new (name =name ,type ='SUN')
    light_obj =bpy .data .objects .new (name =name ,object_data =light_data )
    context .collection .objects .link (light_obj )

    if 'location'in arguments :
        light_obj .location =tuple (arguments ['location'])
    if 'rotation'in arguments :
        light_obj .rotation_euler =tuple (arguments ['rotation'])
    if 'energy'in arguments :
        light_data .energy =arguments ['energy']
    if 'color'in arguments :
        light_data .color =tuple (arguments ['color'])
    if 'angle'in arguments :
        light_data .angle =arguments ['angle']

    return {"status":"success","result":f"Created sun light '{name}'"}

def create_spot_light_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    name =arguments ['name']

    light_data =bpy .data .lights .new (name =name ,type ='SPOT')
    light_obj =bpy .data .objects .new (name =name ,object_data =light_data )
    context .collection .objects .link (light_obj )

    if 'location'in arguments :
        light_obj .location =tuple (arguments ['location'])
    if 'rotation'in arguments :
        light_obj .rotation_euler =tuple (arguments ['rotation'])
    if 'energy'in arguments :
        light_data .energy =arguments ['energy']
    if 'color'in arguments :
        light_data .color =tuple (arguments ['color'])
    if 'spot_size'in arguments :
        light_data .spot_size =arguments ['spot_size']
    if 'spot_blend'in arguments :
        light_data .spot_blend =arguments ['spot_blend']

    return {"status":"success","result":f"Created spot light '{name}'"}

def create_area_light_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    name =arguments ['name']

    light_data =bpy .data .lights .new (name =name ,type ='AREA')
    light_obj =bpy .data .objects .new (name =name ,object_data =light_data )
    context .collection .objects .link (light_obj )

    if 'location'in arguments :
        light_obj .location =tuple (arguments ['location'])
    if 'rotation'in arguments :
        light_obj .rotation_euler =tuple (arguments ['rotation'])
    if 'energy'in arguments :
        light_data .energy =arguments ['energy']
    if 'color'in arguments :
        light_data .color =tuple (arguments ['color'])
    if 'shape'in arguments :
        light_data .shape =arguments ['shape']
    if 'size'in arguments :
        light_data .size =arguments ['size']
    if 'size_y'in arguments :
        light_data .size_y =arguments ['size_y']

    return {"status":"success","result":f"Created area light '{name}'"}

def set_light_energy_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    light_name =arguments ['light']
    energy =arguments ['energy']

    light_obj =bpy .data .objects .get (light_name )
    if not light_obj or light_obj .type !='LIGHT':
        return {"status":"error","result":f"Light '{light_name}' not found"}

    light_obj .data .energy =energy 

    return {"status":"success","result":f"Set light '{light_name}' energy to {energy}"}

def set_light_color_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    light_name =arguments ['light']
    color =arguments ['color']

    light_obj =bpy .data .objects .get (light_name )
    if not light_obj or light_obj .type !='LIGHT':
        return {"status":"error","result":f"Light '{light_name}' not found"}

    light_obj .data .color =tuple (color )

    return {"status":"success","result":f"Set light '{light_name}' color to {color}"}

def set_light_size_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    light_name =arguments ['light']
    size =arguments ['size']

    light_obj =bpy .data .objects .get (light_name )
    if not light_obj or light_obj .type !='LIGHT':
        return {"status":"error","result":f"Light '{light_name}' not found"}

    light_data =light_obj .data 

    if hasattr (light_data ,'shadow_soft_size'):
        light_data .shadow_soft_size =size 
    elif hasattr (light_data ,'size'):
        light_data .size =size 
    else :
        return {"status":"error","result":f"Light type does not support size parameter"}

    return {"status":"success","result":f"Set light '{light_name}' size to {size}"}

def set_light_angle_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    light_name =arguments ['light']
    angle =arguments ['angle']

    light_obj =bpy .data .objects .get (light_name )
    if not light_obj or light_obj .type !='LIGHT':
        return {"status":"error","result":f"Light '{light_name}' not found"}

    light_data =light_obj .data 

    if hasattr (light_data ,'spot_size'):
        light_data .spot_size =angle 
    elif hasattr (light_data ,'angle'):
        light_data .angle =angle 
    else :
        return {"status":"error","result":f"Light type does not support angle parameter"}

    return {"status":"success","result":f"Set light '{light_name}' angle to {angle}"}

def set_light_shadow_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    light_name =arguments ['light']
    use_shadow =arguments ['use_shadow']

    light_obj =bpy .data .objects .get (light_name )
    if not light_obj or light_obj .type !='LIGHT':
        return {"status":"error","result":f"Light '{light_name}' not found"}

    light_obj .data .use_shadow =use_shadow 

    return {"status":"success","result":f"Set light '{light_name}' shadows to {use_shadow}"}

def set_light_location_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    light_name =arguments ['light']
    location =arguments ['location']

    light_obj =bpy .data .objects .get (light_name )
    if not light_obj or light_obj .type !='LIGHT':
        return {"status":"error","result":f"Light '{light_name}' not found"}

    light_obj .location =tuple (location )

    return {"status":"success","result":f"Set light '{light_name}' location to {location}"}

def set_light_rotation_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    light_name =arguments ['light']
    rotation =arguments ['rotation']

    light_obj =bpy .data .objects .get (light_name )
    if not light_obj or light_obj .type !='LIGHT':
        return {"status":"error","result":f"Light '{light_name}' not found"}

    light_obj .rotation_euler =tuple (rotation )

    return {"status":"success","result":f"Set light '{light_name}' rotation to {rotation}"}

