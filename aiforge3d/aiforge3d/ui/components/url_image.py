import logging 
import os 
import tempfile 
import threading 
import time 
import urllib .error 
import urllib .request 
from enum import Enum 
from typing import Optional ,Callable ,Dict ,Any 

import bpy 

from .image import ImageComponent ,ImageFit ,ImagePosition 
from ..coordinates import CoordinateSystem 
from ..unified_styles import Styles 

logger =logging .getLogger (__name__ )


class URLImageState (Enum ):
    IDLE ="idle"
    LOADING ="loading"
    LOADED ="loaded"
    ERROR ="error"


class URLImageManager :
    def __init__ (self ):
        self ._cache :Dict [str ,Dict [str ,Any ]]={}
        self ._lock =threading .Lock ()
        self ._active_downloads :set =set ()

    def get_cached (self ,url :str )->Dict [str ,Any ]:
        with self ._lock :
            return self ._cache .get (url ,{'state':URLImageState .IDLE })

    def set_cached (self ,url :str ,state :URLImageState ,temp_path :str =None ,error :str =None ):
        with self ._lock :
            self ._cache [url ]={'state':state ,'temp_path':temp_path ,'error':error }

    def is_downloading (self ,url :str )->bool :
        with self ._lock :
            return url in self ._active_downloads 

    def start_download (self ,url :str ):
        with self ._lock :
            self ._active_downloads .add (url )

    def finish_download (self ,url :str ):
        with self ._lock :
            self ._active_downloads .discard (url )

    def cleanup (self ):
        with self ._lock :
            for data in self ._cache .values ():
                temp_path =data .get ('temp_path')
                if temp_path and os .path .exists (temp_path ):
                    try :
                        os .unlink (temp_path )
                    except Exception :
                        pass 
            self ._cache .clear ()
            self ._active_downloads .clear ()


url_image_manager =URLImageManager ()


class URLImageComponent (ImageComponent ):
    IMAGE_SIGNATURES ={
    b'\x89PNG':'.png',
    b'\xff\xd8\xff':'.jpg',
    b'GIF':'.gif',
    }

    def __init__ (self ,
    image_url :str ,
    x :int =0 ,
    y :int =0 ,
    width :int =100 ,
    height :int =100 ,
    fit :ImageFit =ImageFit .CONTAIN ,
    position :ImagePosition =ImagePosition .CENTER ,
    corner_radius :int =8 ,
    on_load :Optional [Callable ]=None ,
    on_error :Optional [Callable [[str ],None ]]=None ,
    on_size_changed :Optional [Callable ]=None ,
    show_loading_text :bool =True ,
    show_error_text :bool =True ,
    loading_text :str ="Loading image...",
    error_text :str ="Failed to load image",
    max_height :int =None ,
    **kwargs ):
        super ().__init__ ("",x ,y ,width ,height ,fit ,position ,corner_radius ,**kwargs )

        self .image_url =image_url 
        self .state =URLImageState .IDLE 
        self .error_message :Optional [str ]=None 
        self .temp_file_path :Optional [str ]=None 

        self .on_load =on_load 
        self .on_error =on_error 
        self .on_size_changed =on_size_changed 

        self .show_loading_text =show_loading_text 
        self .show_error_text =show_error_text 
        self .loading_text =loading_text 
        self .error_text =error_text 

        self .container_width =width 
        self .max_height =CoordinateSystem .scale_int (max_height or 800 )

        self ._loading_dots =0 
        self ._loading_time =0.0 

        initial_width ,initial_height =self ._calculate_optimal_size ()
        self .set_size (initial_width ,initial_height )

        self ._init_from_cache ()

    def _init_from_cache (self ):
        cached =url_image_manager .get_cached (self .image_url )
        if cached ['state']==URLImageState .LOADED and cached .get ('temp_path'):
            self .temp_file_path =cached ['temp_path']
            self .state =URLImageState .LOADED 
            self ._update_image_path ()
        elif cached ['state']==URLImageState .ERROR :
            self .state =URLImageState .ERROR 
            self .error_message =cached .get ('error','Unknown error')
        else :
            self ._start_download ()

    def _start_download (self ):
        if not self .image_url or self .image_url .startswith ("data:"):
            return 

        if url_image_manager .is_downloading (self .image_url ):
            self .state =URLImageState .LOADING 
            return 

        cached =url_image_manager .get_cached (self .image_url )
        if cached ['state']in (URLImageState .LOADED ,URLImageState .ERROR ):
            return 

        self .state =URLImageState .LOADING 
        url_image_manager .set_cached (self .image_url ,URLImageState .LOADING )
        url_image_manager .start_download (self .image_url )

        thread =threading .Thread (target =self ._download_worker ,daemon =True )
        thread .start ()

    def _download_worker (self ):
        temp_path =None 
        try :
            download_url =self ._prepare_url ()
            headers ={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            request =urllib .request .Request (download_url ,headers =headers )

            with urllib .request .urlopen (request ,timeout =60 )as response :
                content_type =response .headers .get ('content-type','').lower ()
                data =response .read ()

            file_ext =self ._detect_format (content_type ,data )
            temp_file =tempfile .NamedTemporaryFile (suffix =file_ext ,delete =False )
            temp_path =temp_file .name 
            temp_file .write (data )
            temp_file .close ()

            if not os .path .exists (temp_path )or os .path .getsize (temp_path )==0 :
                raise Exception ("Downloaded file is empty")

            url_image_manager .set_cached (self .image_url ,URLImageState .LOADED ,temp_path )
            bpy .app .timers .register (lambda :self ._on_download_success (temp_path ),first_interval =0.1 )

        except Exception as e :
            error_msg =str (e )
            logger .error (f"Failed to download {self.image_url}: {error_msg}")
            if temp_path and os .path .exists (temp_path ):
                try :
                    os .unlink (temp_path )
                except Exception :
                    pass 
            url_image_manager .set_cached (self .image_url ,URLImageState .ERROR ,error =error_msg )
            bpy .app .timers .register (lambda :self ._on_download_error (error_msg ),first_interval =0.1 )
        finally :
            url_image_manager .finish_download (self .image_url )

    def _prepare_url (self )->str :
        if 'vibe4d.ai'not in self .image_url :
            return self .image_url 

        try :
            wm =bpy .context .window_manager 
            user_id =getattr (wm ,'vibe4d_user_id','')
            token =getattr (wm ,'vibe4d_user_token','')
            if user_id and token :
                sep ='&'if '?'in self .image_url else '?'
                return f"{self.image_url}{sep}user={user_id}&token={token}"
        except Exception :
            pass 
        return self .image_url 

    def _detect_format (self ,content_type :str ,data :bytes )->str :
        content_map ={'jpeg':'.jpg','jpg':'.jpg','png':'.png','gif':'.gif','webp':'.webp'}
        for key ,ext in content_map .items ():
            if key in content_type :
                return ext 

        for signature ,ext in self .IMAGE_SIGNATURES .items ():
            if data .startswith (signature ):
                return ext 

        if data .startswith (b'RIFF')and b'WEBP'in data [:12 ]:
            return '.webp'

        return '.png'

    def _on_download_success (self ,temp_path :str ):
        if not self .image_url :
            return None 
        self .temp_file_path =temp_path 
        self .state =URLImageState .LOADED 
        self .error_message =None 
        self ._update_image_path ()
        if self .on_load :
            try :
                self .on_load ()
            except Exception as e :
                logger .error (f"on_load callback error: {e}")
        return None 

    def _on_download_error (self ,error_msg :str ):
        if not self .image_url :
            return None 
        self .state =URLImageState .ERROR 
        self .error_message =error_msg 
        if self .on_error :
            try :
                self .on_error (error_msg )
            except Exception as e :
                logger .error (f"on_error callback error: {e}")
        return None 

    def _calculate_optimal_size (self )->tuple [int ,int ]:
        if not self .image_loaded or not self .image_width or not self .image_height :
            estimated_height =int (self .container_width *9 /16 )
            placeholder_height =min (estimated_height ,self .max_height )
            placeholder_height =max (placeholder_height ,CoordinateSystem .scale_int (100 ))
            return self .container_width ,placeholder_height 

        aspect =self .image_width /self .image_height 
        width =self .container_width 
        height =int (width /aspect )

        if height >self .max_height :
            height =self .max_height 
            width =int (height *aspect )

        return width ,height 

    def set_container_width (self ,width :int ):
        if self .container_width ==width :
            return 

        old_size =(self .bounds .width ,self .bounds .height )
        self .container_width =width 

        new_width ,new_height =self ._calculate_optimal_size ()
        self .set_size (new_width ,new_height )
        if (new_width ,new_height )!=old_size and self .on_size_changed :
            try :
                self .on_size_changed ()
            except Exception as e :
                logger .error (f"on_size_changed callback error: {e}")

    def _update_image_path (self ):
        if not self .temp_file_path or not os .path .exists (self .temp_file_path ):
            logger .error (f"Temp file not found: {self.temp_file_path}")
            return 

        old_size =(self .bounds .width ,self .bounds .height )
        self .set_image (self .temp_file_path )

        if self .image_data and not self .image_loaded :
            self ._texture_creation_attempted =False 
            self ._ensure_gpu_texture ()

        if self .image_loaded :
            optimal_width ,optimal_height =self ._calculate_optimal_size ()
            self .set_size (optimal_width ,optimal_height )

            if (optimal_width ,optimal_height )!=old_size and self .on_size_changed :
                try :
                    self .on_size_changed ()
                except Exception as e :
                    logger .error (f"on_size_changed callback error: {e}")

    def _resolve_image_path (self )->str :
        if os .path .isabs (self .image_path )and os .path .exists (self .image_path ):
            return self .image_path 
        return super ()._resolve_image_path ()

    def render (self ,renderer ):
        if not self .visible or self .bounds .width <=0 or self .bounds .height <=0 :
            return 

        if self .background_color :
            if self .corner_radius >0 :
                renderer .draw_rounded_rect (self .bounds ,self .background_color ,self .corner_radius )
            else :
                renderer .draw_rect (self .bounds ,self .background_color )

        if self .state ==URLImageState .LOADED :
            if self .image_data and not self .image_loaded and not self ._texture_creation_attempted :
                self ._ensure_gpu_texture ()

            if self .image_loaded and self .image_texture :
                super ().render (renderer )
            else :
                self ._render_error_state (renderer )
        elif self .state ==URLImageState .LOADING :
            self ._render_loading_state (renderer )
        elif self .state ==URLImageState .ERROR :
            self ._render_error_state (renderer )
        else :
            self ._render_placeholder (renderer )

        if self .border_width >0 :
            if self .corner_radius >0 :
                renderer .draw_rounded_rect_outline (self .bounds ,self .border_color ,self .border_width ,self .corner_radius )
            else :
                renderer .draw_rect_outline (self .bounds ,self .border_color ,self .border_width )

    def _render_loading_state (self ,renderer ):
        bg_color =Styles .lighten_color (Styles .Panel ,10 )
        self ._draw_state_background (renderer ,bg_color )

        if not self .show_loading_text :
            return 

        current_time =time .time ()
        if current_time -self ._loading_time >0.5 :
            self ._loading_dots =(self ._loading_dots +1 )%4 
            self ._loading_time =current_time 

        text =self .loading_text +"."*self ._loading_dots 
        self ._draw_centered_text (renderer ,text ,Styles .Text )

    def _render_error_state (self ,renderer ):
        self ._draw_state_background (renderer ,(0.8 ,0.2 ,0.2 ,0.1 ))
        if self .show_error_text :
            self ._draw_centered_text (renderer ,self .error_text ,(0.9 ,0.3 ,0.3 ,1.0 ))

    def _render_placeholder (self ,renderer ):
        bg_color =Styles .lighten_color (Styles .Panel ,5 )
        self ._draw_state_background (renderer ,bg_color )
        self ._draw_centered_text (renderer ,"Image",Styles .Text )

    def _draw_state_background (self ,renderer ,color ):
        if self .corner_radius >0 :
            renderer .draw_rounded_rect (self .bounds ,color ,self .corner_radius )
        else :
            renderer .draw_rect (self .bounds ,color )

    def _draw_centered_text (self ,renderer ,text :str ,color ):
        tw ,th =renderer .get_text_dimensions (text ,16 )
        x =self .bounds .x +(self .bounds .width -tw )//2 
        y =self .bounds .y +(self .bounds .height -th )//2 
        renderer .draw_text (text ,x ,y ,16 ,color ,0 )

    def set_url (self ,new_url :str ):
        if self .image_url ==new_url :
            return 

        self .cleanup ()
        self .image_url =new_url 
        self .state =URLImageState .IDLE 
        self .error_message =None 
        self .temp_file_path =None 
        self ._init_from_cache ()

    def retry_download (self ):
        if self .state !=URLImageState .ERROR :
            return 
        url_image_manager .set_cached (self .image_url ,URLImageState .IDLE )
        self .state =URLImageState .IDLE 
        self .error_message =None 
        self ._start_download ()

    def _ensure_gpu_texture (self )->bool :
        if self .temp_file_path and not os .path .exists (self .temp_file_path ):
            self .state =URLImageState .ERROR 
            self .error_message ="Image file was cleaned up"
            return False 

        result =super ()._ensure_gpu_texture ()
        if not result and self .state ==URLImageState .LOADED :
            logger .error (f"GPU texture creation failed for: {self.image_path}")
        return result 

    def cleanup (self ):
        super ().cleanup ()


def cleanup_url_image_manager ():
    url_image_manager .cleanup ()
