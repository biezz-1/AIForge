import hashlib 
import logging 
from dataclasses import dataclass 
from typing import Dict ,Tuple ,Optional ,Any 

import bpy 

logger =logging .getLogger (__name__ )


@dataclass 
class ThemeToken :
    token :str 
    blender_path :str 
    description :str 
    fallback_color :Tuple [float ,float ,float ,float ]


class BlenderThemeIntegration :
    THEME_TOKENS ={
    'bg_primary':ThemeToken (
    token ='bg_primary',
    blender_path ='user_interface.wcol_regular.inner',
    description ='Primary background color',
    fallback_color =(0.33 ,0.33 ,0.33 ,1.0 )
    ),
    'bg_panel':ThemeToken (
    token ='bg_panel',
    blender_path ='user_interface.wcol_box.inner',
    description ='Panel background color',
    fallback_color =(0.11 ,0.11 ,0.11 ,1.0 )
    ),
    'bg_selected':ThemeToken (
    token ='bg_selected',
    blender_path ='user_interface.wcol_menu.inner_sel',
    description ='Selected background color',
    fallback_color =(0.28 ,0.45 ,0.70 ,1.0 )
    ),
    'border':ThemeToken (
    token ='border',
    blender_path ='user_interface.wcol_regular.outline',
    description ='Border color',
    fallback_color =(0.24 ,0.24 ,0.24 ,1.0 )
    ),
    'text':ThemeToken (
    token ='text',
    blender_path ='user_interface.wcol_regular.text',
    description ='Primary text color',
    fallback_color =(0.90 ,0.90 ,0.90 ,1.0 )
    ),
    'text_selected':ThemeToken (
    token ='text_selected',
    blender_path ='user_interface.wcol_regular.text_sel',
    description ='Selected text color',
    fallback_color =(1.0 ,1.0 ,1.0 ,1.0 )
    ),
    'text_muted':ThemeToken (
    token ='text_muted',
    blender_path ='user_interface.wcol_menu_back.text',
    description ='Muted text color',
    fallback_color =(0.60 ,0.60 ,0.60 ,1.0 )
    ),
    'bg_menu':ThemeToken (
    token ='bg_menu',
    blender_path ='user_interface.wcol_menu.inner',
    description ='Menu background color',
    fallback_color =(0.16 ,0.16 ,0.16 ,1.0 )
    ),
    }

    def __init__ (self ):
        self ._cached_theme_hash :Optional [str ]=None 
        self ._cached_colors :Dict [str ,Tuple [float ,float ,float ,float ]]={}
        self ._update_colors ()

    def _calculate_theme_hash (self )->str :
        theme =bpy .context .preferences .themes [0 ]
        theme_values =[]

        for token_info in self .THEME_TOKENS .values ():
            try :
                color =self ._get_blender_color_by_path (theme ,token_info .blender_path )
                theme_values .append (tuple (color [:3 ]))
            except Exception :
                theme_values .append (token_info .fallback_color [:3 ])

        try :
            dpi =bpy .context .preferences .system .dpi 
            theme_values .append (dpi )
        except :
            theme_values .append (72 )

        return hashlib .md5 (str (theme_values ).encode ()).hexdigest ()

    def _get_blender_color_by_path (self ,theme :Any ,path :str )->Tuple [float ,float ,float ,float ]:
        obj =theme 
        for part in path .split ('.'):
            obj =getattr (obj ,part )

        if hasattr (obj ,'__len__')and len (obj )>=3 :
            r ,g ,b =obj [:3 ]
            a =obj [3 ]if len (obj )>=4 else 1.0 

            if path in ['user_interface.wcol_box.inner','user_interface.wcol_regular.inner']:
                a =1.0 

            return (float (r ),float (g ),float (b ),float (a ))
        else :
            raise ValueError (f"Invalid color object at path: {path}")

    def _update_colors (self )->bool :
        current_hash =self ._calculate_theme_hash ()

        if current_hash ==self ._cached_theme_hash :
            return False 

        theme =bpy .context .preferences .themes [0 ]
        new_colors ={}

        for token ,token_info in self .THEME_TOKENS .items ():
            try :
                color =self ._get_blender_color_by_path (theme ,token_info .blender_path )
                new_colors [token ]=color 
            except Exception :
                new_colors [token ]=token_info .fallback_color 

        self ._cached_colors =new_colors 
        self ._cached_theme_hash =current_hash 
        return True 

    def get_color (self ,token :str )->Tuple [float ,float ,float ,float ]:
        self ._update_colors ()
        if token in self ._cached_colors :
            return self ._cached_colors [token ]
        elif token in self .THEME_TOKENS :
            return self .THEME_TOKENS [token ].fallback_color 
        else :
            return (1.0 ,1.0 ,1.0 ,1.0 )

    def get_all_colors (self )->Dict [str ,Tuple [float ,float ,float ,float ]]:
        self ._update_colors ()
        return self ._cached_colors .copy ()

    def check_for_changes (self )->bool :
        return self ._update_colors ()

    def get_token_info (self ,token :str )->Optional [ThemeToken ]:
        return self .THEME_TOKENS .get (token )


blender_theme =BlenderThemeIntegration ()


def get_theme_color (token :str )->Tuple [float ,float ,float ,float ]:
    return blender_theme .get_color (token )


def check_theme_changes ()->bool :
    return blender_theme .check_for_changes ()


def get_all_theme_colors ()->Dict [str ,Tuple [float ,float ,float ,float ]]:
    return blender_theme .get_all_colors ()
