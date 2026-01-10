import array 
import logging 
import os 
from enum import Enum 
from typing import Optional ,Tuple 

import bpy 
import gpu 
from gpu .types import Buffer 

from .base import UIComponent 
from ..types import Bounds 

logger =logging .getLogger (__name__ )


class ImageFit (Enum ):
    FILL ="fill"
    CONTAIN ="contain"
    COVER ="cover"
    SCALE_DOWN ="scale_down"
    NONE ="none"


class ImagePosition (Enum ):
    CENTER ="center"
    TOP_LEFT ="top_left"
    TOP_CENTER ="top_center"
    TOP_RIGHT ="top_right"
    CENTER_LEFT ="center_left"
    CENTER_RIGHT ="center_right"
    BOTTOM_LEFT ="bottom_left"
    BOTTOM_CENTER ="bottom_center"
    BOTTOM_RIGHT ="bottom_right"


class ImageComponent (UIComponent ):
    def __init__ (self ,
    image_path :str ,
    x :int =0 ,
    y :int =0 ,
    width :int =100 ,
    height :int =100 ,
    fit :ImageFit =ImageFit .FILL ,
    position :ImagePosition =ImagePosition .CENTER ,
    corner_radius :int =0 ,
    tint_color :Optional [Tuple [float ,float ,float ,float ]]=None ,
    opacity :float =1.0 ,
    background_color :Optional [Tuple [float ,float ,float ,float ]]=None ,
    border_width :int =0 ,
    border_color :Tuple [float ,float ,float ,float ]=(0.5 ,0.5 ,0.5 ,1.0 )):
        super ().__init__ (x ,y ,width ,height )

        self .image_path =image_path 
        self .fit =fit 
        self .position =position 
        self .corner_radius =corner_radius 
        self .tint_color =tint_color 
        self .opacity =opacity 
        self .background_color =background_color 
        self .border_width =border_width 
        self .border_color =border_color 

        self .image_texture =None 
        self .image_loaded =False 
        self .image_data =None 
        self ._texture_creation_attempted =False 
        self .image_width =0 
        self .image_height =0 

        self ._render_bounds :Optional [Bounds ]=None 
        self ._render_texture_coords :Optional [Tuple [float ,float ,float ,float ]]=None 

        self ._load_image_data ()

    def set_image (self ,image_path :str ):
        if self .image_path !=image_path :
            self .cleanup ()
            self .image_path =image_path 
            self ._load_image_data ()

    def set_fit (self ,fit :ImageFit ):
        if self .fit !=fit :
            self .fit =fit 
            self ._invalidate_render_cache ()

    def set_image_position (self ,position :ImagePosition ):
        if self .position !=position :
            self .position =position 
            self ._invalidate_render_cache ()

    def set_position (self ,x :int ,y :int ):
        super ().set_position (x ,y )
        self ._invalidate_render_cache ()

    def set_size (self ,width :int ,height :int ):
        super ().set_size (width ,height )
        self ._invalidate_render_cache ()

    def set_corner_radius (self ,radius :int ):
        self .corner_radius =radius 

    def set_tint_color (self ,color :Optional [Tuple [float ,float ,float ,float ]]):
        self .tint_color =color 

    def set_opacity (self ,opacity :float ):
        self .opacity =max (0.0 ,min (1.0 ,opacity ))

    def _invalidate_render_cache (self ):
        self ._render_bounds =None 
        self ._render_texture_coords =None 

    def _resolve_image_path (self )->str :
        if os .path .isabs (self .image_path ):
            return self .image_path 

        addon_dir =os .path .dirname (os .path .dirname (__file__ ))

        for subdir in ("icons",""):
            path =os .path .join (addon_dir ,subdir ,self .image_path )if subdir else os .path .join (addon_dir ,self .image_path )
            if os .path .exists (path ):
                return path 

        return self .image_path 

    def _load_image_data (self ):
        if not self .image_path or not self .image_path .strip ():
            return 

        resolved_path =self ._resolve_image_path ()

        if not resolved_path or not resolved_path .strip ():
            return 

        if not os .path .exists (resolved_path ):
            if not resolved_path .startswith ("data:image"):
                if "close.png" in resolved_path:
                    logger.debug(f"Icon not found (using fallback): {resolved_path}")
                else:
                    logger .error (f"Image file not found: {resolved_path}")
            return 

        try :
            image_name =f"vibe4d_image_{hash(resolved_path) % 10000}"
            if image_name in bpy .data .images :
                try :
                    bpy .data .images .remove (bpy .data .images [image_name ])
                except Exception :
                    pass 

            self .image_data =bpy .data .images .load (resolved_path )
            self .image_data .name =image_name 

            if self .image_data .pixels is None :
                self .image_data .reload ()

            if self ._is_image_data_valid ()and self .image_data .pixels :
                self .image_width ,self .image_height =self .image_data .size 
            else :
                logger .error (f"Failed to load valid pixels for image: {self.image_path}")
                self .image_data =None 

        except Exception as e :
            logger .error (f"Error loading image file {resolved_path}: {e}")
            self .image_data =None 

    def _is_image_data_valid (self )->bool :
        if not self .image_data :
            return False 
        try :
            _ =self .image_data .name 
            return True 
        except (ReferenceError ,Exception ):
            self .image_data =None 
            return False 

    def _ensure_gpu_texture (self )->bool :
        if self ._texture_creation_attempted :
            return self .image_loaded 

        self ._texture_creation_attempted =True 

        if not self ._is_image_data_valid ():
            return False 

        try :
            if not self .image_data .pixels :
                return False 

            width ,height =self .image_data .size 
            pixel_data =array .array ('f',self .image_data .pixels )

            if self .tint_color or self .opacity <1.0 :
                self ._apply_color_transforms (pixel_data )

            gpu_buffer =Buffer ('FLOAT',len (pixel_data ),pixel_data )
            self .image_texture =gpu .types .GPUTexture (
            size =(width ,height ),
            format ='RGBA32F',
            data =gpu_buffer 
            )

            self .image_loaded =True 
            return True 

        except ReferenceError :
            self .image_data =None 
            return False 
        except Exception as e :
            logger .error (f"Failed to create GPU texture for {self.image_path}: {e}")
            return False 

    def _apply_color_transforms (self ,pixel_data :array .array ):
        tint =self .tint_color or (1.0 ,1.0 ,1.0 ,1.0 )
        opacity =self .opacity 

        for i in range (0 ,len (pixel_data ),4 ):
            pixel_data [i ]*=tint [0 ]
            pixel_data [i +1 ]*=tint [1 ]
            pixel_data [i +2 ]*=tint [2 ]
            pixel_data [i +3 ]*=tint [3 ]*opacity 

    def _calculate_render_bounds (self )->Tuple [Bounds ,Tuple [float ,float ,float ,float ]]:
        if self ._render_bounds is not None :
            return self ._render_bounds ,self ._render_texture_coords 

        default_coords =(0.0 ,0.0 ,1.0 ,1.0 )

        if not self .image_loaded or self .image_width ==0 or self .image_height ==0 :
            self ._render_bounds =self .bounds 
            self ._render_texture_coords =default_coords 
            return self ._render_bounds ,self ._render_texture_coords 

        cw ,ch =self .bounds .width ,self .bounds .height 
        iw ,ih =self .image_width ,self .image_height 

        if self .fit ==ImageFit .FILL :
            self ._render_bounds =self .bounds 
            self ._render_texture_coords =default_coords 

        elif self .fit ==ImageFit .CONTAIN or (self .fit ==ImageFit .SCALE_DOWN and (iw >cw or ih >ch )):
            self ._render_bounds ,self ._render_texture_coords =self ._calc_scaled_bounds (cw ,ch ,iw ,ih ,contain =True )

        elif self .fit ==ImageFit .COVER :
            self ._render_bounds ,self ._render_texture_coords =self ._calc_cover_bounds (cw ,ch ,iw ,ih )

        elif self .fit ==ImageFit .SCALE_DOWN :
            offset =self ._calculate_position_offset (cw ,ch ,iw ,ih )
            self ._render_bounds =Bounds (self .bounds .x +offset [0 ],self .bounds .y +offset [1 ],iw ,ih )
            self ._render_texture_coords =default_coords 

        elif self .fit ==ImageFit .NONE :
            offset =self ._calculate_position_offset (cw ,ch ,iw ,ih )
            self ._render_bounds =Bounds (self .bounds .x +offset [0 ],self .bounds .y +offset [1 ],iw ,ih )
            self ._render_texture_coords =default_coords 

        else :
            self ._render_bounds =self .bounds 
            self ._render_texture_coords =default_coords 

        return self ._render_bounds ,self ._render_texture_coords 

    def _calc_scaled_bounds (self ,cw :int ,ch :int ,iw :int ,ih :int ,contain :bool )->Tuple [Bounds ,Tuple [float ,float ,float ,float ]]:
        container_aspect =cw /ch 
        image_aspect =iw /ih 

        if image_aspect >container_aspect :
            scale =cw /iw 
        else :
            scale =ch /ih 

        sw ,sh =int (iw *scale ),int (ih *scale )
        offset =self ._calculate_position_offset (cw ,ch ,sw ,sh )

        return Bounds (self .bounds .x +offset [0 ],self .bounds .y +offset [1 ],sw ,sh ),(0.0 ,0.0 ,1.0 ,1.0 )

    def _calc_cover_bounds (self ,cw :int ,ch :int ,iw :int ,ih :int )->Tuple [Bounds ,Tuple [float ,float ,float ,float ]]:
        container_aspect =cw /ch 
        image_aspect =iw /ih 

        if image_aspect >container_aspect :
            scale =ch /ih 
            crop_ratio =cw /(iw *scale )
            x_crop =(1.0 -crop_ratio )/2.0 
            texture_coords =(x_crop ,0.0 ,1.0 -x_crop ,1.0 )
        else :
            scale =cw /iw 
            crop_ratio =ch /(ih *scale )
            y_crop =(1.0 -crop_ratio )/2.0 
            texture_coords =(0.0 ,y_crop ,1.0 ,1.0 -y_crop )

        return self .bounds ,texture_coords 

    def _calculate_position_offset (self ,cw :float ,ch :float ,content_w :float ,content_h :float )->Tuple [float ,float ]:
        hw ,hh =(cw -content_w )/2 ,(ch -content_h )/2 
        fw ,fh =cw -content_w ,ch -content_h 

        offsets ={
        ImagePosition .CENTER :(hw ,hh ),
        ImagePosition .TOP_LEFT :(0 ,fh ),
        ImagePosition .TOP_CENTER :(hw ,fh ),
        ImagePosition .TOP_RIGHT :(fw ,fh ),
        ImagePosition .CENTER_LEFT :(0 ,hh ),
        ImagePosition .CENTER_RIGHT :(fw ,hh ),
        ImagePosition .BOTTOM_LEFT :(0 ,0 ),
        ImagePosition .BOTTOM_CENTER :(hw ,0 ),
        ImagePosition .BOTTOM_RIGHT :(fw ,0 ),
        }
        return offsets .get (self .position ,(0 ,0 ))

    def render (self ,renderer ):
        if not self .visible :
            return 

        if self .background_color :
            if self .corner_radius >0 :
                renderer .draw_rounded_rect (self .bounds ,self .background_color ,self .corner_radius )
            else :
                renderer .draw_rect (self .bounds ,self .background_color )

        if not self .image_loaded and not self ._texture_creation_attempted and self ._is_image_data_valid ():
            self ._ensure_gpu_texture ()

        if self .image_loaded and self .image_texture :
            try :
                render_bounds ,texture_coords =self ._calculate_render_bounds ()

                if self .corner_radius >0 :
                    renderer .draw_rounded_textured_rect (render_bounds ,self .image_texture ,self .corner_radius ,texture_coords )
                else :
                    renderer .draw_textured_rect (
                    x =render_bounds .x ,y =render_bounds .y ,
                    width =render_bounds .width ,height =render_bounds .height ,
                    texture =self .image_texture ,texture_coords =texture_coords 
                    )
            except Exception as e :
                logger .error (f"Error rendering image {self.image_path}: {e}")
                self ._render_fallback (renderer )
        else :
            self ._render_fallback (renderer )

        if self .border_width >0 :
            if self .corner_radius >0 :
                renderer .draw_rounded_rect_outline (self .bounds ,self .border_color ,self .border_width ,self .corner_radius )
            else :
                renderer .draw_rect_outline (self .bounds ,self .border_color ,self .border_width )

    def _render_fallback (self ,renderer ):
        placeholder_color =(0.3 ,0.3 ,0.3 ,0.8 )
        if self .corner_radius >0 :
            renderer .draw_rounded_rect (self .bounds ,placeholder_color ,self .corner_radius )
        else :
            renderer .draw_rect (self .bounds ,placeholder_color )

        display_text =os .path .basename (self .image_path )
        if len (display_text )>20 :
            display_text =display_text [:17 ]+"..."

        text_x =self .bounds .x +10 
        text_y =self .bounds .y +self .bounds .height //2 
        renderer .draw_text (display_text ,text_x ,text_y ,16 ,(1.0 ,1.0 ,1.0 ,1.0 ))

    def cleanup (self ):
        self .image_texture =None 

        if self .image_data :
            try :
                if self .image_data .name in bpy .data .images :
                    bpy .data .images .remove (self .image_data )
            except (ReferenceError ,Exception ):
                pass 
            finally :
                self .image_data =None 

        self .image_loaded =False 
        self ._texture_creation_attempted =False 
        self ._invalidate_render_cache ()
