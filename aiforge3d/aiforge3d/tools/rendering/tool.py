"""
Render tool - check for existing renders.
"""

import base64 
import traceback 
from typing import Dict ,Any 

from .manager import render_manager 
from ..helpers import upload_image_to_server 
from ...utils .logger import logger 


def render_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    """Check for and return existing render results."""
    try :
        scene_name =arguments .get ("scene_name",None )
        camera_name =arguments .get ("camera_name",None )

        existing_result =render_manager .find_existing_render (
        scene_name =scene_name ,
        camera_name =camera_name 
        )

        if existing_result :
            result_with_upload =add_image_id_to_render_result (existing_result ,context )
            return {"status":"success","result":result_with_upload }


        return {
        "status":"success",
        "result":{
        "message":"No render result found. Ask user if you should render image with execute tool or they can do that themselves"
        }
        }

    except Exception as e :
        logger .error (f"Render check failed: {str(e)}")
        logger .error (traceback .format_exc ())
        return {"status":"error","result":f"Render check failed: {str(e)}"}


def add_image_id_to_render_result (result_data :Dict [str ,Any ],context )->Dict [str ,Any ]:
    """Add image_id to render result by uploading the image."""
    try :
        if not result_data or "image_data"not in result_data :
            return result_data 

        image_data_uri =result_data ["image_data"]
        data_uri_prefix ="data:image/png;base64,"

        if image_data_uri .startswith (data_uri_prefix ):
            base64_part =image_data_uri [len (data_uri_prefix ):]
            image_bytes =base64 .b64decode (base64_part )
            image_id =upload_image_to_server (image_bytes ,"render",context )

            if image_id :
                result_data ["image_id"]=image_id 
                logger .debug (f"Added image_id {image_id} to render result")

        return result_data 

    except Exception as e :
        logger .warning (f"Failed to add image_id to render result: {str(e)}")
        return result_data 

