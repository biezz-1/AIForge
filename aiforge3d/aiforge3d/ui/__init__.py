"""
UI system for AIForge 3D addon.
Custom GPU-rendered overlay with components, views, and styling.
"""

import logging 

import bpy 

from .blender_theme_integration import blender_theme ,get_theme_color 
from .component_theming import component_themer ,get_component_color ,get_themed_component_style 
from .components import *
from .coordinates import CoordinateSystem 
from .layout_manager import layout_manager 
from .manager import UIManager ,ui_manager 
from .properties import register_properties ,unregister_properties 
from .renderer import UIRenderer 
from .state import UIState 
from .types import Bounds ,CursorType ,EventType ,UIEvent 
from .ui_factory import ImprovedUIFactory ,ViewState 
from .ui_state_manager import ui_state_manager ,UIStateManager 
from .unified_styles import UnifiedStyles 
from .viewport_button import viewport_button 
from .views import *

logger =logging .getLogger (__name__ )

classes =[]

__all__ =[
'UIManager',
'ui_manager',
'UIState',
'UIRenderer',
'Bounds',
'CursorType',
'EventType',
'UIEvent',
'UnifiedStyles',
'blender_theme',
'get_theme_color',
'component_themer',
'get_component_color',
'get_themed_component_style',
'ImprovedUIFactory',
'ViewState',
'layout_manager',
'CoordinateSystem',
'ui_state_manager',
'UIStateManager',
'viewport_button',
'classes',
'register_properties',
'unregister_properties',
]


def register ():
    """Register the UI system."""
    register_properties ()

    def delayed_viewport_button_enable ():
        try :
            viewport_button .enable ()
        except Exception as e :
            logger .error (f"Failed to enable viewport button: {e}")
        return None 

    bpy .app .timers .register (delayed_viewport_button_enable ,first_interval =1.0 )


def unregister ():
    """Unregister the UI system."""
    viewport_button .disable ()

    if ui_manager :
        ui_manager .cleanup ()

    try :
        from .components .url_image import cleanup_url_image_manager 
        cleanup_url_image_manager ()
    except Exception as e :
        logger .debug (f"Could not cleanup URL image manager: {e}")

    unregister_properties ()
