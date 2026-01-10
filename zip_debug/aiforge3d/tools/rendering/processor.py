import base64 
import os 
import tempfile 
from typing import Dict ,Any ,Optional 

import bpy 

from ...utils .logger import logger 


class RenderResultProcessor :
    """Handles image processing, encoding, and render result extraction."""

    @staticmethod 
    def process_render_file (
    output_path :str ,
    scene :bpy .types .Scene ,
    camera :bpy .types .Object ,
    render_id :str ,
    render_time :float 
    )->Dict [str ,Any ]:
        """
        Process a rendered image file and return result metadata.
        
        Args:
            output_path: Path to the rendered image file
            scene: Scene that was rendered
            camera: Camera used for rendering
            render_id: Unique identifier for this render
            render_time: Time taken to render
            
        Returns:
            Dictionary containing image data and metadata
        """

        file_size =os .path .getsize (output_path )


        with open (output_path ,'rb')as f :
            image_data =f .read ()


        width ,height =scene .render .resolution_x ,scene .render .resolution_y 
        try :

            from PIL import Image 
            with Image .open (output_path )as img :
                width ,height =img .size 
        except ImportError :

            percentage =scene .render .resolution_percentage /100.0 
            width =int (scene .render .resolution_x *percentage )
            height =int (scene .render .resolution_y *percentage )


        base64_data =base64 .b64encode (image_data ).decode ('utf-8')
        data_uri =f"data:image/png;base64,{base64_data}"


        result_data ={
        "render_id":render_id ,
        "image_data":data_uri ,
        "width":width ,
        "height":height ,
        "render_resolution":[scene .render .resolution_x ,scene .render .resolution_y ],
        "render_percentage":scene .render .resolution_percentage ,
        "size_bytes":file_size ,
        "format":"PNG",
        "render_engine":scene .render .engine ,
        "camera_name":camera .name ,
        "scene_name":scene .name ,
        "frame":scene .frame_current ,
        "output_path":output_path ,
        "render_time":render_time 
        }

        return result_data 

    @staticmethod 
    def save_existing_render_result ()->Optional [str ]:
        """
        Try to save the current render result from Blender's render buffer to a temp file.
        
        Returns:
            Path to saved file if successful, None otherwise
        """

        tmp =tempfile .NamedTemporaryFile (suffix =".png",delete =False )
        output_path =tmp .name 
        tmp .close ()


        for img in bpy .data .images :

            if img .type =='RENDER_RESULT':
                img .filepath_raw =output_path 
                img .file_format ='PNG'
                img .save ()
                logger .debug (f"Saved render result: {img.name} to {output_path}")
                return output_path 

        logger .debug ("No render result image found in buffer")

        try :
            os .unlink (output_path )
        except Exception :
            pass 
        return None 

    @staticmethod 
    def get_existing_render_result (
    scene :bpy .types .Scene ,
    camera :bpy .types .Object ,
    render_id :str 
    )->Optional [Dict [str ,Any ]]:
        """
        Check if there's an existing render result in Blender's buffer and process it.
        
        Args:
            scene: Scene to check
            camera: Camera to associate with result
            render_id: ID to assign to this result
            
        Returns:
            Processed render result dict if available, None otherwise
        """
        output_path =RenderResultProcessor .save_existing_render_result ()
        if not output_path :
            return None 

        try :

            result =RenderResultProcessor .process_render_file (
            output_path =output_path ,
            scene =scene ,
            camera =camera ,
            render_id =render_id ,
            render_time =0.0 
            )
            return result 
        finally :

            try :
                os .unlink (output_path )
            except Exception :
                pass 

