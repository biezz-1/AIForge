"""
Response handler for WebSocket events and tool execution
"""

import json 
import time 
from typing import Dict ,Any ,Callable ,Optional 

from ..utils .logger import logger 
from .streaming_response import StreamingResponse 


class ResponseHandler :
    """Handles WebSocket events and coordinates tool execution"""

    def __init__ (self ):
        self .response :Optional [StreamingResponse ]=None 
        self ._callbacks :Dict [str ,Callable ]={}
        self ._last_content_length =0 


        self ._event_handlers ={
        'status':self ._handle_status ,
        'output_chunk':self ._handle_output_chunk ,
        'tool_call_request':self ._handle_tool_call_request ,
        'tool_started':self ._handle_tool_started ,
        'tool_completed':self ._handle_tool_completed ,
        'web_search_started':self ._handle_web_search_started ,
        'web_search_completed':self ._handle_web_search_completed ,
        'response_in_progress':self ._handle_response_in_progress ,
        'content_part_added':self ._handle_content_part_added ,
        'output_text_done':self ._handle_output_text_done ,
        'content_part_done':self ._handle_content_part_done ,
        'output_item_done':self ._handle_output_item_done ,
        'result':self ._handle_result ,
        'request_id':self ._handle_request_id ,
        'error':self ._handle_error ,
        'viewport_request':self ._handle_viewport_request 
        }

    def start_new_response (self ,callbacks :Dict [str ,Callable ]):
        """Initialize new response state and callbacks"""
        self .response =StreamingResponse ()
        self ._callbacks =callbacks 
        self ._last_content_length =0 

    def handle_message (self ,message :str ,send_callback :Callable [[Dict [str ,Any ]],None ]):
        """Parse and dispatch WebSocket message"""
        try :
            data =json .loads (message )
            event =data .get ("event","")
            event_data =data .get ("data",{})

            logger .debug (f"Received event: {event}")


            handler =self ._event_handlers .get (event )
            if handler :
                handler (event_data ,send_callback )
            else :
                logger .warning (f"Unknown event type: {event}")


            self ._trigger_event_callback (event ,event_data )

        except json .JSONDecodeError as e :
            logger .error (f"Failed to parse WebSocket message: {str(e)}")
        except Exception as e :
            logger .error (f"Error handling WebSocket message: {str(e)}")

    def handle_close (self ,close_status_code :int ,close_msg :str ):
        """Handle connection close"""
        if not self .response :
            return 

        expected_close =(
        self .response .is_complete or 
        self .response .error is not None or 
        self .response .success 
        )


        if not self .response .is_complete and self .response .success and not self .response .error :
            self .response .is_complete =True 
            self ._call ('on_complete',self .response )
            return 

        if expected_close and not self .response .is_complete :
            if self .response .output_content or self .response .status_messages :
                self .response .is_complete =True 
                self ._call ('on_complete',self .response )
                return 

        if not expected_close :
            if not self .response .error :
                if not (self .response .output_content or self .response .status_messages ):
                    error_msg ="Connection lost unexpectedly"
                    self .response .error =error_msg 
                    self ._call ('on_error',error_msg )
                else :
                    self .response .is_complete =True 
                    self ._call ('on_complete',self .response )



    def _handle_status (self ,data :Dict [str ,Any ],send_callback ):
        """Handle status event"""
        message =data .get ("message","")
        progress =data .get ("progress",0 )
        stage =data .get ("stage","")

        self .response .status_messages .append (message )
        self .response .progress =progress 
        self .response .stage =stage 

    def _handle_output_chunk (self ,data :Dict [str ,Any ],send_callback ):
        """Handle output chunk event"""
        content =data .get ("content","")
        self .response .output_content +=content 

    def _handle_tool_call_request (self ,data :Dict [str ,Any ],send_callback ):
        """Handle tool call request"""
        try :
            call_id =data .get ("call_id","")
            tool_name =data .get ("name","")
            arguments_json =data .get ("arguments","{}")

            if not arguments_json or arguments_json .strip ()=="":
                arguments_json ="{}"

            try :
                arguments =json .loads (arguments_json )
            except json .JSONDecodeError as json_err :
                logger .error (f"Failed to parse tool arguments JSON: {json_err}")
                raise ValueError (f"Invalid JSON in tool arguments: {json_err}")from json_err 


            self .response .current_tool_call ={
            "name":tool_name ,
            "call_id":call_id ,
            "arguments":arguments 
            }
            self .response .current_tool_call_id =call_id 
            self .response .current_tool_name =tool_name 
            self .response .current_tool_status ="requested"
            self .response .current_tool_arguments =arguments_json 


            try :
                from ..ui .manager import ui_manager 

                tool_call_data ={
                'call_id':call_id ,
                'tool_name':tool_name ,
                'arguments':arguments_json 
                }
                ui_manager .handle_external_tool_call (tool_call_data )

                if self .response .output_content or self .response .message_id :
                    ui_manager ._track_assistant_message (
                    self .response .message_id or f"msg_{int(time.time() * 1000)}",
                    self .response .output_content or ""
                    )
            except Exception as e :
                logger .warning (f"Failed to use centralized tool call tracking: {str(e)}")


            self ._schedule_tool_execution (call_id ,tool_name ,arguments ,send_callback )

        except Exception as e :
            logger .error (f"Error handling tool call request: {str(e)}")
            call_id =data .get ("call_id","")
            if call_id :
                self ._send_tool_response (call_id ,{
                "status":"error",
                "result":f"Tool call processing failed: {str(e)}"
                },send_callback )

    def _schedule_tool_execution (
    self ,
    call_id :str ,
    tool_name :str ,
    arguments :Dict [str ,Any ],
    send_callback :Callable [[Dict [str ,Any ]],None ]
    ):
        """Schedule tool execution on Blender main thread"""
        def execute_on_main_thread ():
            from ..tools .manager import tools_manager 

            try :
                result_data =tools_manager .handle_tool_call (tool_name ,arguments )
                status =result_data .get ("status","error")

                if status =="error":
                    logger .debug (f"Tool {tool_name} failed")
                else :
                    logger .debug (f"Tool {tool_name} succeeded, status: {status}")

                backend_result =result_data 


                if status =="success":
                    tool_result =result_data .get ("result","")
                    ui_status_message =self ._generate_ui_status_message (
                    tool_name ,tool_result ,backend_result 
                    )
                else :
                    error_message =result_data .get ("result","Tool execution failed")
                    ui_status_message =error_message 

            except Exception as e :
                logger .error (f"Error executing tool '{tool_name}' on main thread: {str(e)}")
                backend_result ={
                "status":"error",
                "result":f"Tool call execution failed: {str(e)}"
                }
                ui_status_message =f"Tool call execution failed: {str(e)}"


            try :
                from ..ui .manager import ui_manager 

                image_data =backend_result .get ("_image_data")

                tool_response_data ={
                'call_id':call_id ,
                'content':json .dumps (backend_result ),
                'success':backend_result .get ("status")=="success",
                'ui_message':ui_status_message ,
                'original_result':backend_result ,
                'image_data':image_data 
                }
                ui_manager .handle_external_tool_response (tool_response_data )

                logger .debug (f"Used centralized tracking for tool response: {call_id}")
            except Exception as e :
                logger .warning (f"Failed to use centralized tool response tracking: {str(e)}")


            if "_image_data"in backend_result :
                del backend_result ["_image_data"]


            logger .info (f"Sending tool call response to server: call_id='{call_id}'")
            self ._send_tool_response (call_id ,backend_result ,send_callback )

            return None 


        import bpy 
        bpy .app .timers .register (execute_on_main_thread ,first_interval =0.0 )

    def _generate_ui_status_message (
    self ,
    tool_name :str ,
    tool_result :Any ,
    backend_result :Dict [str ,Any ]
    )->str :
        """Generate user-friendly status message for tool execution"""
        if tool_name =="execute_code":
            return tool_result .strip ()if tool_result .strip ()else "Code executed successfully"

        elif tool_name in ["screenshot_viewport","render","screenshot","screenshot_camera_view","screenshot_object"]:
            image_data_key ="data_uri"if "data_uri"in (
            tool_result if isinstance (tool_result ,dict )else {})else "image_data"

            if isinstance (tool_result ,dict )and image_data_key in tool_result :
                image_width =tool_result .get ("width",0 )
                image_height =tool_result .get ("height",0 )

                image_message_text ="[Render captured]"if tool_name =="render"else "[Viewport captured]"
                backend_result ["_image_data"]={
                "data_uri":tool_result [image_data_key ],
                "message_text":image_message_text 
                }

                return f"Captured {image_width}x{image_height} image successfully"
            else :
                backend_result ["status"]="error"
                return "Image capture failed"

        elif tool_name =="query_scene":
            if isinstance (tool_result ,dict )and "count"in tool_result :
                count =tool_result .get ("count",0 )
                return f"Found {count} results"
            else :
                return "Query executed successfully"

        else :
            return "Tool executed successfully"

    def _send_tool_response (
    self ,
    call_id :str ,
    result :Dict [str ,Any ],
    send_callback :Callable [[Dict [str ,Any ]],None ]
    ):
        try :
            if not isinstance (result ,dict ):
                result ={"result":str (result )}

            status =result .get ("status","success")
            result_content =result .get ("result","")

            response_data ={
            "call_id":call_id ,
            "output":json .dumps ({"result":result_content }),
            "status":status 
            }

            send_success =send_callback (response_data )

            if send_success :
                logger .debug (f"Sent tool call response: call_id={call_id}, status={status}")
                if status =="success":
                    self .response .success =True 
            else :
                logger .warning (f"Tool response queued for retry: call_id={call_id}")

        except Exception as e :
            logger .error (f"Failed to send tool call response: {str(e)}")

    def _handle_tool_started (self ,data :Dict [str ,Any ],send_callback ):
        """Handle tool started event"""
        try :
            tool_name =data .get ("tool_name","")
            call_id =data .get ("call_id","")
            timestamp =data .get ("timestamp",0 )

            logger .info (f"Tool started: {tool_name} (call_id: {call_id})")

            self .response .tool_events .append ({
            "type":"tool_started",
            "tool_name":tool_name ,
            "call_id":call_id ,
            "timestamp":timestamp 
            })

            self .response .current_tool_name =tool_name 
            self .response .current_tool_status ="started"
            self .response .current_tool_call_id =call_id 
            self .response .current_tool_arguments =data .get ("arguments","{}")

        except Exception as e :
            logger .error (f"Error handling tool started event: {str(e)}")

    def _handle_tool_completed (self ,data :Dict [str ,Any ],send_callback ):
        """Handle tool completed event"""
        try :
            tool_name =data .get ("tool_name","")
            call_id =data .get ("call_id","")
            success =data .get ("success",False )
            timestamp =data .get ("timestamp",0 )
            result =data .get ("result")

            logger .info (f"Tool completed: {tool_name} (call_id: {call_id}, success: {success})")

            self .response .tool_events .append ({
            "type":"tool_completed",
            "tool_name":tool_name ,
            "call_id":call_id ,
            "success":success ,
            "timestamp":timestamp 
            })

            self .response .current_tool_name =tool_name 
            self .response .current_tool_status ="completed"
            self .response .current_tool_success =success 
            self .response .current_tool_call_id =call_id 

            if result :
                try :
                    from ..ui .manager import ui_manager 
                    ui_message =self ._format_contextual_tool_result (tool_name ,result )
                    tool_response_data ={
                    'call_id':call_id ,
                    'content':json .dumps (result ),
                    'success':success ,
                    'ui_message':ui_message 
                    }
                    ui_manager .handle_external_tool_response (tool_response_data )
                except Exception as e :
                    logger .warning (f"Failed to track contextual tool result: {str(e)}")

        except Exception as e :
            logger .error (f"Error handling tool completed event: {str(e)}")

    def _format_contextual_tool_result (self ,tool_name :str ,result :Dict [str ,Any ])->str :
        if tool_name =="generate_image":
            image_ids =result .get ("image_ids",[])
            if image_ids :
                return f"Image generated (ID: {image_ids[0]})"
        return "Tool completed"

    def _handle_web_search_started (self ,data :Dict [str ,Any ],send_callback ):
        """Handle web search started event"""
        try :
            query =data .get ("query","")
            timestamp =data .get ("timestamp",0 )

            logger .info (f"Web search started: {query}")

            self .response .web_search_events .append ({
            "type":"web_search_started",
            "query":query ,
            "timestamp":timestamp 
            })

            self .response .current_search_query =query 
            self .response .current_search_status ="started"

        except Exception as e :
            logger .error (f"Error handling web search started event: {str(e)}")

    def _handle_web_search_completed (self ,data :Dict [str ,Any ],send_callback ):
        """Handle web search completed event"""
        try :
            query =data .get ("query","")
            result_count =data .get ("result_count",0 )
            success =data .get ("success",False )
            timestamp =data .get ("timestamp",0 )

            logger .info (f"Web search completed: {query} (results: {result_count}, success: {success})")

            self .response .web_search_events .append ({
            "type":"web_search_completed",
            "query":query ,
            "result_count":result_count ,
            "success":success ,
            "timestamp":timestamp 
            })

            self .response .current_search_query =query 
            self .response .current_search_status ="completed"
            self .response .current_search_success =success 
            self .response .current_search_result_count =result_count 

        except Exception as e :
            logger .error (f"Error handling web search completed event: {str(e)}")

    def _handle_response_in_progress (self ,data :Dict [str ,Any ],send_callback ):
        """Handle response in progress event"""
        try :
            timestamp =data .get ("timestamp",0 )
            logger .debug (f"Response in progress (timestamp: {timestamp})")

            self .response .response_events .append ({
            "type":"response_in_progress",
            "timestamp":timestamp 
            })
        except Exception as e :
            logger .error (f"Error handling response in progress event: {str(e)}")

    def _handle_content_part_added (self ,data :Dict [str ,Any ],send_callback ):
        """Handle content part added event"""
        try :
            content_index =data .get ("content_index",0 )
            timestamp =data .get ("timestamp",0 )

            logger .debug (f"Content part added at index {content_index}")

            self .response .content_events .append ({
            "type":"content_part_added",
            "content_index":content_index ,
            "timestamp":timestamp 
            })
        except Exception as e :
            logger .error (f"Error handling content part added event: {str(e)}")

    def _handle_output_text_done (self ,data :Dict [str ,Any ],send_callback ):
        """Handle output text done event"""
        try :
            item_id =data .get ("item_id","")
            timestamp =data .get ("timestamp",0 )

            logger .debug (f"Output text done for item: {item_id}")

            self .response .output_events .append ({
            "type":"output_text_done",
            "item_id":item_id ,
            "timestamp":timestamp 
            })
        except Exception as e :
            logger .error (f"Error handling output text done event: {str(e)}")

    def _handle_content_part_done (self ,data :Dict [str ,Any ],send_callback ):
        """Handle content part done event"""
        try :
            content_index =data .get ("content_index",0 )
            timestamp =data .get ("timestamp",0 )

            logger .debug (f"Content part done at index {content_index}")

            self .response .content_events .append ({
            "type":"content_part_done",
            "content_index":content_index ,
            "timestamp":timestamp 
            })
        except Exception as e :
            logger .error (f"Error handling content part done event: {str(e)}")

    def _handle_output_item_done (self ,data :Dict [str ,Any ],send_callback ):
        """Handle output item done event"""
        try :
            item_type =data .get ("item_type","")
            timestamp =data .get ("timestamp",0 )

            logger .debug (f"Output item done: {item_type}")

            self .response .output_events .append ({
            "type":"output_item_done",
            "item_type":item_type ,
            "timestamp":timestamp 
            })
        except Exception as e :
            logger .error (f"Error handling output item done event: {str(e)}")

    def _handle_result (self ,data :Dict [str ,Any ],send_callback ):
        """Handle result event"""
        self .response .message_id =data .get ("message_id","")
        self .response .success =data .get ("success",self .response .success )
        self .response .usage_info =data .get ("usage_info",{})
        self .response .is_complete =True 

    def _handle_request_id (self ,data :Dict [str ,Any ],send_callback ):
        """Handle request ID event"""
        request_id =data .get ("request_id","")
        self .response .request_id =request_id 
        logger .debug (f"Request ID: {request_id}")

    def _handle_error (self ,data :Dict [str ,Any ],send_callback ):
        """Handle error event"""
        try :
            error_info =data .get ("error",{})

            if isinstance (error_info ,dict ):
                error_code =error_info .get ("code","UNKNOWN")
                user_message =error_info .get ("user_message","An error occurred")
                technical_message =error_info .get ("message","Unknown error")

                display_message =user_message 
                logger .error (f"Server error ({error_code}): {technical_message}")

                self .response .error =display_message 
                self .response .error_code =error_code 
            else :
                error_message ="An unexpected error occurred"
                logger .error (f"Unexpected error format: {error_info}")

                self .response .error =error_message 
                self .response .error_code ="UNKNOWN"

            self .response .success =False 

        except Exception as e :
            logger .error (f"Error handling server error event: {str(e)}")

    def _handle_viewport_request (self ,data :Dict [str ,Any ],send_callback ):
        """Handle viewport context request from server"""
        def capture_viewport_on_main_thread ():
            try :
                import bpy 
                from ..tools .screenshots .viewport import viewport_tool 
                from ..tools .context .scene_context import scene_context_tool 

                viewport_result =viewport_tool ({},bpy .context )

                image_data =""
                if viewport_result .get ("status")=="success":
                    result =viewport_result .get ("result",{})
                    if isinstance (result ,dict ):
                        image_data =result .get ("image_data","")

                scene_context =""
                try :
                    ctx_result =scene_context_tool ({},bpy .context )
                    if ctx_result .get ("status")=="success":
                        scene_context =self ._format_scene_context (ctx_result .get ("result",{}))
                except Exception as e :
                    logger .warning (f"Failed to get scene context: {e}")

                response_data ={
                "image_data":image_data ,
                "scene_context":scene_context 
                }

                send_callback (response_data )
                logger .debug ("Sent viewport context response")

            except Exception as e :
                logger .error (f"Failed to capture viewport context: {e}")
                send_callback ({
                "image_data":"",
                "scene_context":""
                })

            return None 

        import bpy 
        bpy .app .timers .register (capture_viewport_on_main_thread ,first_interval =0.0 )

    def _format_scene_context (self ,ctx :Dict [str ,Any ])->str :
        """Format scene context as LLM-readable text."""
        lines =[]
        if ctx .get ("scene_name"):
            lines .append (f"Scene: {ctx['scene_name']}")
        if ctx .get ("current_frame")is not None :
            lines .append (f"Frame: {ctx['current_frame']}")
        if ctx .get ("active_object"):
            lines .append (f"Active object: {ctx['active_object']}")
        if ctx .get ("selected_objects"):
            lines .append (f"Selected: {', '.join(ctx['selected_objects'])}")
        if ctx .get ("current_file_path"):
            lines .append (f"File: {ctx['current_file_path']}")
        if ctx .get ("os"):
            lines .append (f"OS: {ctx['os']}")
        return "\n".join (lines )



    def _trigger_event_callback (self ,event :str ,data :Dict [str ,Any ]):
        """Trigger event-specific callback if registered"""
        callback_name =f"on_{event}"


        if callback_name in self ._callbacks :
            try :
                self ._callbacks [callback_name ](data ,self .response )
            except Exception as e :
                logger .error (f"Error in {callback_name} callback: {str(e)}")


        if event =="result":
            self ._call ('on_complete',self .response )
        elif event =="error":
            self ._call ('on_error',self .response .error )

    def _call (self ,callback_name :str ,*args ):
        """Call a callback if registered"""
        if callback_name in self ._callbacks :
            try :
                self ._callbacks [callback_name ](*args )
            except Exception as e :
                logger .error (f"Error in {callback_name} callback: {str(e)}")

