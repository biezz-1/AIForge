import bpy 
from typing import Dict ,Any 

def create_nla_track_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']
    track_name =arguments .get ('track_name','NLA Track')

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    if not obj .animation_data :
        obj .animation_data_create ()

    track =obj .animation_data .nla_tracks .new ()
    track .name =track_name 

    return {"status":"success","result":f"Created NLA track '{track_name}'"}

def add_nla_strip_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']
    action_name =arguments ['action']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    action =bpy .data .actions .get (action_name )
    if not action :
        return {"status":"error","result":f"Action '{action_name}' not found"}

    if not obj .animation_data :
        obj .animation_data_create ()

    track_name =arguments .get ('track_name')
    track =None 

    if track_name :
        for t in obj .animation_data .nla_tracks :
            if t .name ==track_name :
                track =t 
                break 

    if not track :
        if obj .animation_data .nla_tracks :
            track =obj .animation_data .nla_tracks [-1 ]
        else :
            track =obj .animation_data .nla_tracks .new ()

    frame_start =arguments .get ('frame_start',context .scene .frame_start )
    frame_end =arguments .get ('frame_end',context .scene .frame_end )

    strip =track .strips .new (action .name ,frame_start ,action )

    if 'blend_type'in arguments :
        strip .blend_type =arguments ['blend_type']
    if 'influence'in arguments :
        strip .influence =arguments ['influence']

    return {"status":"success","result":f"Added NLA strip '{action.name}' to track"}

def set_nla_blend_mode_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']
    strip_name =arguments ['strip']
    blend_type =arguments ['blend_type']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    if not obj .animation_data or not obj .animation_data .nla_tracks :
        return {"status":"error","result":f"Object has no NLA tracks"}

    for track in obj .animation_data .nla_tracks :
        for strip in track .strips :
            if strip .name ==strip_name :
                strip .blend_type =blend_type 
                return {"status":"success","result":f"Set blend mode to {blend_type}"}

    return {"status":"error","result":f"Strip '{strip_name}' not found"}

def create_action_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    action_name =arguments ['name']

    if action_name in bpy .data .actions :
        return {"status":"error","result":f"Action '{action_name}' already exists"}

    action =bpy .data .actions .new (name =action_name )

    if 'object'in arguments :
        obj_name =arguments ['object']
        obj =bpy .data .objects .get (obj_name )
        if obj :
            if not obj .animation_data :
                obj .animation_data_create ()
            obj .animation_data .action =action 

    return {"status":"success","result":f"Created action '{action_name}'"}

def duplicate_action_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    source_action_name =arguments ['source_action']
    new_action_name =arguments ['new_name']

    source_action =bpy .data .actions .get (source_action_name )
    if not source_action :
        return {"status":"error","result":f"Source action '{source_action_name}' not found"}

    new_action =source_action .copy ()
    new_action .name =new_action_name 

    return {"status":"success","result":f"Duplicated action as '{new_action_name}'"}

def push_down_action_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    obj_name =arguments ['object']

    obj =bpy .data .objects .get (obj_name )
    if not obj :
        return {"status":"error","result":f"Object '{obj_name}' not found"}

    if not obj .animation_data or not obj .animation_data .action :
        return {"status":"error","result":f"Object has no active action"}

    action =obj .animation_data .action 

    if not obj .animation_data .nla_tracks :
        track =obj .animation_data .nla_tracks .new ()
    else :
        track =obj .animation_data .nla_tracks [-1 ]

    frame_start =arguments .get ('frame_start',context .scene .frame_start )
    strip =track .strips .new (action .name ,frame_start ,action )

    obj .animation_data .action =None 

    return {"status":"success","result":f"Pushed down action '{action.name}' to NLA"}

