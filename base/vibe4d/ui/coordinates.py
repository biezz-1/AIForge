from typing import Tuple 

import bpy 


class CoordinateSystem :
    @staticmethod 
    def get_ui_scale ()->float :
        try :
            return bpy .context .preferences .system .ui_scale 
        except (AttributeError ,RuntimeError ):
            return 1.0 

    @staticmethod 
    def scale_value (value :float )->float :
        return value *CoordinateSystem .get_ui_scale ()

    @staticmethod 
    def scale_int (value :int )->int :
        return int (value *CoordinateSystem .get_ui_scale ())

    @staticmethod 
    def screen_to_region (screen_x :int ,screen_y :int ,area ,region )->Tuple [int ,int ]:
        if not area or not region :
            return screen_x ,screen_y 
        return screen_x -area .x ,screen_y -area .y 
