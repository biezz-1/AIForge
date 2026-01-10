import math 
import time 
from typing import Tuple 

from .base import UIComponent 
from ..blender_theme_integration import get_theme_color 
from ..coordinates import CoordinateSystem 
from ..unified_styles import Styles 


class ActivityIndicator (UIComponent ):

    def __init__ (self ,text :str ="Thinking...",x :int =0 ,y :int =0 ,width :int =200 ,height :int =24 ):
        super ().__init__ (x ,y ,width ,height )
        self .text =text 
        self .is_animated =True 
        self ._animation_start_time =time .time ()
        self ._pulse_duration =1.2 
        self ._dot_radius_base =int (4 *CoordinateSystem .get_ui_scale ())
        self ._dot_radius_max =int (6 *CoordinateSystem .get_ui_scale ())
        self ._dot_spacing =int (12 *CoordinateSystem .get_ui_scale ())
        self ._text_offset =int (24 *CoordinateSystem .get_ui_scale ())
        self .style .text_color =get_theme_color ('text_muted')
        self .style .background_color =(0 ,0 ,0 ,0 )

    def set_text (self ,text :str ):
        self .text =text 

    def get_text (self )->str :
        return self .text 

    def _get_pulse_value (self )->float :
        elapsed =time .time ()-self ._animation_start_time 
        phase =(elapsed %self ._pulse_duration )/self ._pulse_duration 
        return (math .sin (phase *2 *math .pi )+1 )/2 

    def _get_dot_color (self ,pulse :float )->Tuple [float ,float ,float ,float ]:
        base_color =get_theme_color ('text')
        min_alpha =0.3 
        max_alpha =1.0 
        alpha =min_alpha +(max_alpha -min_alpha )*pulse 
        return (base_color [0 ],base_color [1 ],base_color [2 ],alpha )

    def _get_dot_radius (self ,pulse :float )->float :
        return self ._dot_radius_base +(self ._dot_radius_max -self ._dot_radius_base )*pulse 

    def render (self ,renderer ):
        if not self .visible :
            return 

        pulse =self ._get_pulse_value ()
        dot_color =self ._get_dot_color (pulse )
        dot_radius =self ._get_dot_radius (pulse )

        dot_center_x =self .bounds .x +self ._dot_spacing 
        dot_center_y =self .bounds .y +self .bounds .height //2 

        self ._draw_circle (renderer ,dot_center_x ,dot_center_y ,dot_radius ,dot_color )

        font_size =Styles .get_font_size ("small")
        text_x =self .bounds .x +self ._text_offset 
        text_y =self .bounds .y +(self .bounds .height -font_size )//2 

        renderer .draw_text (
        self .text ,
        text_x ,
        text_y ,
        font_size ,
        self .style .text_color 
        )

    def _draw_circle (self ,renderer ,center_x :float ,center_y :float ,radius :float ,color :Tuple [float ,float ,float ,float ]):
        import gpu 
        from gpu_extras .batch import batch_for_shader 

        segments =16 
        vertices =[(center_x ,center_y )]
        indices =[]

        for i in range (segments +1 ):
            angle =(i /segments )*2 *math .pi 
            x =center_x +radius *math .cos (angle )
            y =center_y +radius *math .sin (angle )
            vertices .append ((x ,y ))
            if i >0 :
                indices .append ((0 ,i ,i +1 if i <segments else 1 ))

        shader =gpu .shader .from_builtin ('UNIFORM_COLOR')
        batch =batch_for_shader (shader ,'TRIS',{"pos":vertices },indices =indices )

        gpu .state .blend_set ('ALPHA')
        shader .bind ()
        shader .uniform_float ("color",color )
        batch .draw (shader )
        gpu .state .blend_set ('NONE')

    def auto_size (self ,renderer )->Tuple [int ,int ]:
        font_size =Styles .get_font_size ("small")
        text_width ,text_height =renderer .get_text_dimensions (self .text ,font_size )
        total_width =self ._text_offset +int (text_width )+int (8 *CoordinateSystem .get_ui_scale ())
        total_height =max (int (text_height )+int (8 *CoordinateSystem .get_ui_scale ()),int (24 *CoordinateSystem .get_ui_scale ()))
        return total_width ,total_height 

