"""
Unified tool display configuration.
Maps tool names to display messages, icons, and categories.
"""

from dataclasses import dataclass 
from enum import Enum 
from typing import Optional 


class ToolIcon (Enum ):
    CODE ="code"
    SCENE ="scene"
    IMAGE ="image"
    GLOBE ="globe"
    SEARCH ="search"
    SETTINGS ="settings"
    BRAIN ="brain"
    PEN ="pen"
    BUG ="bug"
    UNDO ="undo"
    VIEWPORT ="image"
    RENDER ="image"
    LIGHT ="settings"
    ANIMATION ="settings"


@dataclass 
class ToolDisplayConfig :
    started :str 
    completed :str 
    failed :str 
    icon :ToolIcon 

    def get_message (self ,status :str ,success :bool =True )->str :
        if status =="started":
            return self .started 
        return self .completed if success else self .failed 


@dataclass 
class ToolBlock :
    """Structured tool block for rendering."""
    text :str 
    icon :str 
    is_in_progress :bool =False 

    def __str__ (self )->str :
        return f"[{self.text}]"


TOOL_CONFIG ={

"execute_code":ToolDisplayConfig ("Writing code","Code executed","Code execution failed",ToolIcon .CODE ),


"query_scene":ToolDisplayConfig ("Reading scene","Scene read","Scene reading failed",ToolIcon .SCENE ),


"screenshot":ToolDisplayConfig ("Capturing viewport","Viewport captured","Capture failed",ToolIcon .IMAGE ),
"screenshot_viewport":ToolDisplayConfig ("Capturing viewport","Viewport captured","Capture failed",ToolIcon .IMAGE ),
"screenshot_camera_view":ToolDisplayConfig ("Capturing camera view","Camera view captured","Capture failed",ToolIcon .IMAGE ),
"screenshot_object":ToolDisplayConfig ("Capturing object","Object captured","Capture failed",ToolIcon .IMAGE ),


"render":ToolDisplayConfig ("Rendering scene","Render complete","Render failed",ToolIcon .RENDER ),


"move_viewport":ToolDisplayConfig ("Moving viewport","Viewport moved","Viewport move failed",ToolIcon .SCENE ),


"undo":ToolDisplayConfig ("Undoing action","Action undone","Undo failed",ToolIcon .UNDO ),


"generate_image":ToolDisplayConfig ("Generating image","Image generated","Image generation failed",ToolIcon .IMAGE ),
"import_image":ToolDisplayConfig ("Importing image","Image imported","Import failed",ToolIcon .IMAGE ),


"search_blender_changelogs":ToolDisplayConfig ("Searching changelogs","Found results","Search failed",ToolIcon .SEARCH ),
"web_search":ToolDisplayConfig ("Searching web","Found results","Web search failed",ToolIcon .GLOBE ),


"scene_context":ToolDisplayConfig ("Reading scene context","Scene context read","Context reading failed",ToolIcon .SCENE ),


"subdivision_surface":ToolDisplayConfig ("Adding subdivision","Subdivision added","Failed",ToolIcon .SETTINGS ),
"multiresolution":ToolDisplayConfig ("Adding multiresolution","Multiresolution added","Failed",ToolIcon .SETTINGS ),
"solidify":ToolDisplayConfig ("Adding solidify","Solidify added","Failed",ToolIcon .SETTINGS ),
"wireframe":ToolDisplayConfig ("Adding wireframe","Wireframe added","Failed",ToolIcon .SETTINGS ),
"skin":ToolDisplayConfig ("Adding skin","Skin added","Failed",ToolIcon .SETTINGS ),
"bevel":ToolDisplayConfig ("Adding bevel","Bevel added","Failed",ToolIcon .SETTINGS ),
"smooth":ToolDisplayConfig ("Smoothing mesh","Mesh smoothed","Failed",ToolIcon .SETTINGS ),
"displace":ToolDisplayConfig ("Adding displacement","Displacement added","Failed",ToolIcon .SETTINGS ),
"simple_deform":ToolDisplayConfig ("Adding deform","Deform added","Failed",ToolIcon .SETTINGS ),
"lattice":ToolDisplayConfig ("Adding lattice","Lattice added","Failed",ToolIcon .SETTINGS ),
"shrinkwrap":ToolDisplayConfig ("Adding shrinkwrap","Shrinkwrap added","Failed",ToolIcon .SETTINGS ),
"cast":ToolDisplayConfig ("Adding cast","Cast added","Failed",ToolIcon .SETTINGS ),
"curve":ToolDisplayConfig ("Adding curve modifier","Curve modifier added","Failed",ToolIcon .SETTINGS ),
"wave":ToolDisplayConfig ("Adding wave","Wave added","Failed",ToolIcon .SETTINGS ),
"array":ToolDisplayConfig ("Adding array","Array added","Failed",ToolIcon .SETTINGS ),
"mirror":ToolDisplayConfig ("Adding mirror","Mirror added","Failed",ToolIcon .SETTINGS ),
"screw":ToolDisplayConfig ("Adding screw","Screw added","Failed",ToolIcon .SETTINGS ),
"build":ToolDisplayConfig ("Adding build","Build added","Failed",ToolIcon .SETTINGS ),
"mask":ToolDisplayConfig ("Adding mask","Mask added","Failed",ToolIcon .SETTINGS ),
"boolean":ToolDisplayConfig ("Adding boolean","Boolean added","Failed",ToolIcon .SETTINGS ),
"remesh":ToolDisplayConfig ("Remeshing","Remesh complete","Remesh failed",ToolIcon .SETTINGS ),
"decimate":ToolDisplayConfig ("Decimating","Decimation complete","Decimation failed",ToolIcon .SETTINGS ),
"weld":ToolDisplayConfig ("Welding vertices","Vertices welded","Weld failed",ToolIcon .SETTINGS ),
"edge_split":ToolDisplayConfig ("Splitting edges","Edges split","Edge split failed",ToolIcon .SETTINGS ),
"triangulate":ToolDisplayConfig ("Triangulating","Triangulation complete","Triangulation failed",ToolIcon .SETTINGS ),
"weighted_normal":ToolDisplayConfig ("Setting normals","Normals set","Failed",ToolIcon .SETTINGS ),
"normal_edit":ToolDisplayConfig ("Editing normals","Normals edited","Failed",ToolIcon .SETTINGS ),
"vertex_weight_edit":ToolDisplayConfig ("Editing weights","Weights edited","Failed",ToolIcon .SETTINGS ),
"vertex_weight_mix":ToolDisplayConfig ("Mixing weights","Weights mixed","Failed",ToolIcon .SETTINGS ),
"vertex_weight_proximity":ToolDisplayConfig ("Setting proximity weights","Weights set","Failed",ToolIcon .SETTINGS ),


"inspect_shader_tree":ToolDisplayConfig ("Reading shader tree","Shader tree read","Failed",ToolIcon .SCENE ),
"list_shader_trees":ToolDisplayConfig ("Listing shader trees","Trees listed","Failed",ToolIcon .SCENE ),
"init_shader_tree":ToolDisplayConfig ("Initializing shader","Shader initialized","Failed",ToolIcon .SETTINGS ),
"connect_shader":ToolDisplayConfig ("Connecting nodes","Nodes connected","Failed",ToolIcon .SETTINGS ),
"disconnect_shader":ToolDisplayConfig ("Disconnecting nodes","Nodes disconnected","Failed",ToolIcon .SETTINGS ),
"remove_shader_node":ToolDisplayConfig ("Removing node","Node removed","Failed",ToolIcon .SETTINGS ),
"set_shader_param":ToolDisplayConfig ("Setting parameter","Parameter set","Failed",ToolIcon .SETTINGS ),


"texture_image":ToolDisplayConfig ("Adding texture","Texture added","Failed",ToolIcon .IMAGE ),
"texture_noise":ToolDisplayConfig ("Adding noise","Noise added","Failed",ToolIcon .SETTINGS ),
"texture_voronoi":ToolDisplayConfig ("Adding voronoi","Voronoi added","Failed",ToolIcon .SETTINGS ),
"texture_wave":ToolDisplayConfig ("Adding wave texture","Wave texture added","Failed",ToolIcon .SETTINGS ),
"texture_gradient":ToolDisplayConfig ("Adding gradient","Gradient added","Failed",ToolIcon .SETTINGS ),
"texture_checker":ToolDisplayConfig ("Adding checker","Checker added","Failed",ToolIcon .SETTINGS ),
"texture_brick":ToolDisplayConfig ("Adding brick","Brick added","Failed",ToolIcon .SETTINGS ),
"texture_magic":ToolDisplayConfig ("Adding magic","Magic added","Failed",ToolIcon .SETTINGS ),
"texture_environment":ToolDisplayConfig ("Adding environment","Environment added","Failed",ToolIcon .SETTINGS ),


"principled_bsdf":ToolDisplayConfig ("Adding shader","Shader added","Failed",ToolIcon .SETTINGS ),
"diffuse_bsdf":ToolDisplayConfig ("Adding diffuse","Diffuse added","Failed",ToolIcon .SETTINGS ),
"glossy_bsdf":ToolDisplayConfig ("Adding glossy","Glossy added","Failed",ToolIcon .SETTINGS ),
"glass_bsdf":ToolDisplayConfig ("Adding glass","Glass added","Failed",ToolIcon .SETTINGS ),
"emission":ToolDisplayConfig ("Adding emission","Emission added","Failed",ToolIcon .SETTINGS ),
"mix_shader":ToolDisplayConfig ("Mixing shaders","Shaders mixed","Failed",ToolIcon .SETTINGS ),


"create_point_light":ToolDisplayConfig ("Creating light","Light created","Failed",ToolIcon .LIGHT ),
"create_sun_light":ToolDisplayConfig ("Creating sun","Sun created","Failed",ToolIcon .LIGHT ),
"create_spot_light":ToolDisplayConfig ("Creating spotlight","Spotlight created","Failed",ToolIcon .LIGHT ),
"create_area_light":ToolDisplayConfig ("Creating area light","Area light created","Failed",ToolIcon .LIGHT ),
"set_light_energy":ToolDisplayConfig ("Setting energy","Energy set","Failed",ToolIcon .LIGHT ),
"set_light_color":ToolDisplayConfig ("Setting color","Color set","Failed",ToolIcon .LIGHT ),
"set_light_size":ToolDisplayConfig ("Setting size","Size set","Failed",ToolIcon .LIGHT ),
"set_light_angle":ToolDisplayConfig ("Setting angle","Angle set","Failed",ToolIcon .LIGHT ),
"set_light_shadow":ToolDisplayConfig ("Setting shadow","Shadow set","Failed",ToolIcon .LIGHT ),
"set_light_location":ToolDisplayConfig ("Moving light","Light moved","Failed",ToolIcon .LIGHT ),
"set_light_rotation":ToolDisplayConfig ("Rotating light","Light rotated","Failed",ToolIcon .LIGHT ),
"set_world_color":ToolDisplayConfig ("Setting world color","World color set","Failed",ToolIcon .LIGHT ),
"set_world_strength":ToolDisplayConfig ("Setting world strength","World strength set","Failed",ToolIcon .LIGHT ),
"set_world_hdri":ToolDisplayConfig ("Setting HDRI","HDRI set","Failed",ToolIcon .IMAGE ),


"insert_keyframe":ToolDisplayConfig ("Inserting keyframe","Keyframe inserted","Failed",ToolIcon .ANIMATION ),
"delete_keyframe":ToolDisplayConfig ("Deleting keyframe","Keyframe deleted","Failed",ToolIcon .ANIMATION ),
"set_interpolation":ToolDisplayConfig ("Setting interpolation","Interpolation set","Failed",ToolIcon .ANIMATION ),
"bake_animation":ToolDisplayConfig ("Baking animation","Animation baked","Failed",ToolIcon .ANIMATION ),
"set_frame":ToolDisplayConfig ("Setting frame","Frame set","Failed",ToolIcon .ANIMATION ),
"set_frame_range":ToolDisplayConfig ("Setting frame range","Frame range set","Failed",ToolIcon .ANIMATION ),
"set_fps":ToolDisplayConfig ("Setting FPS","FPS set","Failed",ToolIcon .ANIMATION ),
"add_driver":ToolDisplayConfig ("Adding driver","Driver added","Failed",ToolIcon .ANIMATION ),
"remove_driver":ToolDisplayConfig ("Removing driver","Driver removed","Failed",ToolIcon .ANIMATION ),
"set_driver_expression":ToolDisplayConfig ("Setting driver expression","Driver expression set","Failed",ToolIcon .ANIMATION ),
"create_nla_track":ToolDisplayConfig ("Creating NLA track","NLA track created","Failed",ToolIcon .ANIMATION ),
"add_nla_strip":ToolDisplayConfig ("Adding NLA strip","NLA strip added","Failed",ToolIcon .ANIMATION ),
"create_action":ToolDisplayConfig ("Creating action","Action created","Failed",ToolIcon .ANIMATION ),
"duplicate_action":ToolDisplayConfig ("Duplicating action","Action duplicated","Failed",ToolIcon .ANIMATION ),


"copy_location_constraint":ToolDisplayConfig ("Adding constraint","Constraint added","Failed",ToolIcon .SETTINGS ),
"copy_rotation_constraint":ToolDisplayConfig ("Adding constraint","Constraint added","Failed",ToolIcon .SETTINGS ),
"copy_scale_constraint":ToolDisplayConfig ("Adding constraint","Constraint added","Failed",ToolIcon .SETTINGS ),
"copy_transforms_constraint":ToolDisplayConfig ("Adding constraint","Constraint added","Failed",ToolIcon .SETTINGS ),
"track_to_constraint":ToolDisplayConfig ("Adding track constraint","Track constraint added","Failed",ToolIcon .SETTINGS ),
"limit_location_constraint":ToolDisplayConfig ("Adding limit","Limit added","Failed",ToolIcon .SETTINGS ),
"limit_rotation_constraint":ToolDisplayConfig ("Adding limit","Limit added","Failed",ToolIcon .SETTINGS ),
"limit_scale_constraint":ToolDisplayConfig ("Adding limit","Limit added","Failed",ToolIcon .SETTINGS ),
"floor_constraint":ToolDisplayConfig ("Adding floor constraint","Floor constraint added","Failed",ToolIcon .SETTINGS ),
"child_of_constraint":ToolDisplayConfig ("Adding child constraint","Child constraint added","Failed",ToolIcon .SETTINGS ),
"follow_path_constraint":ToolDisplayConfig ("Adding path constraint","Path constraint added","Failed",ToolIcon .SETTINGS ),


"init_compositor_tree":ToolDisplayConfig ("Initializing compositor","Compositor initialized","Failed",ToolIcon .SETTINGS ),
"inspect_compositor_tree":ToolDisplayConfig ("Reading compositor","Compositor read","Failed",ToolIcon .SCENE ),
"connect_compositor":ToolDisplayConfig ("Connecting nodes","Nodes connected","Failed",ToolIcon .SETTINGS ),
"disconnect_compositor":ToolDisplayConfig ("Disconnecting nodes","Nodes disconnected","Failed",ToolIcon .SETTINGS ),
"remove_compositor_node":ToolDisplayConfig ("Removing node","Node removed","Failed",ToolIcon .SETTINGS ),
"set_compositor_param":ToolDisplayConfig ("Setting parameter","Parameter set","Failed",ToolIcon .SETTINGS ),
"blur":ToolDisplayConfig ("Adding blur","Blur added","Failed",ToolIcon .SETTINGS ),
"glare":ToolDisplayConfig ("Adding glare","Glare added","Failed",ToolIcon .SETTINGS ),
"color_balance":ToolDisplayConfig ("Adjusting color","Color adjusted","Failed",ToolIcon .SETTINGS ),
"tonemap":ToolDisplayConfig ("Tonemapping","Tonemapped","Failed",ToolIcon .SETTINGS ),
"keying":ToolDisplayConfig ("Keying","Keyed","Failed",ToolIcon .SETTINGS ),
"alpha_over":ToolDisplayConfig ("Compositing","Composited","Failed",ToolIcon .SETTINGS ),
"lens_distortion":ToolDisplayConfig ("Adding distortion","Distortion added","Failed",ToolIcon .SETTINGS ),


"implement":ToolDisplayConfig ("Implementing","Implementation complete","Implementation failed",ToolIcon .CODE ),
"ask":ToolDisplayConfig ("Investigating","Investigation complete","Investigation failed",ToolIcon .BRAIN ),
}


FALLBACK_PATTERNS ={
"screenshot":ToolDisplayConfig ("Capturing viewport","Viewport captured","Capture failed",ToolIcon .IMAGE ),
"viewport":ToolDisplayConfig ("Adjusting viewport","Viewport adjusted","Viewport failed",ToolIcon .SCENE ),
"image":ToolDisplayConfig ("Processing image","Image processed","Image processing failed",ToolIcon .IMAGE ),
"shader":ToolDisplayConfig ("Modifying shader","Shader modified","Shader modification failed",ToolIcon .SETTINGS ),
"node":ToolDisplayConfig ("Modifying nodes","Nodes modified","Node modification failed",ToolIcon .SETTINGS ),
"light":ToolDisplayConfig ("Setting up lighting","Lighting configured","Lighting setup failed",ToolIcon .LIGHT ),
"compositor":ToolDisplayConfig ("Compositing","Compositing complete","Compositing failed",ToolIcon .SETTINGS ),
"comp":ToolDisplayConfig ("Compositing","Compositing complete","Compositing failed",ToolIcon .SETTINGS ),
"keyframe":ToolDisplayConfig ("Animating","Animation updated","Animation failed",ToolIcon .ANIMATION ),
"animation":ToolDisplayConfig ("Animating","Animation updated","Animation failed",ToolIcon .ANIMATION ),
"frame":ToolDisplayConfig ("Setting frame","Frame set","Frame setting failed",ToolIcon .ANIMATION ),
"constraint":ToolDisplayConfig ("Adding constraint","Constraint added","Constraint failed",ToolIcon .SETTINGS ),
"texture":ToolDisplayConfig ("Adding texture","Texture added","Texture failed",ToolIcon .IMAGE ),
"bsdf":ToolDisplayConfig ("Adding shader","Shader added","Shader failed",ToolIcon .SETTINGS ),
"driver":ToolDisplayConfig ("Modifying driver","Driver modified","Driver failed",ToolIcon .ANIMATION ),
"nla":ToolDisplayConfig ("Modifying NLA","NLA modified","NLA failed",ToolIcon .ANIMATION ),
"action":ToolDisplayConfig ("Modifying action","Action modified","Action failed",ToolIcon .ANIMATION ),
}

DEFAULT_CONFIG =ToolDisplayConfig ("Using tool","Tool completed","Tool failed",ToolIcon .SETTINGS )


def get_tool_config (tool_name :str )->ToolDisplayConfig :
    """Get configuration for a tool."""
    if tool_name in TOOL_CONFIG :
        return TOOL_CONFIG [tool_name ]

    tool_lower =tool_name .lower ()
    for pattern ,config in FALLBACK_PATTERNS .items ():
        if pattern in tool_lower :
            return config 

    return DEFAULT_CONFIG 


def get_tool_block (tool_name :str ,status :str ,success :bool =True )->ToolBlock :
    """Get a structured tool block for rendering."""
    config =get_tool_config (tool_name )
    message =config .get_message (status ,success )
    is_in_progress =status =="started"

    return ToolBlock (
    text =message ,
    icon =config .icon .value ,
    is_in_progress =is_in_progress 
    )


def get_tool_display_message (tool_name :str ,status :str ,success :bool =True )->str :
    """Get display message for a tool (legacy format with brackets)."""
    block =get_tool_block (tool_name ,status ,success )
    return str (block )


def get_completed_message_for_tool (tool_name :str ,success :bool =True )->str :
    """Get the completed display message for a tool."""
    return get_tool_display_message (tool_name ,"completed",success )


def get_tool_icon (tool_name :str )->str :
    """Get the icon name for a tool."""
    config =get_tool_config (tool_name )
    return config .icon .value 


COMPLETED_INDICATORS =frozenset ([
'code executed','execution complete','executed successfully',
'scene read','scene analyzed','analysis complete',
'found results','search completed','search finished',
'image analyzed','image processing complete','image processed',
'viewport captured','viewport capture complete','screenshot captured','capture complete',
'render captured','render complete','render finished','rendered successfully',
'properties read','settings read',
'tool completed','tool finished','execution done',
'scene modified','scene updated','objects created',
'objects added','modification complete','update complete',
'image generated','image imported','imported',
'light created','lighting configured',
'keyframe inserted','keyframe deleted','animation updated','animation baked',
'shader modified','nodes connected','parameter set',
'compositing complete','compositor initialized',
'action undone','undo complete',
])


def is_completed_tool_text (text :str )->bool :
    """Check if text indicates a completed tool operation."""
    text_lower =text .lower ()
    return any (indicator in text_lower for indicator in COMPLETED_INDICATORS )
