

from .execution .executor import code_executor 
from .rendering .manager import render_manager 
from .manager import tools_manager 
from .query import scene_query_engine 
from .import api 
from .api import (
query_scene ,
execute_code ,
viewport ,
screenshot_object ,
screenshot ,
screenshot_viewport ,
get_scene_context ,
undo ,
)

classes =[]

__all__ =[
'classes',
'code_executor',
'tools_manager',
'render_manager',
'scene_query_engine',
'api',
'query_scene',
'execute_code',
'viewport',
'screenshot_object',
'screenshot',
'screenshot_viewport',
'get_scene_context',
'undo',
]


def register ():
    render_manager .register_handlers ()


def unregister ():
    render_manager .cleanup ()
