import os 
import tempfile 
import time 
from typing import Dict ,Any ,Optional ,Callable ,List 

import bpy 
from bpy .app .handlers import persistent 

from ...utils .logger import logger 
from .job import RenderJob ,RenderStatus 
from .processor import RenderResultProcessor 


class RenderManager :
    """Manages render operations with callback-based API."""

    def __init__ (self ):
        self .active_renders :Dict [str ,RenderJob ]={}
        self .render_handlers_registered =False 
        self ._render_counter =0 
        self ._processor =RenderResultProcessor ()

    def register_handlers (self ):
        """Register Blender render event handlers."""
        if not self .render_handlers_registered :
            bpy .app .handlers .render_complete .append (self ._on_render_complete )
            bpy .app .handlers .render_cancel .append (self ._on_render_cancel )
            bpy .app .handlers .render_write .append (self ._on_render_write )
            self .render_handlers_registered =True 

    def unregister_handlers (self ):
        """Unregister Blender render event handlers."""
        if self .render_handlers_registered :
            if self ._on_render_complete in bpy .app .handlers .render_complete :
                bpy .app .handlers .render_complete .remove (self ._on_render_complete )
            if self ._on_render_cancel in bpy .app .handlers .render_cancel :
                bpy .app .handlers .render_cancel .remove (self ._on_render_cancel )
            if self ._on_render_write in bpy .app .handlers .render_write :
                bpy .app .handlers .render_write .remove (self ._on_render_write )
            self .render_handlers_registered =False 

    def start_render (
    self ,
    scene_name :Optional [str ]=None ,
    camera_name :Optional [str ]=None ,
    on_complete :Optional [Callable [[Dict [str ,Any ]],None ]]=None ,
    on_error :Optional [Callable [[str ],None ]]=None ,
    output_path :Optional [str ]=None ,
    use_temp_file :bool =False 
    )->str :
        """
        Start a new render operation.
        
        Args:
            scene_name: Name of scene to render (default: current scene)
            camera_name: Name of camera to use (default: scene's active camera)
            on_complete: Callback when render completes successfully
            on_error: Callback when render fails or is cancelled
            output_path: Where to save render (default: temp file)
            use_temp_file: Force use of temporary file
            
        Returns:
            Render ID string, or empty string on error
        """
        self ._render_counter +=1 
        render_id =f"render_{self._render_counter}_{int(time.time() * 1000)}"


        scene =bpy .data .scenes .get (scene_name )if scene_name else bpy .context .scene 
        if not scene :
            error_msg =f"Scene '{scene_name}' not found"
            if on_error :
                on_error (error_msg )
            return ""


        original_camera =scene .camera 
        if camera_name :
            camera =bpy .data .objects .get (camera_name )
            if not camera or camera .type !='CAMERA':
                error_msg =f"Camera '{camera_name}' not found or not a camera"
                if on_error :
                    on_error (error_msg )
                return ""
            scene .camera =camera 


        if not scene .camera :
            error_msg ="No active camera found in scene"
            if on_error :
                on_error (error_msg )
            return ""


        existing_result =self ._processor .get_existing_render_result (
        scene =scene ,
        camera =scene .camera ,
        render_id =render_id 
        )
        if existing_result :
            if on_complete :
                on_complete (existing_result )
            return render_id 


        if use_temp_file or not output_path :
            temp_file =tempfile .NamedTemporaryFile (suffix ='.png',delete =False )
            output_path =temp_file .name 
            temp_file .close ()


        render =scene .render 
        original_filepath =render .filepath 
        original_file_format =render .image_settings .file_format 


        job =RenderJob (
        render_id =render_id ,
        scene =scene ,
        camera =scene .camera ,
        output_path =output_path ,
        status =RenderStatus .STARTING ,
        original_camera =original_camera ,
        original_filepath =original_filepath ,
        original_file_format =original_file_format ,
        on_complete =on_complete ,
        on_error =on_error ,
        use_temp_file =use_temp_file 
        )

        self .active_renders [render_id ]=job 


        render .filepath =output_path 
        render .image_settings .file_format ='PNG'

        job .status =RenderStatus .RENDERING 


        logger .info (f"Starting render {render_id} to {output_path}")
        bpy .ops .render .render ('INVOKE_DEFAULT',animation =False ,write_still =False )

        return render_id 

    def get_render_status (self ,render_id :str )->Optional [RenderStatus ]:
        """Get the current status of a render job."""
        job =self .active_renders .get (render_id )
        return job .status if job else None 

    def get_render_result (self ,render_id :str )->Optional [Dict [str ,Any ]]:
        """Get the result data of a completed render."""
        job =self .active_renders .get (render_id )
        if job and job .is_complete ():
            return job .result_data 
        return None 

    def cancel_render (self ,render_id :str )->bool :
        """Cancel an active render operation."""
        job =self .active_renders .get (render_id )
        if not job :
            return False 

        bpy .ops .render .render (cancel =True )

        job .status =RenderStatus .CANCELLED 

        if job .on_error :
            job .on_error ("Render cancelled")

        self ._cleanup_job (render_id )
        return True 

    def get_active_renders (self )->List [str ]:
        """Get list of active render IDs."""
        return [rid for rid ,job in self .active_renders .items ()if job .is_active ()]

    def is_render_active (self ,render_id :str )->bool :
        """Check if a render is currently active."""
        job =self .active_renders .get (render_id )
        return job .is_active ()if job else False 

    def find_existing_render (
    self ,
    scene_name :Optional [str ]=None ,
    camera_name :Optional [str ]=None 
    )->Optional [Dict [str ,Any ]]:
        """
        Check if there's an existing render result in Blender's buffer.
        
        Args:
            scene_name: Scene to check (default: current scene)
            camera_name: Camera to check (default: scene's active camera)
            
        Returns:
            Render result dict if available, None otherwise
        """

        scene =bpy .data .scenes .get (scene_name )if scene_name else bpy .context .scene 
        if not scene :
            logger .warning (f"Scene '{scene_name}' not found")
            return None 

        camera =scene .camera 
        if camera_name :
            camera =bpy .data .objects .get (camera_name )
            if not camera or camera .type !='CAMERA':
                logger .warning (f"Camera '{camera_name}' not found or not a camera")
                return None 

        if not camera :
            logger .warning ("No active camera found in scene")
            return None 


        logger .info ("Checking for existing render result...")
        render_id =f"existing_{int(time.time() * 1000)}"
        existing_result =self ._processor .get_existing_render_result (
        scene =scene ,
        camera =camera ,
        render_id =render_id 
        )

        if existing_result :
            logger .info ("Found existing render result")
            return existing_result 

        logger .info ("No existing render result found")
        return None 

    def cleanup (self ):
        """Clean up all active renders and unregister handlers."""
        for render_id in list (self .active_renders .keys ()):
            self ._cleanup_job (render_id )
        self .unregister_handlers ()



    @persistent 
    def _on_render_complete (self ,scene ,depsgraph =None ):
        """Handler called when a render completes."""

        completed_job =None 
        for render_id ,job in self .active_renders .items ():
            if job .status ==RenderStatus .RENDERING and job .scene ==scene :
                completed_job =job 
                break 

        if not completed_job :
            logger .debug ("Render completed but no matching active render found")
            return 

        output_path =completed_job .output_path 


        if not os .path .exists (output_path ):
            if hasattr (scene ,'render')and hasattr (scene .render ,'result'):
                render_result =scene .render .result 
                if render_result and hasattr (render_result ,'save_render'):
                    render_result .save_render (output_path )
                    logger .info (f"Saved render result to {output_path}")
                else :
                    error_msg ="Render completed but no render result available"
                    logger .error (error_msg )
                    if completed_job .on_error :
                        completed_job .on_error (error_msg )
                    self ._cleanup_job (completed_job .render_id )
                    return 
            else :
                error_msg ="Render completed but output file not found"
                logger .error (error_msg )
                if completed_job .on_error :
                    completed_job .on_error (error_msg )
                self ._cleanup_job (completed_job .render_id )
                return 


        result_data =self ._processor .process_render_file (
        output_path =output_path ,
        scene =completed_job .scene ,
        camera =completed_job .camera ,
        render_id =completed_job .render_id ,
        render_time =completed_job .get_render_time ()
        )

        completed_job .result_data =result_data 
        completed_job .status =RenderStatus .COMPLETE 


        if completed_job .on_complete :
            completed_job .on_complete (result_data )

        logger .info (f"Render {completed_job.render_id} completed successfully")


        def cleanup_later ():
            self ._cleanup_job (completed_job .render_id )
            return None 

        bpy .app .timers .register (cleanup_later ,first_interval =1.0 )

    @persistent 
    def _on_render_cancel (self ,scene ,depsgraph =None ):
        """Handler called when a render is cancelled."""

        for render_id ,job in list (self .active_renders .items ()):
            if job .status ==RenderStatus .RENDERING and job .scene ==scene :
                job .status =RenderStatus .CANCELLED 

                if job .on_error :
                    job .on_error ("Render was cancelled")

                self ._cleanup_job (render_id )

    @persistent 
    def _on_render_write (self ,scene ,depsgraph =None ):
        """Handler called after each frame is written."""
        logger .debug (f"Render frame written for scene: {scene.name}")



    def _cleanup_job (self ,render_id :str ):
        """Clean up render job resources."""
        job =self .active_renders .get (render_id )
        if not job :
            return 


        scene =job .scene 
        if scene and scene .render :
            scene .render .filepath =job .original_filepath 
            scene .render .image_settings .file_format =job .original_file_format 


        if job .original_camera :
            scene .camera =job .original_camera 


        if job .use_temp_file :
            output_path =job .output_path 
            if output_path and os .path .exists (output_path ):
                try :
                    os .unlink (output_path )
                except Exception as e :
                    logger .warning (f"Failed to clean up temporary file: {e}")


        del self .active_renders [render_id ]

        logger .debug (f"Cleaned up render {render_id}")



render_manager =RenderManager ()
