import logging 
from typing import Tuple ,Any 

from .blender_theme_integration import get_theme_color 
from .style_types import Style 
from .unified_styles import UnifiedStyles 

logger =logging .getLogger (__name__ )


class ComponentThemer :
    COMPONENT_THEMES ={
    'label':{
    'text_color':'text',
    'background_color':None ,
    'border_color':None ,
    },
    'button':{
    'text_color':'text',
    'background_color':'bg_primary',
    'border_color':'border',
    'hover_background_color':'bg_selected',
    'hover_text_color':'text_selected',
    'pressed_background_color':'bg_primary',
    'pressed_text_color':'text',
    },
    'input':{
    'text_color':'text',
    'background_color':'bg_panel',
    'border_color':'border',
    'focus_background_color':'bg_panel',
    'focus_border_color':'bg_selected',
    'focus_text_color':'text',
    'placeholder_text_color':'text_muted',
    },
    'text_input':{
    'text_color':'text',
    'background_color':'bg_panel',
    'border_color':'border',
    'focus_background_color':'bg_panel',
    'focus_border_color':'bg_selected',
    'focus_text_color':'text',
    'placeholder_text_color':'text_muted',
    },
    'container':{
    'background_color':'bg_panel',
    'border_color':'border',
    },
    'scrollview':{
    'background_color':'bg_panel',
    'border_color':'border',
    'scrollbar_color':'border',
    'scrollbar_hover_color':'bg_selected',
    },
    'dropdown':{
    'text_color':'text',
    'background_color':'bg_menu',
    'border_color':'border',
    'hover_background_color':'bg_selected',
    'hover_text_color':'text_selected',
    'selected_background_color':'bg_selected',
    'selected_text_color':'text_selected',
    },
    'message':{
    'text_color':'text',
    'background_color':'bg_panel',
    'border_color':'border',
    },
    'markdown_message':{
    'text_color':'text',
    'background_color':'bg_panel',
    'border_color':'border',
    'code_background_color':'bg_menu',
    'code_text_color':'text',
    'code_border_color':'border',
    },
    'header_button':{
    'text_color':'text',
    'background_color':'bg_primary',
    'border_color':'border',
    'hover_background_color':'bg_selected',
    'hover_text_color':'text_selected',
    },
    'icon_button':{
    'background_color':'bg_primary',
    'border_color':'border',
    'hover_background_color':'bg_selected',
    },
    'send_button':{
    'text_color':'text',
    'background_color':'bg_selected',
    'border_color':'bg_selected',
    'hover_background_color':'bg_selected',
    'hover_text_color':'text_selected',
    'disabled_background_color':'bg_primary',
    'disabled_text_color':'text_muted',
    },
    'back_button':{
    'text_color':'text',
    'background_color':'bg_primary',
    'border_color':'border',
    'hover_background_color':'bg_selected',
    'hover_text_color':'text_selected',
    },
    'navigator':{
    'background_color':'bg_panel',
    'border_color':'border',
    },
    }

    def get_component_style (self ,component_type :str ,style_property :str )->Tuple [float ,float ,float ,float ]:
        theme_config =self .COMPONENT_THEMES .get (component_type ,{})
        token =theme_config .get (style_property )
        if token :
            return get_theme_color (token )
        return (0.0 ,0.0 ,0.0 ,0.0 )

    def apply_theme_to_component (self ,component :Any ,component_type :str )->bool :
        theme_config =self .COMPONENT_THEMES .get (component_type ,{})

        for style_property ,token in theme_config .items ():
            if token and hasattr (component ,style_property ):
                color =get_theme_color (token )
                setattr (component ,style_property ,color )

        if hasattr (component ,'invalidate'):
            try :
                component .invalidate ()
            except AttributeError :
                pass 

        return True 

    def get_themed_style (self ,component_type :str )->Style :
        style =Style ()
        theme_config =self .COMPONENT_THEMES .get (component_type ,{})

        for style_property ,token in theme_config .items ():
            if token and hasattr (style ,style_property ):
                color =get_theme_color (token )
                setattr (style ,style_property ,color )

        style .font_size =UnifiedStyles .get_font_size ()
        style .padding =UnifiedStyles .get_container_padding ()
        style .border_width =UnifiedStyles .get_thin_border ()

        return style 


component_themer =ComponentThemer ()


def get_component_color (component_type :str ,style_property :str )->Tuple [float ,float ,float ,float ]:
    return component_themer .get_component_style (component_type ,style_property )


def apply_theme_to_component (component :Any ,component_type :str )->bool :
    return component_themer .apply_theme_to_component (component ,component_type )


def get_themed_component_style (component_type :str )->Style :
    return component_themer .get_themed_style (component_type )
