import bpy 
from typing import Dict ,Any 

def add_driver_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']
    data_path =arguments ['data_path']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    index =arguments .get ('index',-1 )

    try :
        driver =obj .driver_add (data_path ,index )

        if 'expression'in arguments :
            driver .driver .expression =arguments ['expression']

        if 'type'in arguments :
            driver .driver .type =arguments ['type']

        return {"status":"success","result":f"Added driver to {data_path}"}
    except Exception as e :
        return {"status":"error","result":f"Failed to add driver: {str(e)}"}

def remove_driver_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']
    data_path =arguments ['data_path']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    index =arguments .get ('index',-1 )

    try :
        obj .driver_remove (data_path ,index )
        return {"status":"success","result":f"Removed driver from {data_path}"}
    except Exception as e :
        return {"status":"error","result":f"Failed to remove driver: {str(e)}"}

def set_driver_expression_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']
    data_path =arguments ['data_path']
    expression =arguments ['expression']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    if not obj .animation_data :
        return {"status":"error","result":f"Object has no animation data"}

    index =arguments .get ('index',-1 )

    for driver in obj .animation_data .drivers :
        if driver .data_path ==data_path :
            if index ==-1 or driver .array_index ==index :
                driver .driver .expression =expression 
                return {"status":"success","result":f"Set driver expression to '{expression}'"}

    return {"status":"error","result":f"No driver found for {data_path}"}

