"""
High-level chat client API
"""

import sys 
from typing import Dict ,Any ,Optional ,List ,Tuple ,Callable 

import bpy 

from ..utils .logger import logger 
from .websocket_client import WebSocketClient 
from .response_handler import ResponseHandler 


class ChatClient :
    """High-level API for LLM chat via WebSocket"""


    DEFAULT_MODEL ="gemini-3-pro"
    SOFTWARE_NAME ="blender"
    DEFAULT_HISTORY_MESSAGE_LIMIT =10 

    FALLBACK_ADDON_INFO ={
    "name":"Vibe4D",
    "version":"0.3.0",
    "author":"Vibe4D",
    "description":"AI-powered Blender addon",
    "category":"Development"
    }

    def __init__ (self ):
        self ._ws_client =WebSocketClient ()
        self ._response_handler =ResponseHandler ()

    def send_chat (
    self ,
    context ,
    prompt :str ,
    user_id :str ,
    token :str ,
    model :Optional [str ]=None ,
    include_history :bool =True ,
    callbacks :Optional [Dict [str ,Callable ]]=None 
    )->bool :
        """
        Send chat request
        
        Args:
            context: Blender context
            prompt: User prompt
            user_id: User ID for authentication
            token: Auth token
            model: Optional model override
            include_history: Whether to include chat history
            callbacks: Event callbacks dict with keys:
                - on_output_chunk: (data, response) -> None
                - on_status: (data, response) -> None
                - on_tool_call_request: (data, response) -> None
                - on_tool_started: (data, response) -> None
                - on_tool_completed: (data, response) -> None
                - on_web_search_started: (data, response) -> None
                - on_web_search_completed: (data, response) -> None
                - on_error: (error_msg) -> None
                - on_complete: (response) -> None
        
        Returns:
            True if request started successfully
        """
        try :

            request_data =self ._build_request (
            context =context ,
            prompt =prompt ,
            user_id =user_id ,
            token =token ,
            model =model ,
            include_history =include_history 
            )


            self ._response_handler .start_new_response (callbacks or {})


            return self ._ws_client .connect (
            request_data =request_data ,
            on_message =lambda msg :self ._response_handler .handle_message (
            msg ,self ._ws_client .send 
            ),
            on_error =lambda err :self ._handle_error (err ,callbacks ),
            on_close =lambda code ,msg :self ._handle_close (code ,msg ,callbacks )
            )

        except Exception as e :
            logger .error (f"Failed to send chat request: {str(e)}")
            if callbacks and 'on_error'in callbacks :
                callbacks ['on_error'](f"Failed to send request: {str(e)}")
            return False 

    def close (self ):
        """Close connection"""
        self ._ws_client .close ()

    def is_ready (self )->bool :
        """Check if ready for new request"""
        return self ._ws_client .is_ready ()

    def is_connected (self )->bool :
        """Check if currently connected"""
        return self ._ws_client .is_connected ()



    def _build_request (
    self ,
    context ,
    prompt :str ,
    user_id :str ,
    token :str ,
    model :Optional [str ]=None ,
    include_history :bool =True 
    )->Dict [str ,Any ]:
        """Build chat request payload"""
        selected_model ,instruction =self ._get_model_and_instruction (context )
        selected_model =model or selected_model 

        instructions =self ._to_instruction_array (instruction )
        addon_info =self ._get_addon_info ()


        messages =[]
        if include_history :
            recent_messages =self ._get_chat_messages_from_history (
            context ,
            limit =self .DEFAULT_HISTORY_MESSAGE_LIMIT 
            )
            messages .extend (recent_messages )

        messages .append ({
        "role":"user",
        "content":prompt .strip ()
        })

        schema_summary =self ._get_schema_summary (context )

        from ..utils .history_manager import history_manager 
        chat_id =history_manager .get_current_chat_id (context )
        history_manager .ensure_chat_on_server (context ,chat_id )

        request ={
        "user":user_id ,
        "token":token ,
        "chat_id":chat_id ,
        "messages":messages ,
        "model":selected_model ,
        "instructions":instructions ,
        "tables_schemas_summary":schema_summary ,
        "software":{
        "name":self .SOFTWARE_NAME ,
        "version":self ._get_blender_version ()
        },
        "addon":{
        "version":addon_info ["version"],
        "name":addon_info ["name"]
        }
        }

        logger .debug (f"Built chat request with chat_id={chat_id}, {len(messages)} messages")
        return request 

    def _get_model_and_instruction (self ,context )->Tuple [str ,str ]:
        """Get model and instruction from context"""
        model =getattr (context .scene ,'vibe4d_model',self .DEFAULT_MODEL )
        instruction =getattr (context .scene ,'vibe4d_custom_instruction','')
        return model ,instruction 

    def _get_schema_summary (self ,context )->str :
        """Get scene schema summary"""
        try :
            from ..tools .query import scene_query_engine 
            return scene_query_engine .get_llm_friendly_schema_summary (context )
        except Exception as e :
            logger .warning (f"Failed to get schema summary: {str(e)}")
            return ""

    def _get_chat_messages_from_history (self ,context ,limit :int )->List [Dict [str ,Any ]]:
        """Get recent chat messages from history"""
        try :
            from ..utils .history_manager import history_manager 
            messages =history_manager .get_chat_messages (context )
            return messages [-limit :]if len (messages )>limit else messages 
        except Exception as e :
            logger .error (f"Failed to get chat messages from history: {str(e)}")
            return []

    def _get_blender_version (self )->str :
        """Get Blender version string"""
        try :
            version =bpy .app .version 
            return f"{version[0]}.{version[1]}"
        except Exception as e :
            logger .error (f"Failed to get Blender version: {str(e)}")
            return "4.5"

    def _to_instruction_array (self ,instruction_text :str )->List [str ]:
        """Convert instruction text to array"""
        if instruction_text and instruction_text .strip ():
            return [instruction_text .strip ()]
        return []

    def _get_addon_info (self )->Dict [str ,Any ]:
        """Get addon information from bl_info"""
        try :
            addon_module =(
            self ._find_addon_module_by_package ()or 
            self ._find_addon_module_by_name ()or 
            self ._find_addon_module_by_pattern ()
            )

            if addon_module and hasattr (addon_module ,'bl_info'):
                return self ._extract_addon_info_from_module (addon_module )

            logger .warning ("Could not find bl_info, using fallback addon information")
            return self .FALLBACK_ADDON_INFO 

        except Exception as e :
            logger .error (f"Failed to extract addon info: {str(e)}")
            return self .FALLBACK_ADDON_INFO 

    def _find_addon_module_by_package (self )->Optional [Any ]:
        """Find addon module by package name"""
        current_package =__name__ .split ('.')[0 ]
        addon_module =sys .modules .get (current_package )

        if addon_module and hasattr (addon_module ,'bl_info'):
            logger .debug (f"Found addon module via package name: {current_package}")
            return addon_module 
        return None 

    def _find_addon_module_by_name (self )->Optional [Any ]:
        """Find addon module by name"""
        for module_name ,module in sys .modules .items ():
            if (hasattr (module ,'bl_info')and 
            isinstance (module .bl_info ,dict )and 
            module .bl_info .get ('name')=='Vibe4D'):
                logger .debug (f"Found addon module via name search: {module_name}")
                return module 
        return None 

    def _find_addon_module_by_pattern (self )->Optional [Any ]:
        """Find addon module by pattern"""
        for module_name ,module in sys .modules .items ():
            if ('vibe4d'in module_name .lower ()and 
            hasattr (module ,'bl_info')and 
            isinstance (module .bl_info ,dict )):
                logger .debug (f"Found addon module via name pattern: {module_name}")
                return module 
        return None 

    def _extract_addon_info_from_module (self ,addon_module :Any )->Dict [str ,Any ]:
        """Extract addon info from module"""
        bl_info =addon_module .bl_info 
        version_tuple =bl_info .get ('version',(0 ,0 ,0 ))
        version_str ='.'.join (map (str ,version_tuple ))

        return {
        "name":bl_info .get ('name','Unknown Addon'),
        "version":version_str ,
        "author":bl_info .get ('author','Unknown'),
        "description":bl_info .get ('description',''),
        "category":bl_info .get ('category','Unknown')
        }



    def _handle_error (self ,error_msg :str ,callbacks :Optional [Dict [str ,Callable ]]):
        """Handle connection error"""
        if self ._response_handler .response :
            self ._response_handler .response .error =error_msg 

        if callbacks and 'on_error'in callbacks :
            callbacks ['on_error'](error_msg )

    def _handle_close (self ,code :int ,msg :str ,callbacks :Optional [Dict [str ,Callable ]]):
        """Handle connection close"""
        self ._response_handler .handle_close (code ,msg )



chat_client =ChatClient ()

