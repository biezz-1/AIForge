import hashlib 
import logging 
import time 
import base64
import os 
from typing import Optional ,Tuple ,Dict ,Any 

import bpy 
from bpy .types import SpaceView3D 

from .components import TextInput 
from .coordinates import CoordinateSystem 
from .layout_manager import layout_manager 
from .renderer import UIRenderer 
from .state import UIState 
from .types import Bounds ,CursorType 
from .ui_factory import ImprovedUIFactory ,ViewState 
from .ui_state_manager import ui_state_manager 
from .unified_styles import UnifiedStyles 
from ..llm .chat_client import chat_client 
from ..utils .error_utils import create_error_context 
from ..utils .history_manager import history_manager 

logger =logging .getLogger (__name__ )


from ..tools .display import get_tool_display_message ,is_completed_tool_text 


class PerformanceConfig :
    CONSERVATIVE ="conservative"
    BALANCED ="balanced"
    AGGRESSIVE ="aggressive"

    def __init__ (self ,level :str =CONSERVATIVE ):
        self .level =level 
        self ._configure_for_level ()

    def _configure_for_level (self ):
        if self .level ==self .CONSERVATIVE :
            self .timer_interval =0.1 
            self .ui_scale_check_interval =1 
            self .theme_check_interval =3 
            self .viewport_enforce_interval =0.5 
            self .animation_fps =30 
            self .cursor_blink_cycle =1.2 
            self .enable_selective_redraw =True 

        elif self .level ==self .BALANCED :
            self .timer_interval =1.0 
            self .ui_scale_check_interval =5 
            self .theme_check_interval =10 
            self .viewport_enforce_interval =3 
            self .animation_fps =15 
            self .cursor_blink_cycle =1.5 
            self .enable_selective_redraw =True 

        elif self .level ==self .AGGRESSIVE :
            self .timer_interval =2.0 
            self .ui_scale_check_interval =10 
            self .theme_check_interval =20 
            self .viewport_enforce_interval =5 
            self .animation_fps =10 
            self .cursor_blink_cycle =2.0 
            self .enable_selective_redraw =True 

    def get_animation_interval (self )->float :
        return 1.0 /self .animation_fps 

    def should_check_ui_scale (self ,counter :int )->bool :
        return counter >=self .ui_scale_check_interval 

    def should_check_theme (self ,counter :int )->bool :
        return counter >=self .theme_check_interval 

    def should_enforce_viewport (self ,counter :int )->bool :
        return counter >=self .viewport_enforce_interval 


class UIManager :
    def __init__ (self ):
        self .performance_config =PerformanceConfig (PerformanceConfig .CONSERVATIVE )


        self .state =UIState ()
        self .layout_manager =layout_manager 
        self .factory =ImprovedUIFactory ()


        self .renderer =UIRenderer ()
        self .draw_handler =None 
        self .cursor_redraw_handler =None 


        self .components =[]
        self .ui_layout =None 
        self ._resize_timer =None 


        self ._cursor_requests =[]


        self ._mouse_pressed =False 
        self ._mouse_pressed_component =None 


        self ._last_hovered_component =None 


        self ._theme_check_counter =0 


        self ._viewport_enforce_counter =0 


        self ._viewport_resize_debounce_delay =0.1 
        self ._pending_viewport_size =None 


        self ._is_generating =False 
        self ._current_ai_component =None 
        self ._last_content_length =0 
        self ._last_tool_call_state =None 
        self ._content_after_tool_call =False 
        self ._last_sent_prompt =None 

        self ._tool_completion_blocks_created =set ()

        self ._tool_start_blocks_created =set ()

        self ._active_tool_components ={}

        self ._conversation_tracking ={
        'user_message':None ,
        'assistant_message_id':None ,
        'tool_calls':[],
        'tool_responses':[],
        'final_content':None ,
        'conversation_saved':False 
        }

        self .factory .set_view_change_callback (self ._recreate_ui_for_view_change )

        self ._current_ui_scale =None 
        self ._ui_scale_check_counter =0 

        self ._ui_recreation_in_progress =False 
        self ._ui_recreation_lock_start_time =None 

    def set_performance_level (self ,level :str ):
        try :
            old_level =self .performance_config .level 
            self .performance_config =PerformanceConfig (level )

            if self .cursor_redraw_handler :
                bpy .app .timers .unregister (self .cursor_redraw_handler )
                self .cursor_redraw_handler =bpy .app .timers .register (
                self ._enforce_ui_settings ,
                first_interval =self .performance_config .timer_interval 
                )

        except Exception as e :
            logger .error (f"Error setting performance level: {e}")

    def get_performance_level (self )->str :
        return self .performance_config .level 

    def get_performance_info (self )->Dict [str ,Any ]:
        config =self .performance_config 
        return {
        'level':config .level ,
        'timer_interval':config .timer_interval ,
        'ui_scale_check_interval':config .ui_scale_check_interval ,
        'theme_check_interval':config .theme_check_interval ,
        'viewport_enforce_interval':config .viewport_enforce_interval ,
        'animation_fps':config .animation_fps ,
        'cursor_blink_cycle':config .cursor_blink_cycle ,
        'enable_selective_redraw':config .enable_selective_redraw 
        }

    def apply_aggressive_optimizations (self ):
        self .set_performance_level (PerformanceConfig .AGGRESSIVE )

    def apply_conservative_optimizations (self ):
        self .set_performance_level (PerformanceConfig .CONSERVATIVE )

    def apply_balanced_optimizations (self ):
        self .set_performance_level (PerformanceConfig .BALANCED )

    def _initialize_ui_layout (self ):
        if self .state .viewport_width ==0 or self .state .viewport_height ==0 :
            logger .warning ("Cannot initialize UI layout: viewport dimensions are zero")
            return 

        try :
            self .ui_layout =self .factory .create_layout (
            self .state .viewport_width ,
            self .state .viewport_height ,
            on_send =self ._handle_send ,
            on_add =self ._handle_add ,
            on_history =self ._handle_history ,
            on_settings =self ._handle_settings ,
            on_model_change =self ._handle_model_change ,
            on_provider_change =self ._handle_provider_change ,
            on_agent_change =self ._handle_agent_change ,
            on_auth_submit =self ._handle_auth_submit ,
            on_get_license =self ._handle_get_license ,
            on_stop_generation =self .factory ._handle_stop_generation 
            )

            if not self .ui_layout :
                logger .error ("Factory failed to create UI layout")
                return 


            self .components =self .ui_layout .get ('components',{})


            self .state .components .clear ()
            all_components =self .ui_layout .get ('all_components',[])

            for component in all_components :
                self .state .add_component (component )

            for component in self .state .components :
                if hasattr (component ,'update_layout'):
                    component .update_layout ()

            for component in self .state .components :
                if hasattr (component ,'_dimension_cache')and hasattr (component ,'invalidate'):
                    component ._dimension_cache .clear ()
                    component .invalidate ()
                    logger .debug (f"Cleared dimension cache for {type(component).__name__}")


            focused_component =self .factory .get_focused_component ()
            if focused_component :
                self .state .set_focus (focused_component )

        except Exception as e :
            logger .error (f"Error initializing UI layout: {e}")
            self .ui_layout =None 
            self .components ={}

    def _update_layout (self ):
        """Update component positions when viewport changes."""
        if not self .ui_layout or self .state .viewport_width ==0 or self .state .viewport_height ==0 :
            return 


        self .factory ._handle_viewport_change (self .state .viewport_width ,self .state .viewport_height )

        logger .debug (f"Updated layout for viewport size: {self.state.viewport_width}x{self.state.viewport_height}")

    def _on_viewport_resize_finished (self ):
        """Called when viewport resize is finished after debounce delay."""
        try :
            if self ._pending_viewport_size is None :
                return 

            if self ._is_ui_recreation_locked ():
                self ._resize_timer =bpy .app .timers .register (
                self ._on_viewport_resize_finished ,
                first_interval =0.2 
                )
                return 

            width ,height =self ._pending_viewport_size 


            self .state .update_viewport_size (width ,height )


            if self .ui_layout is None :
                self ._initialize_ui_layout ()
            else :
                self ._update_layout ()


            for component in self .state .components :
                if hasattr (component ,'_render_dirty'):
                    component ._render_dirty =True 


            if self .state .target_area :
                self .state .target_area .tag_redraw ()


            self ._pending_viewport_size =None 

        except Exception as e :
            logger .error (f"Error in viewport resize finished callback: {e}")
        finally :

            self ._resize_timer =None 

    def _handle_send (self ):
        if not self .components :
            return 

        if self ._is_generating :
            logger .warning ("Generation already in progress")
            return 

        text =self .factory .get_send_text ()
        # Log image path at send time
        image_path_at_send = getattr(bpy.context.scene, 'vibe4d_chat_image_path', '')
        logger.info(f"[IMAGE DEBUG] At _handle_send: image_path = '{image_path_at_send}'")
        if not text .strip ():
            logger .info ("No text to send")
            return 

        try :
            try :
                context =bpy .context 
                current_chat_id =getattr (context .scene ,'vibe4d_current_chat_id','')
                if current_chat_id :
                    history_manager .clear_unsent_text (context ,current_chat_id )
            except Exception as e :
                logger .debug (f"Could not clear unsent text: {e}")

            # Check if there's an attached image and display it in chat
            if image_path_at_send:
                # Show image with text as caption in user message
                self.factory.add_image_message_to_scrollview(
                    image_path=image_path_at_send,
                    caption=text.strip(),
                    is_ai_response=False
                )
            else:
                # Regular text message
                self.factory.add_message_to_scrollview(text.strip(), is_ai_response=False)
            
            self .factory .clear_send_text ()


            self ._is_generating =True 
            self ._last_content_length =0 
            self ._last_tool_call_state =None 
            self ._content_after_tool_call =False 
            self .factory ._set_send_button_mode (False )


            self ._show_activity_indicator ("Thinking...")


            self ._current_ai_component =self .factory .add_markdown_message_to_scrollview ("",is_ai_response =True )


            self ._start_real_api_generation (text .strip ())

            if self .state .target_area :
                self .state .target_area .tag_redraw ()

        except Exception as e :
            logger .error (f"Error in _handle_send: {e}")
            self ._reset_generation_state ()

    def _start_real_api_generation (self ,prompt :str ):
        try :
            # Detect and read image data
            import os ,base64 
            image_data =None 
            image_path =getattr (bpy .context .scene ,'vibe4d_chat_image_path','')
            logger.info(f"[IMAGE DEBUG] vibe4d_chat_image_path = '{image_path}'")
            if image_path:
                abs_path_check = bpy.path.abspath(image_path)
                logger.info(f"[IMAGE DEBUG] Absolute path = '{abs_path_check}', exists = {os.path.exists(abs_path_check)}")
            if image_path and os .path .exists (bpy .path .abspath (image_path )):
                try :
                    abs_path =bpy .path .abspath (image_path )
                    with open (abs_path ,"rb")as image_file :
                        encoded_string =base64 .b64encode (image_file .read ()).decode ('utf-8')
                        ext =os .path .splitext (abs_path )[1 ].lower ()
                        mime ="image/png"if ext ==".png"else "image/jpeg"
                        image_data =f"data:{mime};base64,{encoded_string}"
                    logger.info(f"[IMAGE DEBUG] Successfully read image. Size: {len(image_data)} chars")
                    bpy .context .scene .vibe4d_chat_image_path =""
                except Exception as e :
                    logger .error (f"Failed to read image: {e}")
            
            self ._start_conversation_tracking (prompt, image_data=image_data )

            self ._last_sent_prompt =prompt 

            if not chat_client .is_ready ():
                logger .info ("WebSocket client is busy or has active connection, waiting...")

            context =bpy .context 


            if not getattr (context .window_manager ,'vibe4d_authenticated',False ):
                logger .error ("Not authenticated")
                self ._handle_api_error ("Please authenticate first")
                return 


            user_id =getattr (context .window_manager ,'vibe4d_user_id','')
            token =getattr (context .window_manager ,'vibe4d_user_token','')

            if not user_id or not token :
                logger .error ("Authentication credentials missing")
                self ._handle_api_error ("Authentication credentials missing")
                return 

            from .models import DEFAULT_MODEL_INTERNAL 
            selected_model =getattr (context .scene ,'vibe4d_model',DEFAULT_MODEL_INTERNAL )


            callbacks ={
            'on_output_chunk':self ._handle_output_chunk ,
            'on_status':self ._handle_status ,
            'on_tool_call_request':self ._handle_tool_call_request ,
            'on_tool_started':self ._handle_tool_started ,
            'on_tool_completed':self ._handle_tool_completed ,
            'on_web_search_started':self ._handle_web_search_started ,
            'on_web_search_completed':self ._handle_web_search_completed ,
            'on_complete':self ._handle_api_complete ,
            'on_error':self ._handle_api_error 
            }

            success =chat_client .send_chat (
            context =context ,
            prompt =prompt ,
            user_id =user_id ,
            token =token ,
            model =selected_model ,
            image_data =image_data ,
            callbacks =callbacks 
            )

            if not success :
                logger .error ("Failed to start API generation")
                self ._handle_api_error ("Failed to start generation")
                return 

            logger .info (f"Chat request. Prompt: '{prompt[:200]}' using model: {selected_model}")
            if image_data:
                logger.info(f"[IMAGE DEBUG] Image data passed to send_chat. Size: {len(image_data)} chars. Starts with: {image_data[:50]}...")

        except Exception as e :
            logger .error (f"Error starting real API generation: {e}")
            self ._handle_api_error (f"Failed to start generation: {str(e)}")

    def _schedule_ui_update(self, response):
        if not bpy.app.timers.is_registered(self._update_ui_timer_wrapper):
            # Store response for the wrapper to access
            self._current_response_for_timer = response
            bpy.app.timers.register(self._update_ui_timer_wrapper, first_interval=0.0)

    def _update_ui_timer_wrapper(self):
        """Wrapper to handle timer arguments correctly"""
        if hasattr(self, '_current_response_for_timer'):
            return self._update_ui_from_progress(self._current_response_for_timer)
        return None

    def _handle_output_chunk (self ,data :Dict [str ,Any ],response ):
        self ._schedule_ui_update (response )

    def _handle_status (self ,data :Dict [str ,Any ],response ):
        self ._schedule_ui_update (response )

    def _handle_tool_call_request (self ,data :Dict [str ,Any ],response ):
        self ._schedule_ui_update (response )

    def _handle_tool_started (self ,data :Dict [str ,Any ],response ):
        self ._schedule_ui_update (response )

    def _handle_tool_completed(self, data: Dict[str, Any], response):
        self._schedule_ui_update(response)
        
        # Check if this tool returned image data (e.g., screenshot, render)
        image_data = data.get("image_data")
        if image_data:
            tool_name = data.get("tool_name", "screenshot")
            file_path = image_data.get("file_path")
            message_text = image_data.get("message_text", "[Image captured]")
            
            if file_path:
                # Display the captured image in chat
                try:
                    self.factory.add_image_message_to_scrollview(
                        image_path=file_path,
                        caption=message_text,
                        is_ai_response=True
                    )
                    logger.info(f"Displayed AI screenshot in chat: {file_path}")
                except Exception as e:
                    logger.error(f"Failed to display screenshot in chat: {e}")

    def _handle_web_search_started (self ,data :Dict [str ,Any ],response ):
        self ._schedule_ui_update (response )

    def _handle_web_search_completed (self ,data :Dict [str ,Any ],response ):
        self ._schedule_ui_update (response )

    def _update_ui_from_progress (self ,response ):
        try :
            if not self ._is_generating :
                # print("[AIForge] UI Timer stopping: Generation finished.")
                return None 

            # print(f"[AIForge] UI Timer tick. Complete: {response.is_complete}")

            current_tool_call_state =self ._get_tool_call_state (response )
            self ._process_tool_events (response )
            self ._process_search_events (response )
            self ._process_content_updates (response )

            if self .state .target_area :
                self .state .target_area .tag_redraw ()

            self ._last_tool_call_state =current_tool_call_state 
            
            if response .is_complete :
                print("[AIForge] UI Timer: Generation complete detected.")
                self ._complete_generation (response )
                return None
                
            return 0.1  # Keep timer running every 100ms
        except Exception as e :
            print(f"[AIForge] UI Timer Error: {e}")
            import traceback
            traceback.print_exc()
            logger .error (f"Error in API progress update: {e}")
            return None 

    def _get_tool_call_state (self ,response )->Optional [str ]:
        if not (hasattr (response ,'tool_call_started')and hasattr (response ,'tool_call_completed')):
            return None 
        if response .tool_call_started and not response .tool_call_completed :
            return "started"
        if response .tool_call_completed :
            return "completed"
        return None 

    def _process_tool_events (self ,response ):
        if not (hasattr (response ,'current_tool_status')and hasattr (response ,'current_tool_name')):
            return 

        tool_status =getattr (response ,'current_tool_status',None )
        tool_name =getattr (response ,'current_tool_name',None )
        if not tool_name :
            return 

        if tool_status =="started":
            self ._handle_tool_start (response ,tool_name )
        elif tool_status =="completed":
            self ._handle_tool_complete (response ,tool_name )

    def _handle_tool_start (self ,response ,tool_name :str ):
        call_id =getattr (response ,'current_tool_call_id',f"call_{len(self._conversation_tracking['tool_calls'])}")

        self ._track_tool_call ({
        'call_id':call_id ,
        'function':{'name':tool_name ,'arguments':getattr (response ,'current_tool_arguments','{}')},
        'status':'started'
        })


        self ._show_activity_indicator (f"Running {tool_name}...")

        if call_id not in self ._tool_start_blocks_created :
            status_component =self .factory .add_tool_block_to_scrollview (tool_name ,"started")
            if status_component :
                self ._current_ai_component =status_component 
                self ._active_tool_components [call_id ]=status_component 
                self ._tool_start_blocks_created .add (call_id )

    def _handle_tool_complete (self ,response ,tool_name :str ):
        success =getattr (response ,'current_tool_success',False )
        call_id =getattr (response ,'current_tool_call_id',f"call_{len(self._conversation_tracking['tool_responses'])}")

        self ._track_tool_response ({
        'call_id':call_id ,
        'content':getattr (response ,'current_tool_result','{}'),
        'success':success 
        })

        if self ._update_tool_component_to_completed (call_id ,tool_name ,success ):
            self ._cleanup_completed_tool_component (call_id )
            self ._tool_completion_blocks_created .add (call_id )
            self ._content_after_tool_call =True 
        elif call_id not in self ._tool_completion_blocks_created :
            self ._current_ai_component =self .factory .add_tool_block_to_scrollview (tool_name ,"completed",success )
            self ._tool_completion_blocks_created .add (call_id )
            self ._content_after_tool_call =True 

    def _process_search_events (self ,response ):
        if not (hasattr (response ,'current_search_status')and hasattr (response ,'current_search_query')):
            return 

        search_status =getattr (response ,'current_search_status',None )
        search_query =getattr (response ,'current_search_query',None )
        if not search_query :
            return 

        search_call_id =f"websearch_{hashlib.md5(search_query.encode()).hexdigest()[:8]}"

        if search_status =="started":
            self ._track_tool_call ({
            'call_id':search_call_id ,
            'function':{'name':'web_search','arguments':f'{{"query": "{search_query}"}}'},
            'status':'started'
            })

            self ._show_activity_indicator ("Searching the web...")
            self ._current_ai_component =self .factory .add_markdown_message_to_scrollview (
            f"[Searching web: {search_query}]",is_ai_response =True 
            )
        elif search_status =="completed":
            success =getattr (response ,'current_search_success',False )
            result_count =getattr (response ,'current_search_result_count',0 )

            if success and result_count >0 :
                status_block ,ui_message =f"[Found {result_count} results for: {search_query}]",f"Found {result_count} results"
            elif success :
                status_block ,ui_message =f"[Web search completed: {search_query}]","Web search completed"
            else :
                status_block ,ui_message =f"[Web search failed: {search_query}]","Web search failed"

            self ._current_ai_component =self .factory .add_markdown_message_to_scrollview (status_block ,is_ai_response =True )
            self ._track_tool_response ({
            'call_id':search_call_id ,
            'content':f'{{"status": "success", "result": "{ui_message}", "query": "{search_query}", "result_count": {result_count}}}',
            'success':success ,
            'ui_message':ui_message ,
            'tool_name':'web_search'
            })

    def _process_content_updates (self ,response ):
        if not (hasattr (response ,'output_content')and response .output_content ):
            return 

        content =response .output_content 
        if hasattr (response ,'message_id'):
            self ._track_assistant_message (response .message_id ,content )


        if self ._is_generating and len (content )>self ._last_content_length :
            self ._show_activity_indicator ("Responding...")

        if self ._content_after_tool_call and len (content )>self ._last_content_length :
            new_content =content [self ._last_content_length :].strip ()
            if new_content :
                self ._current_ai_component =self .factory .add_markdown_message_to_scrollview (new_content ,is_ai_response =True )
                self ._last_content_length =len (content )
            self ._content_after_tool_call =False 
        elif self ._current_ai_component and len (content )>self ._last_content_length :
            self ._update_streaming_content (content )
        elif not self ._current_ai_component and content .strip ():
            self ._current_ai_component =self .factory .add_markdown_message_to_scrollview (content .strip (),is_ai_response =True )
            self ._last_content_length =len (content )

        self ._resize_current_component ()

    def _update_streaming_content (self ,content :str ):
        new_content =content [self ._last_content_length :]
        current_content =""
        if hasattr (self ._current_ai_component ,'get_message'):
            current_content =self ._current_ai_component .get_message ()
        elif hasattr (self ._current_ai_component ,'markdown_text'):
            current_content =self ._current_ai_component .markdown_text 

        if current_content .strip ()and not current_content .startswith ('['):
            updated_content =current_content +new_content 
        elif current_content .startswith ('[')and not current_content .endswith (']'):
            block_start =content .find ('[')
            if block_start !=-1 :
                block_portion =content [block_start :]
                block_end =block_portion .find (']')
                updated_content =block_portion [:block_end +1 ]+block_portion [block_end +1 :]if block_end !=-1 else block_portion 
            else :
                updated_content =current_content +new_content 
        elif current_content .startswith ('['):
            updated_content =current_content +new_content 
        else :
            updated_content =content .strip ()

        if hasattr (self ._current_ai_component ,'set_markdown'):
            self ._current_ai_component .set_markdown (updated_content )
        else :
            self ._current_ai_component .set_message (updated_content )
        self ._last_content_length =len (content )

    def _resize_current_component (self ):
        if not (self ._current_ai_component and hasattr (self ._current_ai_component ,'auto_resize_to_content')):
            return 

        view =self .factory .views .get (self .factory .current_view )
        if not (view and hasattr (view ,'get_message_scrollview')):
            return 

        message_scrollview =view .get_message_scrollview ()
        if not message_scrollview :
            return 

        max_width =message_scrollview .bounds .width -CoordinateSystem .scale_int (40 )
        if message_scrollview .show_scrollbars :
            max_width -=message_scrollview .scrollbar_width 

        self ._current_ai_component .auto_resize_to_content (max_width )

    def _handle_api_complete (self ,response ):
        """Handle API completion."""
        bpy .app .timers .register (lambda :self ._complete_generation (response ),first_interval =0.0 )

    def _complete_generation (self ,response ):
        try :
            if hasattr (response ,'_completion_processed')and response ._completion_processed :
                return None 
            response ._completion_processed =True 

            self ._is_generating =False 
            self .factory ._set_send_button_mode (True )

            self ._finalize_response_content (response )
            self ._update_usage_info (response )

            if not self ._conversation_tracking .get ('conversation_saved',False ):
                self ._save_conversation_to_history ()

            self ._reset_generation_state ()

            if self .state .target_area :
                self .state .target_area .tag_redraw ()

            if not response .success :
                logger .error (f"API generation failed: {getattr(response, 'error', 'Generation failed')}")

        except Exception as e :
            logger .error (f"Error in API completion: {e}")
            self ._try_save_conversation_on_error ()
            self ._reset_generation_state ()
        return None 

    def _finalize_response_content (self ,response ):
        message_id =getattr (response ,'message_id',None )or f"msg_{int(time.time() * 1000)}"

        if not (hasattr(response, 'output_content') and response.output_content):
            # Check for error or empty success
            error_msg = getattr(response, 'error', None)
            fallback_text = f"Error: {error_msg}" if error_msg else "(No response content received from AI)"
            
            logger.warning(f"Finalizing with empty content. Fallback: '{fallback_text}'")
            self._track_assistant_message(message_id, fallback_text)
            
            # Force update UI
            if self._current_ai_component:
                if hasattr(self._current_ai_component, 'set_markdown'):
                    self._current_ai_component.set_markdown(fallback_text)
                else:
                    self._current_ai_component.set_message(fallback_text)
                self._resize_current_component()
            return 

        final_content =response .output_content 
        self ._track_assistant_message (message_id ,final_content )

        if self ._current_ai_component :
            current_content =""
            if hasattr (self ._current_ai_component ,'get_message'):
                current_content =self ._current_ai_component .get_message ()
            elif hasattr (self ._current_ai_component ,'markdown_text'):
                current_content =self ._current_ai_component .markdown_text 

            if current_content !=final_content :
                if hasattr (self ._current_ai_component ,'set_markdown'):
                    self ._current_ai_component .set_markdown (final_content )
                else :
                    self ._current_ai_component .set_message (final_content )

            self ._resize_current_component ()

        elif len (final_content )>self ._last_content_length and self ._content_after_tool_call :
            new_content =final_content [self ._last_content_length :].strip ()
            if new_content :
                final_component =self .factory .add_markdown_message_to_scrollview (new_content ,is_ai_response =True )
                self ._current_ai_component =final_component 
                self ._resize_current_component ()

    def _update_usage_info (self ,response ):
        if hasattr (response ,'usage_info')and response .usage_info :
            usage =response .usage_info 
            bpy .context .window_manager .vibe4d_current_usage =usage .get ('current_usage',0.0 )
            bpy .context .window_manager .vibe4d_usage_limit =usage .get ('limit',0.0 )

    def _try_save_conversation_on_error (self ):
        if not (self ._conversation_tracking and not self ._conversation_tracking ['conversation_saved']):
            return 
        try :
            self ._save_partial_conversation ()
        except Exception as save_error :
            logger .error (f"Failed to save conversation data on error: {str(save_error)}")

    def _save_partial_conversation (self ):
        user_message =self ._conversation_tracking .get ('user_message')
        if user_message :
            history_manager .add_message (bpy .context ,"user",user_message )

        final_content =self ._conversation_tracking .get ('final_content')
        tool_calls =self ._conversation_tracking .get ('tool_calls',[])

        if final_content or tool_calls :
            openai_tool_calls =self ._format_tool_calls_for_history (tool_calls )
            history_manager .add_message (bpy .context ,"assistant",final_content or "",tool_calls =openai_tool_calls )

        self ._save_tool_responses_to_history ()

    def _format_tool_calls_for_history (self ,tool_calls :list )->Optional [list ]:
        if not tool_calls :
            return None 

        sorted_tool_calls =sorted (tool_calls ,key =lambda x :x .get ('call_id',''))
        return [{
        "id":tc .get ('call_id',f"call_{i}"),
        "type":"function",
        "function":{
        "name":tc .get ('function',{}).get ('name','unknown'),
        "arguments":tc .get ('function',{}).get ('arguments','{}')
        }
        }for i ,tc in enumerate (sorted_tool_calls )]

    def _save_tool_responses_to_history (self ):
        tool_responses =self ._conversation_tracking .get ('tool_responses',[])
        if not tool_responses :
            return 

        sorted_responses =sorted (tool_responses ,key =lambda x :x .get ('call_id',''))
        for tool_response in sorted_responses :
            response_text =tool_response .get ("ui_message")or tool_response .get ("content","Tool response")
            history_manager .add_message (bpy .context ,"tool",response_text ,tool_call_id =tool_response .get ("call_id"))

    def _handle_api_error (self ,error ,response =None ):
        bpy .app .timers .register (lambda :self ._handle_error_ui_update (error ),first_interval =0.0 )

    def _handle_error_ui_update (self ,error ):
        try :
            logger .error (f"API error: {error}")
            self ._try_save_conversation_on_error ()

            error_content =create_error_context (str (error ))['formatted_message']
            self ._display_error_message (error_content )
        except Exception as e :
            logger .error (f"Error handling API error: {e}")
            self ._display_error_message (f"❌ **Error:** {error}")
        finally :
            self ._reset_generation_state ()
            if self .state .target_area :
                self .state .target_area .tag_redraw ()
        return None 

    def _display_error_message (self ,error_content :str ):
        if self .components :
            self .factory .add_error_message_to_scrollview (error_content )
            try :
                history_manager .add_error_message (bpy .context ,error_content )
            except Exception :
                pass 
        elif self ._current_ai_component :
            if hasattr (self ._current_ai_component ,'set_markdown'):
                self ._current_ai_component .set_markdown (error_content )
            else :
                self ._current_ai_component .set_message (error_content )

    def _reset_generation_state (self ):
        self ._is_generating =False 
        self ._last_content_length =0 
        self ._last_tool_call_state =None 
        self ._content_after_tool_call =False 
        self ._current_ai_component =None 

        self ._cleanup_websocket_connection ()

        self .factory ._set_send_button_mode (True )


        self ._hide_activity_indicator ()

        self ._reset_conversation_tracking ()

        if self .state .target_area :
            self .state .target_area .tag_redraw ()

    def _show_activity_indicator (self ,text :str ="Thinking..."):
        if self .factory .current_view ==ViewState .MAIN :
            view =self .factory .views .get (ViewState .MAIN )
            if view and hasattr (view ,'show_activity_indicator'):
                view .show_activity_indicator (text )
                if self .state .target_area :
                    self .state .target_area .tag_redraw ()

    def _hide_activity_indicator (self ):
        if self .factory .current_view ==ViewState .MAIN :
            view =self .factory .views .get (ViewState .MAIN )
            if view and hasattr (view ,'hide_activity_indicator'):
                view .hide_activity_indicator ()
                if self .state .target_area :
                    self .state .target_area .tag_redraw ()

    def _cleanup_websocket_connection (self ):
        try :
            if not chat_client .is_ready ():
                chat_client .close ()

        except Exception as e :
            logger .debug (f"Error during WebSocket cleanup: {e}")

    def cleanup (self ):
        if self ._is_generating :
            if hasattr (self ,'_conversation_tracking')and self ._conversation_tracking :
                if not self ._conversation_tracking .get ('conversation_saved',False ):
                    try :
                        self ._save_conversation_to_history ()
                    except Exception as save_error :
                        logger .error (f"Failed to save conversation data before cleanup: {str(save_error)}")

            self ._reset_generation_state ()

        self ._cleanup_websocket_connection ()

        if self .components :
            self .components .clear ()

        self .state .reset ()

    def _start_conversation_tracking (self ,user_prompt :str ,image_data :str =None ):
        self ._conversation_tracking ={
        'user_message':user_prompt ,
        'image_data':image_data ,
        'assistant_message_id':None ,
        'tool_calls':[],
        'tool_responses':[],
        'final_content':None ,
        'conversation_saved':False 
        }
        self ._tool_completion_blocks_created .clear ()
        self ._tool_start_blocks_created .clear ()
        self ._active_tool_components .clear ()

    def _reset_conversation_tracking (self ):
        self ._conversation_tracking ={
        'user_message':None ,
        'assistant_message_id':None ,
        'tool_calls':[],
        'tool_responses':[],
        'final_content':None ,
        'conversation_saved':False 
        }
        self ._tool_completion_blocks_created .clear ()
        self ._tool_start_blocks_created .clear ()
        self ._active_tool_components .clear ()
        self ._last_sent_prompt =None 

    def _track_assistant_message (self ,message_id :str ,content :str =""):
        """Track assistant message details."""
        self ._conversation_tracking ['assistant_message_id']=message_id 
        if content :
            self ._conversation_tracking ['final_content']=content 
        logger .debug (f"Tracked assistant message: {message_id}")

    def _track_tool_call (self ,tool_call_data :dict ):
        """Track tool call information."""
        call_id =tool_call_data .get ('call_id')


        for existing_call in self ._conversation_tracking ['tool_calls']:
            if existing_call .get ('call_id')==call_id :
                return 

        self ._conversation_tracking ['tool_calls'].append (tool_call_data )

    def _track_tool_response (self ,tool_response_data :dict ):
        """Track tool response information."""
        call_id =tool_response_data .get ('call_id')

        for existing_response in self ._conversation_tracking ['tool_responses']:
            if existing_response .get ('call_id')==call_id :
                return 

        self ._conversation_tracking ['tool_responses'].append (tool_response_data )
        logger .debug (f"Tracked tool response for call_id: {call_id}")

    def _save_conversation_to_history (self ):
        if self ._conversation_tracking ['conversation_saved']:
            return 

        try :
            user_message =self ._conversation_tracking ['user_message']
            image_data =self ._conversation_tracking .get('image_data')
            if user_message :
                history_manager .add_message (bpy .context ,"user",user_message, image_data=image_data )

            final_content =self ._conversation_tracking ['final_content']
            tool_calls =self ._conversation_tracking ['tool_calls']

            if final_content or tool_calls :
                openai_tool_calls =self ._format_tool_calls_for_history (tool_calls )
                history_manager .add_message (bpy .context ,"assistant",final_content or "",tool_calls =openai_tool_calls )

            self ._save_tool_responses_to_history ()
            self ._save_image_messages_to_history ()

            self ._conversation_tracking ['conversation_saved']=True 
        except Exception as e :
            logger .error (f"Failed to save conversation to history: {str(e)}")

    def _save_image_messages_to_history (self ):
        tool_responses =self ._conversation_tracking .get ('tool_responses',[])
        for tool_response in sorted (tool_responses ,key =lambda x :x .get ('call_id','')):
            image_data_info =tool_response .get ('image_data')
            if not image_data_info :
                continue 

            data_uri =image_data_info .get ('data_uri')
            message_text =image_data_info .get ('message_text')
            call_id =tool_response .get ('call_id')

            if data_uri and message_text and call_id :
                history_manager .add_message_after_tool_response (
                bpy .context ,"user",message_text ,call_id ,image_data =data_uri 
                )

    def handle_message_send (self ,text :str ):
        if text .strip ():
            self ._handle_send_with_text (text .strip ())

    def _handle_send_with_text (self ,text :str ):
        if not self .components :
            return 

        if self ._is_generating :
            logger .warning ("Generation already in progress")
            return 

        try :
            try :
                context =bpy .context 
                current_chat_id =getattr (context .scene ,'vibe4d_current_chat_id','')
                if current_chat_id :
                    history_manager .clear_unsent_text (context ,current_chat_id )
            except Exception as e :
                logger .debug (f"Could not clear unsent text: {e}")

            self .factory .add_message_to_scrollview (text ,is_ai_response =False )

            self ._is_generating =True 
            self ._last_content_length =0 
            self ._last_tool_call_state =None 
            self ._content_after_tool_call =False 
            self .factory ._set_send_button_mode (False )


            self ._show_activity_indicator ("Thinking...")

            self ._current_ai_component =self .factory .add_markdown_message_to_scrollview ("",
            is_ai_response =True )

            self ._start_real_api_generation (text )

            if self .state .target_area :
                self .state .target_area .tag_redraw ()

        except Exception as e :
            logger .error (f"Error in _handle_send_with_text: {e}")
            self ._reset_generation_state ()

    def _handle_add (self ):
        try :
            self ._reset_generation_state ()

            try :
                current_view =self .factory .get_current_view ()
                if current_view and hasattr (current_view ,'get_message_scrollview'):
                    message_scrollview =current_view .get_message_scrollview ()
                    if message_scrollview :
                        message_scrollview .children .clear ()
                        message_scrollview ._update_content_bounds ()
                        logger .info ("Cleared message scrollview UI")
            except Exception as e :
                logger .error (f"Error clearing message scrollview: {e}")

            try :
                context =bpy .context 
                context .scene .vibe4d_console_output =""
            except Exception as e :
                logger .error (f"Error clearing scene state: {e}")

            if self .state .target_area :
                self .state .target_area .tag_redraw ()

        except Exception as e :
            logger .error (f"Error in _handle_add: {e}")
            self ._reset_generation_state ()

    def _handle_history (self ):
        self .factory .switch_to_view (ViewState .HISTORY )

    def _handle_settings (self ):
        self .factory .switch_to_view (ViewState .SETTINGS )

    def _handle_model_change (self ,selected_model :str ):
        from .models import display_to_internal 
        bpy .context .scene .vibe4d_model =display_to_internal (selected_model )

    def _handle_provider_change(self, provider_id: str):
        """Handle provider change from dropdown."""
        try:
            import bpy
            # Map display values which might be human readable to ENUM keys if needed
            display_map = {"MiniMax": "MINIMAX", "OpenAI": "OPENAI", "Google": "GOOGLE", "Ollama": "OLLAMA"}
            internal_id = display_map.get(provider_id, provider_id).upper()
            
            # Additional validation
            valid_providers = ["MINIMAX", "OPENAI", "GOOGLE", "OLLAMA"]
            if internal_id not in valid_providers:
                 internal_id = "MINIMAX" # Fallback

            bpy.context.window_manager.vibe4d_provider = internal_id
            logger.info(f"Provider changed to: {internal_id}")
        except Exception as e:
            logger.error(f"Error handling provider change: {e}")

 
    def _handle_agent_change (self ,selected_agent_display :str ):
        agent_map ={
        "Orchestrator":"ORCHESTRATOR",
        "Generalist":"GENERAL",
        "Modeler":"MODELER",
        "Shading Expert":"SHADING",
        "Animator":"ANIMATOR",
        "Director":"DIRECTOR"
        }
        internal_agent =agent_map .get (selected_agent_display ,"GENERAL")
        bpy .context .scene .vibe4d_active_agent =internal_agent 
        logger .info (f"Switched specialized agent to: {internal_agent}")

    def _handle_auth_submit (self ):
        current_view =self .factory .views .get (self .factory .current_view )
        if current_view and hasattr (current_view ,'get_license_key'):
            license_key =current_view .get_license_key ()
        else :
            license_key =""

        if license_key :
            self ._authenticate_success ()
        else :
            logger .warning ("No license key provided")

    def _handle_get_license (self ):

        pass 

    def _authenticate_success (self ):
        self .factory .switch_to_view (ViewState .MAIN )

    def _delayed_init_check (self ):
        try :
            if self .state .is_enabled and self .state .target_area :
                if not self .ui_layout or not self .state .components :
                    logger .warning ("UI not fully initialized, attempting reinitialization")
                    success =self .force_ui_reinitialization ()
                    if not success :
                        logger .error ("UI reinitialization failed")
                        bpy .app .timers .register (self ._retry_init ,first_interval =1.0 )
            return None 
        except Exception as e :
            logger .error (f"Error in delayed init check: {e}")
            return None 

    def _retry_init (self ):
        try :
            if self .state .is_enabled and self .state .target_area :
                if not self .ui_layout or not self .state .components :
                    logger .warning ("Retrying UI initialization...")
                    self .force_ui_reinitialization ()
            return None 
        except Exception as e :
            logger .error (f"Error in retry init: {e}")
            return None 

    def enable_overlay (self ,target_area =None ):
        try :
            self .state .target_area =target_area 
            self .state .is_enabled =True 

            self ._original_workspace =bpy .context .window .workspace 
            self ._original_screen =bpy .context .window .screen 

            self ._current_ui_scale =CoordinateSystem .get_ui_scale ()
            self ._ui_scale_check_counter =0 

            try :
                ui_state_manager .save_ui_state (bpy .context ,self ,target_area )
            except Exception as e :
                logger .debug (f"Could not save UI state: {e}")

            self .factory .switch_to_appropriate_view_on_startup ()

            if self .draw_handler is None :
                self .draw_handler =SpaceView3D .draw_handler_add (
                self ._draw_callback ,(),'WINDOW','POST_PIXEL'
                )

            if self .cursor_redraw_handler is None :
                self .cursor_redraw_handler =bpy .app .timers .register (self ._enforce_ui_settings ,
                first_interval =self .performance_config .timer_interval )
            try :
                bpy .ops .vibe4d .ui_modal_handler ('INVOKE_DEFAULT')
            except Exception as e :
                logger .warning (f"Failed to start modal handler: {e}")

            self ._redraw_viewports ()

            bpy .app .timers .register (self ._delayed_init_check ,first_interval =0.3 )

        except Exception as e :
            logger .error (f"Error enabling overlay: {e}")
            import traceback 
            logger .error (traceback .format_exc ())
            raise 

    def disable_overlay (self ):
        if not self .state .is_enabled :
            return 

        try :
            ui_state_manager .clear_ui_state (bpy .context )
        except Exception :
            pass 

        if self .draw_handler :
            bpy .types .SpaceView3D .draw_handler_remove (self .draw_handler ,'WINDOW')
            self .draw_handler =None 

        self ._cleanup_timers ()

        self .state .is_enabled =False 
        self .state .target_area =None 
        self .state .components .clear ()
        self .state .focused_component =None 

        for attr in ('_original_workspace','_original_screen'):
            if hasattr (self ,attr ):
                delattr (self ,attr )

        self ._current_ui_scale =None 
        self ._ui_scale_check_counter =0 
        self ._ui_recreation_in_progress =False 
        self ._ui_recreation_lock_start_time =None 

        self .reset_cursor_to_default ()
        self .factory .cleanup ()
        self ._redraw_viewports ()

    def _cleanup_timers (self ):
        timers_to_cleanup =[
        ('_resize_timer',True ),
        ('_cursor_timer',False ),
        ('_animation_timer',False ),
        ]

        for timer_name ,clear_pending in timers_to_cleanup :
            timer =getattr (self ,timer_name ,None )
            if timer is not None :
                try :
                    bpy .app .timers .unregister (timer )
                except Exception :
                    pass 
                if hasattr (self ,timer_name ):
                    if timer_name .startswith ('_')and not timer_name =='_resize_timer':
                        delattr (self ,timer_name )
                    else :
                        setattr (self ,timer_name ,None )

        self ._pending_viewport_size =None 

        if self .cursor_redraw_handler :
            try :
                bpy .app .timers .unregister (self .cursor_redraw_handler )
            except Exception :
                pass 
            self .cursor_redraw_handler =None 

    def _draw_callback (self ):
        try :
            if not self .state .is_enabled or not self .state .target_area :
                return 

            context =bpy .context 
            region =context .region 
            area =context .area 

            if not region or area !=self .state .target_area :
                return 

            self ._handle_viewport_resize (region )

            if not self ._ensure_layout_exists (region ):
                return 

            self .renderer .draw_rect (Bounds (0 ,0 ,region .width ,region .height ),UnifiedStyles .Panel )

            has_animations =self ._render_components ()

            if self .state .focused_component and isinstance (self .state .focused_component ,TextInput ):
                self ._schedule_cursor_redraw ()

            if has_animations :
                self ._schedule_animation_redraw ()

        except Exception as e :
            logger .error (f"Error in draw callback: {e}")
            try :
                self ._draw_error_message (bpy .context .region )
            except Exception :
                pass 

    def _handle_viewport_resize (self ,region ):
        new_width ,new_height =region .width ,region .height 
        if self .state .viewport_width ==new_width and self .state .viewport_height ==new_height :
            return 

        is_initial =self .state .viewport_width ==0 or self .state .viewport_height ==0 

        if is_initial :
            self .state .update_viewport_size (new_width ,new_height )
            if self .ui_layout is None :
                self ._initialize_ui_layout ()
            else :
                self ._update_layout ()
        else :
            self ._pending_viewport_size =(new_width ,new_height )
            if self ._resize_timer is not None :
                try :
                    bpy .app .timers .unregister (self ._resize_timer )
                except Exception :
                    pass 
            self ._resize_timer =bpy .app .timers .register (
            self ._on_viewport_resize_finished ,
            first_interval =self ._viewport_resize_debounce_delay 
            )

        for component in self .state .components :
            if hasattr (component ,'_render_dirty'):
                component ._render_dirty =True 

    def _ensure_layout_exists (self ,region )->bool :
        if self .ui_layout is None :
            self ._initialize_ui_layout ()
            if self .ui_layout is None :
                self ._draw_error_message (region )
                return False 

        if not self .state .components :
            self ._initialize_ui_layout ()
            if not self .state .components :
                self ._draw_error_message (region )
                return False 

        visible =[c for c in self .state .components if c .is_visible ()]
        if not visible :
            self ._draw_error_message (region )
            return False 

        return True 

    def _render_components (self )->bool :
        has_animations =False 
        for component in self .state .components :
            if not component .is_visible ():
                continue 
            try :
                component .render (self .renderer )
                if hasattr (component ,'elements'):
                    for element in component .elements :
                        if getattr (element ,'is_animated',False ):
                            has_animations =True 
                            break 
                if getattr (component ,'is_animated',False ):
                    has_animations =True 
            except Exception as e :
                logger .error (f"Error rendering {type(component).__name__}: {e}")
        return has_animations 

    def _draw_error_message (self ,region ):
        """Draw a simple error message when UI fails to load."""
        try :

            bg_bounds =Bounds (0 ,0 ,region .width ,region .height )
            bg_color =(0.1 ,0.1 ,0.1 ,0.9 )
            self .renderer .draw_rect (bg_bounds ,bg_color )


            error_text ="UI Loading Error - Please try reopening"
            text_bounds =Bounds (10 ,region .height //2 ,region .width -20 ,30 )


            from .components import Label 
            error_label =Label (error_text ,text_bounds .x ,text_bounds .y ,text_bounds .width ,text_bounds .height )
            error_label .style .text_color =(1.0 ,0.3 ,0.3 ,1.0 )
            error_label .render (self .renderer )

        except Exception as e :
            logger .error (f"Error drawing error message: {e}")

    def _schedule_animation_redraw (self ):
        """Schedule redraw for animations - OPTIMIZED."""
        import time 
        current_time =time .time ()


        animation_interval =self .performance_config .get_animation_interval ()


        if not hasattr (self ,'_animation_timer'):

            has_active_animations =self ._check_for_active_animations ()
            if has_active_animations :
                self ._animation_timer =bpy .app .timers .register (
                lambda :self ._animation_redraw_callback (),
                first_interval =animation_interval 
                )

    def _check_for_active_animations (self )->bool :
        """Check if there are actually active animations before scheduling timer."""
        try :
            if not self .state .components :
                return False 

            visible_components =[c for c in self .state .components if c .is_visible ()]

            for component in visible_components :

                if hasattr (component ,'elements'):
                    for element in component .elements :
                        if hasattr (element ,'is_animated')and element .is_animated :
                            return True 


                if hasattr (component ,'is_animated')and component .is_animated :
                    return True 

            return False 
        except Exception :
            return False 

    def _animation_redraw_callback (self ):
        try :
            if hasattr (self ,'_animation_timer'):
                del self ._animation_timer 

            if self ._is_ui_recreation_locked ():
                return None 

            if self .state .is_enabled and self .state .target_area :
                has_animations =self ._check_for_active_animations ()

                if has_animations :
                    self ._selective_redraw ()
                    return self .performance_config .get_animation_interval ()

            return None 
        except Exception as e :
            logger .error (f"Error in animation redraw callback: {e}")
            return None 

    def _schedule_cursor_redraw (self ):
        import time 
        current_time =time .time ()

        cursor_cycle_time =self .performance_config .cursor_blink_cycle 
        time_in_cycle =current_time %cursor_cycle_time 

        visible_time =cursor_cycle_time *0.67 

        if time_in_cycle <visible_time :
            next_redraw =visible_time -time_in_cycle 
        else :
            next_redraw =cursor_cycle_time -time_in_cycle 

        if (next_redraw >0.01 and not hasattr (self ,'_cursor_timer')and 
        self .state .focused_component and 
        hasattr (self .state .focused_component ,'__class__')and 
        'TextInput'in str (self .state .focused_component .__class__ )):
            self ._cursor_timer =bpy .app .timers .register (
            lambda :self ._cursor_redraw_callback (),
            first_interval =next_redraw 
            )

    def _cursor_redraw_callback (self ):
        try :
            if hasattr (self ,'_cursor_timer'):
                del self ._cursor_timer 

            if self ._is_ui_recreation_locked ():
                return None 


            if (self .state .is_enabled and self .state .target_area and 
            self .state .focused_component and 
            hasattr (self .state .focused_component ,'__class__')and 
            'TextInput'in str (self .state .focused_component .__class__ )):
                self ._selective_redraw ()
                return None 

            return None 
        except Exception as e :
            logger .error (f"Error in cursor redraw callback: {e}")
            if hasattr (self ,'_cursor_timer'):
                del self ._cursor_timer 
            return None 

    def _enforce_ui_settings (self ):
        try :
            if not self .state .is_enabled or not self .state .target_area :
                return self .performance_config .timer_interval 

            if self ._is_ui_recreation_locked ():
                return self .performance_config .timer_interval 

            needs_redraw =False 

            if self .performance_config .should_check_ui_scale (self ._ui_scale_check_counter ):
                if self ._check_ui_scale_changes ():
                    self ._handle_ui_scale_change ()
                    return self .performance_config .timer_interval 
                self ._ui_scale_check_counter =0 
            else :
                self ._ui_scale_check_counter +=1 

            if self .performance_config .should_check_theme (self ._theme_check_counter ):
                if self ._check_theme_changes ():
                    self ._refresh_all_component_themes ()
                    needs_redraw =True 
                self ._theme_check_counter =0 
            else :
                self ._theme_check_counter +=1 

            if not self ._verify_target_area_exists ():
                self ._cleanup_on_area_closure ()
                return None 

            if self .performance_config .should_enforce_viewport (self ._viewport_enforce_counter ):
                if self ._enforce_view3d_settings ():
                    needs_redraw =True 
                self ._viewport_enforce_counter =0 
            else :
                self ._viewport_enforce_counter +=1 

            if needs_redraw :
                self ._request_redraw ()

            return self .performance_config .timer_interval 

        except Exception as e :
            logger .error (f"Error enforcing UI settings: {e}")
            self ._handle_enforcement_error ()
            return None 

    def _check_theme_changes (self )->bool :
        try :
            from .blender_theme_integration import check_theme_changes 
            return check_theme_changes ()
        except Exception as e :
            logger .error (f"Error checking theme changes: {e}")
            return False 

    def _refresh_all_component_themes (self ):
        try :
            for component in self .state .components :
                if hasattr (component ,'refresh_theme'):
                    component .refresh_theme ()

            logger .debug ("Refreshed themes for all components")

        except Exception as e :
            logger .error (f"Error refreshing component themes: {e}")

    def _verify_target_area_exists (self )->bool :
        try :
            current_screen =bpy .context .screen 
            if current_screen and any (area ==self .state .target_area for area in current_screen .areas ):
                return True 

            for screen in bpy .data .screens :
                if any (area ==self .state .target_area for area in screen .areas ):
                    return True 

            return False 

        except Exception as e :
            logger .error (f"Error verifying target area exists: {e}")
            return False 

    def _cleanup_on_area_closure (self ):
        self .disable_overlay ()

    def _enforce_view3d_settings (self )->bool :
        try :
            settings_applied =False 

            for space in self .state .target_area .spaces :
                if space .type =='VIEW_3D':
                    space .show_gizmo =False 
                    space .show_region_ui =False 
                    space .show_region_toolbar =False 
                    space .show_region_header =False 
                    space .show_region_hud =False 
                    space .overlay .show_overlays =False 

                    space .shading .show_xray =False 
                    space .shading .show_shadows =False 
                    space .shading .show_cavity =False 
                    space .shading .show_object_outline =False 
                    space .shading .show_specular_highlight =False 
                    space .shading .show_backface_culling =True 
                    space .shading .use_world_space_lighting =False 

                    if hasattr (space .shading ,'show_cavity_edge'):
                        space .shading .show_cavity_edge =False 
                    if hasattr (space .shading ,'show_cavity_ridge'):
                        space .shading .show_cavity_ridge =False 
                    if hasattr (space .shading ,'show_cavity_valley'):
                        space .shading .show_cavity_valley =False 

                    if hasattr (space ,'show_region_tool_header'):
                        space .show_region_tool_header =False 
                    if hasattr (space ,'show_region_asset_shelf'):
                        try :
                            space .show_region_asset_shelf =False 
                        except AttributeError :
                            pass 

                    if space .shading .type not in ['SOLID']:
                        pass 

                    space .shading .use_dof =False 
                    if hasattr (space .shading ,'use_world_space_lighting'):
                        space .shading .use_world_space_lighting =False 

                    space .clip_start =max (space .clip_start ,0.1 )
                    space .clip_end =min (space .clip_end ,100.0 )

                    settings_applied =True 
                    break 

            return settings_applied 

        except Exception as e :
            logger .error (f"Error enforcing VIEW_3D settings: {e}")
            return False 

    def _request_redraw (self ):
        if self .state .target_area :
            self ._selective_redraw ()

    def _selective_redraw (self ):
        if self .state .target_area :
            self .state .target_area .tag_redraw ()

    def _handle_enforcement_error (self ):
        self .disable_overlay ()

    def is_ui_active (self )->bool :
        if not self .state .is_enabled or not self .state .target_area :
            return False 

        if bpy .context .screen :
            return any (area ==self .state .target_area for area in bpy .context .screen .areas )

        return False 

    def _redraw_viewports (self ):
        for area in bpy .context .screen .areas :
            if area .type =='VIEW_3D':
                area .tag_redraw ()

    def handle_mouse_event (self ,context ,event )->str :
        try :
            if not self .state .is_enabled or not self .state .target_area :
                return 'PASS_THROUGH'

            if self ._is_in_different_workspace ():
                return 'PASS_THROUGH'

            if not self ._mouse_in_target_area (event ):
                self ._handle_mouse_leave (event )
                return 'PASS_THROUGH'

            mouse_x ,mouse_y =self ._screen_to_region_coords (event ,self .state .target_area )
            if mouse_x is None :
                return 'PASS_THROUGH'

            self .state .mouse_x ,self .state .mouse_y =mouse_x ,mouse_y 
            self ._update_cursor_for_mouse_position (mouse_x ,mouse_y )

            result =self ._dispatch_mouse_event (event ,mouse_x ,mouse_y )
            return result if result else 'PASS_THROUGH'

        except Exception as e :
            logger .error (f"Error handling mouse event: {e}")
            return 'PASS_THROUGH'

    def _is_in_different_workspace (self )->bool :
        return (hasattr (self ,'_original_workspace')and hasattr (self ,'_original_screen')and 
        (bpy .context .window .workspace !=self ._original_workspace or 
        bpy .context .window .screen !=self ._original_screen ))

    def _handle_mouse_leave (self ,event ):
        if self ._last_hovered_component :
            from .types import UIEvent ,EventType 
            self ._last_hovered_component .handle_event (UIEvent (EventType .MOUSE_LEAVE ,event .mouse_x ,event .mouse_y ))
            self ._last_hovered_component =None 
            self .state .target_area .tag_redraw ()
        self .reset_cursor_to_default ()

    def _dispatch_mouse_event (self ,event ,mouse_x :int ,mouse_y :int )->Optional [str ]:
        from .types import UIEvent ,EventType 

        if event .type =='LEFTMOUSE'and event .value =='PRESS':
            return self ._handle_mouse_press (mouse_x ,mouse_y )

        if event .type =='LEFTMOUSE'and event .value =='RELEASE':
            return self ._handle_mouse_release (mouse_x ,mouse_y )

        if event .type =='MOUSEMOVE':
            if self ._mouse_pressed and self ._mouse_pressed_component :
                self ._mouse_pressed_component .handle_event (UIEvent (EventType .MOUSE_DRAG ,mouse_x ,mouse_y ))
                self .state .target_area .tag_redraw ()
            else :
                self ._handle_mouse_hover (mouse_x ,mouse_y )
            return 'RUNNING_MODAL'

        if event .type in {'WHEELUPMOUSE','WHEELDOWNMOUSE'}and event .value =='PRESS':
            return self ._handle_mouse_wheel (event ,mouse_x ,mouse_y )

        if event .type =='TRACKPADPAN':
            return self ._handle_trackpad_pan (event ,mouse_x ,mouse_y )

        if event .type in {'LEFTMOUSE','RIGHTMOUSE','MIDDLEMOUSE','WHEELUPMOUSE','WHEELDOWNMOUSE','MOUSEMOVE','INBETWEEN_MOUSEMOVE','TRACKPADPAN'}:
            return 'RUNNING_MODAL'

        return None 

    def _handle_mouse_press (self ,mouse_x :int ,mouse_y :int )->str :
        from .types import UIEvent ,EventType 
        component =self .state .get_component_at_point (mouse_x ,mouse_y )

        if component :
            self ._mouse_pressed =True 
            self ._mouse_pressed_component =component 
            component .handle_event (UIEvent (EventType .MOUSE_PRESS ,mouse_x ,mouse_y ))
        else :
            self .state .set_focus (None )
            self ._mouse_pressed =False 
            self ._mouse_pressed_component =None 

        self .state .target_area .tag_redraw ()
        return 'RUNNING_MODAL'

    def _handle_mouse_release (self ,mouse_x :int ,mouse_y :int )->str :
        from .types import UIEvent ,EventType 

        if self ._mouse_pressed and self ._mouse_pressed_component :
            self ._mouse_pressed_component .handle_event (UIEvent (EventType .MOUSE_RELEASE ,mouse_x ,mouse_y ))

            if self .state .get_component_at_point (mouse_x ,mouse_y )==self ._mouse_pressed_component :
                self ._mouse_pressed_component .handle_event (UIEvent (EventType .MOUSE_CLICK ,mouse_x ,mouse_y ))

        self ._mouse_pressed =False 
        self ._mouse_pressed_component =None 
        self .state .target_area .tag_redraw ()
        return 'RUNNING_MODAL'

    def _handle_mouse_hover (self ,mouse_x :int ,mouse_y :int ):
        from .types import UIEvent ,EventType 
        component =self .state .get_component_at_point (mouse_x ,mouse_y )

        if self ._last_hovered_component and self ._last_hovered_component !=component :
            self ._last_hovered_component .handle_event (UIEvent (EventType .MOUSE_LEAVE ,mouse_x ,mouse_y ))

        if component and component !=self ._last_hovered_component :
            component .handle_event (UIEvent (EventType .MOUSE_ENTER ,mouse_x ,mouse_y ))

        if component :
            if component .handle_event (UIEvent (EventType .MOUSE_MOVE ,mouse_x ,mouse_y )):
                self .state .target_area .tag_redraw ()

        self ._last_hovered_component =component 

    def _handle_mouse_wheel (self ,event ,mouse_x :int ,mouse_y :int )->Optional [str ]:
        from .types import UIEvent ,EventType 
        component =self .state .get_component_at_point (mouse_x ,mouse_y )

        if component :
            wheel_direction ='UP'if event .type =='WHEELUPMOUSE'else 'DOWN'
            if component .handle_event (UIEvent (EventType .MOUSE_WHEEL ,mouse_x ,mouse_y ,data ={'wheel_direction':wheel_direction })):
                self .state .target_area .tag_redraw ()
                return 'RUNNING_MODAL'
        return None 

    def _handle_trackpad_pan (self ,event ,mouse_x :int ,mouse_y :int )->Optional [str ]:
        from .types import UIEvent ,EventType 
        component =self .state .get_component_at_point (mouse_x ,mouse_y )

        if component :
            delta_y =event .mouse_y -event .mouse_prev_y 
            if abs (delta_y )>0 :
                wheel_delta =delta_y /20.0 
                if component .handle_event (UIEvent (EventType .MOUSE_WHEEL ,mouse_x ,mouse_y ,data ={'wheel_delta':wheel_delta })):
                    self .state .target_area .tag_redraw ()
                    return 'RUNNING_MODAL'
        return None 

    def handle_keyboard_event (self ,context ,event )->str :
        try :
            if not self .state .is_enabled or not self .state .target_area :
                return 'PASS_THROUGH'

            if self ._is_in_different_workspace ():
                return 'PASS_THROUGH'

            if not self .state .focused_component or event .value !='PRESS':
                return 'PASS_THROUGH'

            from .types import UIEvent ,EventType 

            import sys 
            is_macos =sys .platform =='darwin'

            modifiers =[]
            if is_macos and getattr (event ,'oskey',False ):
                modifiers .append ('CTRL')
            elif getattr (event ,'ctrl',False ):
                modifiers .append ('CTRL')
            if getattr (event ,'shift',False ):
                modifiers .append ('SHIFT')
            if getattr (event ,'alt',False ):
                modifiers .append ('ALT')

            key_name ='_'.join (modifiers +[event .type ])if modifiers else event .type 

            has_cmd_or_ctrl =(is_macos and getattr (event ,'oskey',False ))or getattr (event ,'ctrl',False )
            is_printable =len (event .unicode )==1 and event .unicode .isprintable ()
            is_text_input =is_printable and (not modifiers or modifiers ==['SHIFT'])and not has_cmd_or_ctrl 

            if is_text_input :
                consumed =self .state .focused_component .handle_event (UIEvent (EventType .TEXT_INPUT ,unicode =event .unicode ))
            else :
                consumed =self .state .focused_component .handle_event (UIEvent (EventType .KEY_PRESS ,key =key_name ))
                if event .type =='SPACE'and not modifiers and not is_printable :
                    consumed =self .state .focused_component .handle_event (UIEvent (EventType .TEXT_INPUT ,unicode =' '))

            if consumed :
                self .state .target_area .tag_redraw ()
                return 'RUNNING_MODAL'

            if isinstance (self .state .focused_component ,TextInput ):
                return 'RUNNING_MODAL'

            return 'PASS_THROUGH'
        except Exception as e :
            logger .error (f"Error handling keyboard event: {e}")
            return 'PASS_THROUGH'

    def _mouse_in_target_area (self ,event )->bool :
        if not self .state .target_area :
            return False 

        return (self .state .target_area .x <=event .mouse_x <=self .state .target_area .x +self .state .target_area .width and 
        self .state .target_area .y <=event .mouse_y <=self .state .target_area .y +self .state .target_area .height )

    def _screen_to_region_coords (self ,event ,area )->Tuple [Optional [int ],Optional [int ]]:
        if not area :
            return None ,None 

        for region in area .regions :
            if region .type =='WINDOW':
                region_x ,region_y =CoordinateSystem .screen_to_region (
                event .mouse_x ,event .mouse_y ,area ,region 
                )

                if 0 <=region_x <=area .width and 0 <=region_y <=area .height :
                    return region_x ,region_y 

        return None ,None 

    def _check_ui_scale_changes (self )->bool :
        try :
            current_scale =CoordinateSystem .get_ui_scale ()

            if self ._current_ui_scale is None :
                self ._current_ui_scale =current_scale 
                return False 

            if abs (current_scale -self ._current_ui_scale )>0.01 :
                logger .info (f"UI scale changed: {self._current_ui_scale} -> {current_scale}")
                self ._current_ui_scale =current_scale 
                return True 

            return False 
        except Exception as e :
            logger .error (f"Error checking UI scale changes: {e}")
            return False 

    def _handle_ui_scale_change (self ):
        try :
            self ._set_ui_recreation_lock (True )

            current_focused_component =self .state .focused_component 

            if self .state .viewport_width >0 and self .state .viewport_height >0 :
                self ._recreate_ui_for_view_change (is_view_change =False )
                logger .info ("UI completely recreated for scale change")

                if current_focused_component is not None :
                    for component in self .state .components :
                        if type (component )==type (current_focused_component ):
                            self .state .set_focus (component )
                            break 

        except Exception as e :
            logger .error (f"Error handling UI scale change: {e}")
            try :
                if self .ui_layout and self .state .viewport_width >0 and self .state .viewport_height >0 :
                    self ._update_layout ()

                if self .state .target_area :
                    self .state .target_area .tag_redraw ()
            except Exception as fallback_error :
                logger .error (f"Fallback layout update also failed: {fallback_error}")
        finally :
            self ._set_ui_recreation_lock (False )

    def _set_ui_recreation_lock (self ,locked :bool ):
        self ._ui_recreation_in_progress =locked 
        if locked :
            self ._ui_recreation_lock_start_time =time .time ()
        else :
            self ._ui_recreation_lock_start_time =None 

    def _is_ui_recreation_locked (self )->bool :
        if (self ._ui_recreation_in_progress and self ._ui_recreation_lock_start_time and 
        time .time ()-self ._ui_recreation_lock_start_time >5.0 ):
            logger .warning ("UI recreation lock timeout - forcing unlock")
            self ._set_ui_recreation_lock (False )
            return False 
        return self ._ui_recreation_in_progress 

    def set_cursor (self ,cursor_type :CursorType ,is_override :bool =False ):
        try :
            self ._cursor_requests .append ({
            'action':'set',
            'cursor_type':cursor_type ,
            'is_override':is_override 
            })
        except Exception as e :
            logger .error (f"Failed to request cursor change to {cursor_type.value}: {e}")

    def clear_cursor_override (self ):
        self ._cursor_requests .append ({
        'action':'clear_override'
        })

    def reset_cursor_to_default (self ):
        self ._cursor_requests .append ({
        'action':'reset'
        })

    def request_cursor_change (self ,cursor_type :CursorType ):
        self .set_cursor (cursor_type )

    def _update_cursor_for_mouse_position (self ,mouse_x :int ,mouse_y :int ):
        try :
            component =self .state .get_component_at_point (mouse_x ,mouse_y )

            if component :
                desired_cursor =component .get_cursor_type ()
                self .request_cursor_change (desired_cursor )
            else :
                self .request_cursor_change (CursorType .DEFAULT )
        except Exception as e :
            logger .error (f"Error updating cursor for mouse position: {e}")

    def _recreate_ui_for_view_change (self ,is_view_change :bool =True ):
        if self .state .viewport_width ==0 or self .state .viewport_height ==0 :
            return 

        try :
            reason ="view change"if is_view_change else "UI scale change"

            if is_view_change :
                try :
                    from ..utils .scene_handler import scene_handler 
                    scene_handler .set_view_change_flag (True )
                except Exception as e :
                    logger .error (f"Error setting view change flag: {e}")

            lock_was_already_set =self ._is_ui_recreation_locked ()
            if not lock_was_already_set :
                self ._set_ui_recreation_lock (True )

            for component in self .state .components :
                if hasattr (component ,'cleanup'):
                    try :
                        component .cleanup ()
                    except Exception as e :
                        logger .debug (f"Error cleaning up component during {reason}: {e}")

            self .state .components .clear ()

            if hasattr (layout_manager ,'containers'):
                layout_manager .containers .clear ()
                layout_manager .layouts .clear ()
                layout_manager .constraints .clear ()
                if hasattr (layout_manager ,'container_bounds'):
                    layout_manager .container_bounds .clear ()

            self .ui_layout =self .factory .create_layout (
            self .state .viewport_width ,
            self .state .viewport_height ,
            on_send =self ._handle_send ,
            on_add =self ._handle_add ,
            on_history =self ._handle_history ,
            on_settings =self ._handle_settings ,
            on_model_change =self ._handle_model_change ,
                    on_agent_change =self ._handle_agent_change ,
            on_auth_submit =self ._handle_auth_submit ,
            on_get_license =self ._handle_get_license ,
            on_stop_generation =self .factory ._handle_stop_generation 
            )

            self .components =self .ui_layout ['components']

            for component in self .ui_layout ['all_components']:
                self .state .add_component (component )

            for component in self .state .components :
                component .update_layout ()

            for component in self .state .components :
                if hasattr (component ,'_dimension_cache')and hasattr (component ,'invalidate'):
                    component ._dimension_cache .clear ()
                    component .invalidate ()

            if is_view_change :
                focused_component =self .factory .get_focused_component ()
                if focused_component :
                    self .state .set_focus (focused_component )

            if self .state .target_area :
                self .state .target_area .tag_redraw ()

            logger .info (f"Recreated UI for {reason}")
        except Exception as e :
            logger .error (f"Error in _recreate_ui_for_view_change: {e}")
            raise 
        finally :
            if is_view_change :
                try :
                    from ..utils .scene_handler import scene_handler 
                    scene_handler .set_view_change_flag (False )
                except Exception as e :
                    logger .error (f"Error clearing view change flag: {e}")

            if not lock_was_already_set :
                self ._set_ui_recreation_lock (False )

    def demo_no_connection_view (self ):
        self .factory .switch_to_view (ViewState .NO_CONNECTION )

    def test_connectivity_and_update_view (self ):
        if self .factory .check_and_handle_connectivity ():
            logger .info ("Connectivity test passed - connection is available")
        else :
            logger .info ("Connectivity test failed - switched to no connection view")

    def _get_tool_status_block (self ,tool_name :str ,status :str ,success :bool =True )->Optional [str ]:
        return get_tool_display_message (tool_name ,status ,success )

    def _update_tool_component_to_completed (self ,call_id :str ,tool_name :str ,success :bool ):
        """Update a tool component to completed state with proper icon."""
        try :
            if call_id not in self ._active_tool_components :
                return False 

            component =self ._active_tool_components [call_id ]

            from .components .markdown_message import create_tool_block_element 
            completed_element =create_tool_block_element (tool_name ,"completed",success )

            if hasattr (component ,'elements'):
                component .elements =[completed_element ]
                if hasattr (component ,'invalidate'):
                    component .invalidate ()
                if hasattr (component ,'_cached_wrapped_elements'):
                    component ._cached_wrapped_elements =None 
                return True 

            return False 
        except Exception as e :
            logger .error (f"Error updating tool component for {call_id}: {str(e)}")
            return False 

    def _update_tool_component (self ,call_id :str ,new_content :str ):
        """Legacy method for updating tool component with text (for backwards compat)."""
        try :
            if call_id in self ._active_tool_components :
                component =self ._active_tool_components [call_id ]
                if hasattr (component ,'set_markdown'):
                    component .set_markdown (new_content )
                    self ._stop_animations_for_completed_tool (component ,new_content )
                    return True 
            return False 
        except Exception as e :
            logger .error (f"Error updating tool component for {call_id}: {str(e)}")
            return False 

    def _stop_animations_for_completed_tool (self ,component ,content :str ):
        try :
            if hasattr (component ,'elements'):
                for element in component .elements :
                    if hasattr (element ,'is_animated')and element .is_animated :
                        if self ._is_completed_tool_block (element .text ):
                            element .stop_animation ()
                            logger .debug (f"Stopped animation for completed tool: {element.text}")
        except Exception as e :
            logger .error (f"Error stopping animations for completed tool: {e}")

    def _is_completed_tool_block (self ,text :str )->bool :
        return is_completed_tool_text (text )

    def _cleanup_completed_tool_component (self ,call_id :str ):
        try :
            if call_id in self ._active_tool_components :
                del self ._active_tool_components [call_id ]
                return True 
            return False 
        except Exception as e :
            logger .error (f"Error cleaning up tool component for {call_id}: {str(e)}")
            return False 

    def handle_external_tool_call (self ,tool_call_data :dict ):
        try :
            call_id =tool_call_data .get ('call_id')
            tool_name =tool_call_data .get ('tool_name')
            arguments =tool_call_data .get ('arguments','{}')

            tracked_data ={
            'call_id':call_id ,
            'function':{
            'name':tool_name ,
            'arguments':arguments 
            },
            'status':'executed'
            }
            self ._track_tool_call (tracked_data )

        except Exception as e :
            logger .error (f"Failed to handle external tool call: {str(e)}")

    def handle_external_tool_response (self ,tool_response_data :dict ):
        try :
            import json 
            call_id =tool_response_data .get ('call_id')
            history_content =tool_response_data .get ('content','{}')
            ui_message =tool_response_data .get ('ui_message')or self ._extract_ui_message (history_content )

            tracked_data ={
            'call_id':call_id ,
            'content':history_content ,
            'success':tool_response_data .get ('success',True ),
            'ui_message':ui_message 
            }

            image_data =tool_response_data .get ('image_data')
            if image_data and isinstance (image_data ,dict ):
                tracked_data ['image_data']=image_data 

            self ._track_tool_response (tracked_data )
        except Exception as e :
            logger .error (f"Failed to handle external tool response: {str(e)}")

    def _extract_ui_message (self ,content :str )->str :
        try :
            import json 
            result =json .loads (content )if isinstance (content ,str )else content 
            if isinstance (result ,dict ):
                if result .get ('status')=='success':
                    result_data =result .get ('result',{})
                    if isinstance (result_data ,str )and result_data .strip ():
                        return result_data .strip ()
                    return "Tool executed successfully"
                return str (result .get ('result','Tool execution failed'))
            return str (result )
        except Exception :
            return "Tool response received"

    def save_current_ui_state (self ):
        if self .state .is_enabled and self .state .target_area :
            ui_state_manager .save_ui_state (bpy .context ,self ,self .state .target_area )

    def force_ui_reinitialization (self ):
        try :
            self .state .components .clear ()
            self .ui_layout =None 
            self .components ={}

            if hasattr (layout_manager ,'containers'):
                layout_manager .containers .clear ()
                layout_manager .layouts .clear ()
                layout_manager .constraints .clear ()
                if hasattr (layout_manager ,'container_bounds'):
                    layout_manager .container_bounds .clear ()

            if self .state .viewport_width >0 and self .state .viewport_height >0 :
                self ._initialize_ui_layout ()

                if self .ui_layout and self .state .components :
                    if self .state .target_area :
                        self .state .target_area .tag_redraw ()
                    return True 
                else :
                    return False 
            else :
                return False 

        except Exception as e :
            logger .error (f"Error during UI reinitialization: {e}")
            return False 

    def save_current_unsent_text (self ):
        current_chat_id =getattr (bpy .context .scene ,'vibe4d_current_chat_id','')
        if current_chat_id :
            current_text =self .factory .get_send_text ()if self .factory else ""
            history_manager .save_unsent_text (bpy .context ,current_chat_id ,current_text )

    def restore_current_unsent_text (self ):
        current_chat_id =getattr (bpy .context .scene ,'vibe4d_current_chat_id','')
        if current_chat_id :
            history_manager .restore_unsent_text (bpy .context ,current_chat_id )
            logger .debug (f"Restored unsent text after UI change for chat: {current_chat_id}")



ui_manager =UIManager ()
