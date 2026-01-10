"""
Import image tool.
"""

import os 
import tempfile 
import traceback 
from typing import Dict ,Any 

import bpy 

from ...utils .logger import logger 


def import_image_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    """Import a generated or captured image into Blender scene."""
    try :
        image_id =arguments .get ("image_id","")
        import_type =arguments .get ("import_type","texture")
        custom_name =arguments .get ("name","")

        if not image_id :
            return {"status":"error","result":"image_id is required"}

        if import_type not in ["texture","image_plane","background"]:
            return {"status":"error","result":f"Invalid import_type: {import_type}. Must be texture, image_plane, or background"}

        from ...api .client import api_client 
        from ...auth .manager import auth_manager 

        if not auth_manager .is_authenticated (context ):
            return {"status":"error","result":"Not authenticated. Please log in first."}

        user_id =getattr (context .window_manager ,'vibe4d_user_id','')
        token =getattr (context .window_manager ,'vibe4d_user_token','')

        chat_id_prop =getattr (context .scene ,'vibe4d_current_chat_id','')
        if not chat_id_prop :
            return {"status":"error","result":"No active chat session"}

        logger .info (f"Downloading image {image_id} from chat {chat_id_prop}")
        success ,image_data =api_client .download_image (chat_id_prop ,image_id ,user_id ,token )

        if not success or not image_data :
            return {"status":"error","result":f"Failed to download image {image_id}"}

        temp_file =tempfile .NamedTemporaryFile (suffix =".png",delete =False )
        temp_path =temp_file .name 
        temp_file .close ()

        try :
            with open (temp_path ,'wb')as f :
                f .write (image_data )

            logger .debug (f"Wrote {len(image_data)} bytes to temp file: {temp_path}")

            if not os .path .exists (temp_path ):
                logger .error (f"Temp file was not created: {temp_path}")
                return {"status":"error","result":"Failed to create temporary image file"}

            file_size =os .path .getsize (temp_path )
            if file_size !=len (image_data ):
                logger .error (f"File size mismatch: expected {len(image_data)}, got {file_size}")
                return {"status":"error","result":"Image file size mismatch"}

            image_name =custom_name if custom_name else f"vibe4d_{image_id}"

            if import_type =="texture":
                if image_name in bpy .data .images :
                    bpy .data .images .remove (bpy .data .images [image_name ])

                logger .debug (f"Loading image from {temp_path}")
                try :
                    img =bpy .data .images .load (temp_path )
                except Exception as load_error :
                    logger .error (f"Failed to load image from {temp_path}: {str(load_error)}")
                    return {"status":"error","result":f"Blender failed to load image: {str(load_error)}"}

                img .name =image_name 
                img .pack ()

                return {
                "status":"success",
                "result":f"Image '{image_name}' loaded as texture data block",
                "image_name":image_name ,
                "type":"texture"
                }

            elif import_type =="image_plane":
                if image_name in bpy .data .images :
                    bpy .data .images .remove (bpy .data .images [image_name ])

                logger .debug (f"Loading image from {temp_path}")
                try :
                    img =bpy .data .images .load (temp_path )
                except Exception as load_error :
                    logger .error (f"Failed to load image from {temp_path}: {str(load_error)}")
                    return {"status":"error","result":f"Blender failed to load image: {str(load_error)}"}

                img .name =image_name 
                img .pack ()

                aspect_ratio =img .size [0 ]/img .size [1 ]if img .size [1 ]>0 else 1.0 

                bpy .ops .mesh .primitive_plane_add (size =2 ,location =(0 ,0 ,0 ))
                plane =context .active_object 
                plane .name =f"{image_name}_plane"
                plane .scale .x =aspect_ratio 

                mat =bpy .data .materials .new (name =f"{image_name}_mat")
                mat .use_nodes =True 
                nodes =mat .node_tree .nodes 
                nodes .clear ()

                node_tex =nodes .new (type ='ShaderNodeTexImage')
                node_tex .image =img 
                node_tex .location =(0 ,0 )

                node_bsdf =nodes .new (type ='ShaderNodeBsdfPrincipled')
                node_bsdf .location =(300 ,0 )

                node_output =nodes .new (type ='ShaderNodeOutputMaterial')
                node_output .location =(600 ,0 )

                links =mat .node_tree .links 
                links .new (node_tex .outputs ['Color'],node_bsdf .inputs ['Base Color'])
                links .new (node_tex .outputs ['Alpha'],node_bsdf .inputs ['Alpha'])
                links .new (node_bsdf .outputs ['BSDF'],node_output .inputs ['Surface'])

                mat .blend_method ='BLEND'

                plane .data .materials .append (mat )

                return {
                "status":"success",
                "result":f"Image plane '{plane.name}' created with image '{image_name}'",
                "object_name":plane .name ,
                "image_name":image_name ,
                "type":"image_plane"
                }

            elif import_type =="background":
                if image_name in bpy .data .images :
                    bpy .data .images .remove (bpy .data .images [image_name ])

                logger .debug (f"Loading image from {temp_path}")
                try :
                    img =bpy .data .images .load (temp_path )
                except Exception as load_error :
                    logger .error (f"Failed to load image from {temp_path}: {str(load_error)}")
                    return {"status":"error","result":f"Blender failed to load image: {str(load_error)}"}

                img .name =image_name 
                img .pack ()

                world =context .scene .world 
                if world is None :
                    world =bpy .data .worlds .new ("World")
                    context .scene .world =world 

                world .use_nodes =True 
                nodes =world .node_tree .nodes 
                nodes .clear ()

                node_tex =nodes .new (type ='ShaderNodeTexEnvironment')
                node_tex .image =img 
                node_tex .location =(0 ,0 )

                node_background =nodes .new (type ='ShaderNodeBackground')
                node_background .location =(300 ,0 )

                node_output =nodes .new (type ='ShaderNodeOutputWorld')
                node_output .location =(600 ,0 )

                links =world .node_tree .links 
                links .new (node_tex .outputs ['Color'],node_background .inputs ['Color'])
                links .new (node_background .outputs ['Background'],node_output .inputs ['Surface'])

                return {
                "status":"success",
                "result":f"Image '{image_name}' set as world background",
                "image_name":image_name ,
                "type":"background"
                }

        finally :
            if os .path .exists (temp_path ):
                try :
                    os .unlink (temp_path )
                except :
                    pass 

    except Exception as e :
        logger .error (f"Import image tool error: {str(e)}")
        logger .error (traceback .format_exc ())
        return {"status":"error","result":f"Import error: {str(e)}"}

