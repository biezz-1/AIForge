from abc import ABC ,abstractmethod 
from typing import Dict ,List ,Callable ,Optional ,TYPE_CHECKING 

from ..style_types import Style 
from ..types import EventType ,UIEvent ,Bounds ,CursorType 

if TYPE_CHECKING :
    from ..state import UIState 
    from ..renderer import UIRenderer 


class UIComponent (ABC ):

    def __init__ (self ,x :int =0 ,y :int =0 ,width :int =100 ,height :int =30 ):
        self .bounds =Bounds (x ,y ,width ,height )
        self .style =Style ()
        self .visible =True 
        self .focused =False 
        self .ui_state :Optional ['UIState']=None 
        self .event_handlers :Dict [EventType ,List [Callable ]]={}
        self .cursor_type =CursorType .DEFAULT 
        self .apply_themed_style ()

    def apply_themed_style (self ,style_type :str ="default"):
        from ..component_theming import get_themed_component_style ,apply_theme_to_component 
        from ..unified_styles import Styles 

        component_type =type (self ).__name__ .lower ().replace ('component','')

        try :
            self .style =get_themed_component_style (component_type )
        except Exception :
            self .style =get_themed_component_style (style_type )

        apply_theme_to_component (self ,component_type )

        if not hasattr (self .style ,'text_color'):
            self .style .text_color =Styles .Text 
        if not hasattr (self .style ,'background_color'):
            self .style .background_color =Styles .Primary 
        if not hasattr (self .style ,'border_color'):
            self .style .border_color =Styles .Border 

    def set_ui_state (self ,ui_state :'UIState'):
        self .ui_state =ui_state 

    def set_position (self ,x :int ,y :int ):
        self .bounds .x =x 
        self .bounds .y =y 

    def set_size (self ,width :int ,height :int ):
        self .bounds .width =width 
        self .bounds .height =height 

    def get_bounds (self )->Bounds :
        return self .bounds 

    def is_visible (self )->bool :
        return self .visible 

    def set_visible (self ,visible :bool ):
        self .visible =visible 

    def is_focused (self )->bool :
        return self .focused 

    def set_focused (self ,focused :bool ):
        self .focused =focused 

    def add_event_handler (self ,event_type :EventType ,handler :Callable ):
        if event_type not in self .event_handlers :
            self .event_handlers [event_type ]=[]
        self .event_handlers [event_type ].append (handler )

    def handle_event (self ,event :UIEvent )->bool :
        if event .event_type in self .event_handlers :
            for handler in self .event_handlers [event .event_type ]:
                if handler (event ):
                    return True 
        return False 

    def update_layout (self ):
        pass 

    def set_cursor_type (self ,cursor_type :CursorType ):
        self .cursor_type =cursor_type 

    def get_cursor_type (self )->CursorType :
        return self .cursor_type 

    def refresh_theme (self ):
        component_type =type (self ).__name__ .lower ().replace ('component','')
        self .apply_themed_style (component_type )
        if hasattr (self ,'invalidate'):
            self .invalidate ()

    def invalidate (self ):
        pass 

    @abstractmethod 
    def render (self ,renderer :'UIRenderer'):
        pass 
