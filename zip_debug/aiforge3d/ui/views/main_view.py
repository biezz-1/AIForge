"""
Main view for the AI chat interface.
"""

import logging 
from typing import Dict ,Any ,Optional 

from .base_view import BaseView 
from ..blender_theme_integration import get_theme_color 
from ..component_theming import get_themed_component_style 
from ..components import Label ,TextInput 
from ..components .activity_indicator import ActivityIndicator 
from ..components .dropdown import ModelDropdown 
from ..components .icon_button import IconButton 
from ..components .scrollview import ScrollView ,ScrollDirection 
from ..components .send_button import SendButton 
from ..coordinates import CoordinateSystem 
from ..layout_manager import LayoutConfig ,LayoutStrategy ,LayoutConstraints ,FlexDirection ,JustifyContent ,AlignItems 
from ..types import Bounds 
from ..unified_styles import Styles 

logger =logging .getLogger (__name__ )


class MainView (BaseView ):

    def create_layout (self ,viewport_width :int ,viewport_height :int )->Dict [str ,Any ]:
        layouts =self ._setup_layouts (viewport_width ,viewport_height )
        components =self ._create_components ()
        self ._setup_unfocus_handlers (components )
        self ._organize_components (layouts ,components )

        self .components =components 
        self .layouts =layouts 

        self ._update_all_layouts (viewport_width ,viewport_height ,components )
        self ._load_existing_chat_history ()
        self ._setup_text_input_change_handler ()

        return {
        'layouts':layouts ,
        'components':components ,
        'all_components':self ._get_all_components ()
        }

    def update_layout (self ,viewport_width :int ,viewport_height :int ):
        if self .components :
            self ._update_all_layouts (viewport_width ,viewport_height ,self .components )

    def get_focused_component (self ):
        return self .components .get ('text_input')

    def get_send_text (self )->str :
        text_input =self .components .get ('text_input')
        return text_input .get_text ().strip ()if text_input and hasattr (text_input ,'get_text')else ""

    def clear_send_text (self ):
        text_input =self .components .get ('text_input')
        if text_input and hasattr (text_input ,'set_text'):
            text_input .set_text ("")

    def get_message_scrollview (self )->Optional [ScrollView ]:
        return self .components .get ('message_scrollview')

    def show_activity_indicator (self ,text :str ="Thinking..."):
        activity_indicator =self .components .get ('activity_indicator')
        if activity_indicator :
            activity_indicator .set_text (text )
            activity_indicator .set_visible (True )

    def hide_activity_indicator (self ):
        activity_indicator =self .components .get ('activity_indicator')
        if activity_indicator :
            activity_indicator .set_visible (False )

    def is_activity_indicator_visible (self )->bool :
        activity_indicator =self .components .get ('activity_indicator')
        return activity_indicator .is_visible ()if activity_indicator else False 

    def _setup_layouts (self ,viewport_width :int ,viewport_height :int )->Dict [str ,str ]:
        layouts ={}

        layouts ['main']=self ._create_layout_container (
        "main",
        LayoutConfig (strategy =LayoutStrategy .ABSOLUTE )
        )

        layouts ['header']=self ._create_layout_container (
        "header",
        LayoutConfig (
        strategy =LayoutStrategy .FLEX_HORIZONTAL ,
        direction =FlexDirection .ROW ,
        justify_content =JustifyContent .SPACE_BETWEEN ,
        align_items =AlignItems .CENTER ,
        gap =Styles .get_header_gap ()
        )
        )

        layouts ['header_buttons']=self ._create_layout_container (
        "header_buttons",
        LayoutConfig (
        strategy =LayoutStrategy .FLEX_HORIZONTAL ,
        direction =FlexDirection .ROW ,
        justify_content =JustifyContent .END ,
        align_items =AlignItems .CENTER ,
        gap =Styles .get_button_gap ()
        )
        )

        layouts ['message_area']=self ._create_layout_container (
        "message_area",
        LayoutConfig (strategy =LayoutStrategy .ABSOLUTE )
        )

        layouts ['input_area']=self ._create_layout_container (
        "input_area",
        LayoutConfig (strategy =LayoutStrategy .ABSOLUTE )
        )

        return layouts 

    def _create_components (self )->Dict [str ,Any ]:
        components ={}

        from ..models import MODEL_OPTIONS ,internal_to_display ,DEFAULT_MODEL_INTERNAL ,DEFAULT_MODEL_DISPLAY 

        model_dropdown =ModelDropdown (
        MODEL_OPTIONS ,
        0 ,0 ,
        Styles .get_dropdown_width (),
        Styles .get_dropdown_height (),
        on_change =self .callbacks .get ('on_model_change')
        )

        try :
            import bpy 
            current_model =getattr (bpy .context .scene ,'vibe4d_model',DEFAULT_MODEL_INTERNAL )
            display_model =internal_to_display (current_model )
            model_dropdown .selected_index =MODEL_OPTIONS .index (display_model )if display_model in MODEL_OPTIONS else MODEL_OPTIONS .index (DEFAULT_MODEL_DISPLAY )
        except Exception :
            model_dropdown .selected_index =MODEL_OPTIONS .index (DEFAULT_MODEL_DISPLAY )if DEFAULT_MODEL_DISPLAY in MODEL_OPTIONS else 0 

        components ['model_dropdown']=model_dropdown 

        button_size =Styles .get_header_icon_button_size ()
        button_corner_radius =Styles .get_header_icon_button_corner_radius ()

        components ['add_button']=IconButton ("new",0 ,0 ,button_size ,button_size ,
        corner_radius =button_corner_radius ,on_click =self ._handle_add_click )
        components ['history_button']=IconButton ("history",0 ,0 ,button_size ,button_size ,
        corner_radius =button_corner_radius ,on_click =self ._handle_history_click )
        components ['settings_button']=IconButton ("settings",0 ,0 ,button_size ,button_size ,
        corner_radius =button_corner_radius ,on_click =self ._handle_settings_click )

        message_scrollview =ScrollView (0 ,0 ,600 ,400 ,reverse_y_coordinate =False )
        message_scrollview .style =get_themed_component_style ("input")
        message_scrollview .style .background_color =(0 ,0 ,0 ,0 )
        message_scrollview .style .border_color =(0 ,0 ,0 ,0 )
        message_scrollview .style .border_width =0 
        message_scrollview .scroll_direction =ScrollDirection .VERTICAL 
        message_scrollview .show_scrollbars =True 
        components ['message_scrollview']=message_scrollview 

        send_button_size =Styles .get_send_button_size ()
        send_button_spacing =Styles .get_send_button_spacing ()

        text_input =TextInput (
        placeholder ="What would you like me to do?",
        multiline =True ,
        min_height =20 ,
        max_height =Styles .get_text_input_max_height (),
        corner_radius =Styles .get_text_input_corner_radius (),
        content_padding_right =send_button_size +(send_button_spacing *2 ),
        content_padding_left =Styles .get_text_input_content_padding_left ()
        )
        text_input .style =get_themed_component_style ("input")
        text_input .style .padding =Styles .get_text_input_padding ()
        text_input .style .border_width =Styles .get_text_input_border_width ()
        text_input .on_submit =self .callbacks .get ('on_send')
        components ['text_input']=text_input 

        components ['send_button']=SendButton ("",0 ,0 ,send_button_size ,send_button_size ,
        corner_radius =Styles .get_send_button_corner_radius (),
        on_click =self .callbacks .get ('on_send'))

        activity_indicator =ActivityIndicator ("Thinking...",0 ,0 ,150 ,24 )
        activity_indicator .set_visible (False )
        components ['activity_indicator']=activity_indicator 

        return components 

    def _organize_components (self ,layouts :Dict [str ,str ],components :Dict [str ,Any ]):
        self .layout_manager .add_component (layouts ['header'],components ['model_dropdown'])
        self .layout_manager .add_component (layouts ['header_buttons'],components ['add_button'])
        self .layout_manager .add_component (layouts ['header_buttons'],components ['history_button'])
        self .layout_manager .add_component (layouts ['header_buttons'],components ['settings_button'])

        self .layout_manager .add_component (
        layouts ['message_area'],
        components ['message_scrollview'],
        LayoutConstraints (left =0 ,right =0 ,top =0 ,bottom =0 )
        )

        self .layout_manager .add_component (
        layouts ['input_area'],
        components ['text_input'],
        LayoutConstraints (left =0 ,right =0 ,bottom =0 ,top =0 )
        )

        send_button_spacing =Styles .get_send_button_spacing ()
        self .layout_manager .add_component (
        layouts ['input_area'],
        components ['send_button'],
        LayoutConstraints (
        right =send_button_spacing ,
        bottom =send_button_spacing +CoordinateSystem .scale_int (2 )
        )
        )

    def _update_all_layouts (self ,viewport_width :int ,viewport_height :int ,components :Dict [str ,Any ]):
        message_scrollview =components .get ('message_scrollview')
        old_scrollview_width =message_scrollview .bounds .width if message_scrollview else 0 

        self ._update_header_layout (viewport_width ,viewport_height ,components )
        input_bounds =self ._update_input_layout (viewport_width )
        self ._update_message_area_layout (viewport_width ,viewport_height ,components ,input_bounds )

        if message_scrollview and old_scrollview_width !=message_scrollview .bounds .width :
            self ._reflow_scrollview_children (message_scrollview )

    def _update_header_layout (self ,viewport_width :int ,viewport_height :int ,components :Dict [str ,Any ]):
        button_gap =Styles .get_button_gap ()
        buttons_container_bounds =Bounds (0 ,0 ,Styles .get_button_container_width_estimate (),Styles .get_button_container_height ())
        self .layout_manager .update_layout (self .layouts ['header_buttons'],buttons_container_bounds )

        buttons_components =self .layout_manager .containers [self .layouts ['header_buttons']]
        if buttons_components :
            total_width =sum (comp .bounds .width for comp in buttons_components )+(len (buttons_components )-1 )*button_gap 
            buttons_container_bounds =Bounds (0 ,0 ,total_width ,Styles .get_button_container_height ())
            self .layout_manager .update_layout (self .layouts ['header_buttons'],buttons_container_bounds )

        main_bounds =Bounds (0 ,0 ,viewport_width ,viewport_height )
        self .layout_manager .update_layout (self .layouts ['main'],main_bounds )

        viewport_margin =Styles .get_viewport_margin ()
        header_height =Styles .get_header_height ()
        header_y =viewport_height -header_height -viewport_margin 
        header_padding_h =Styles .get_header_padding_horizontal ()
        header_padding_v =Styles .get_header_padding_vertical ()

        content_x =viewport_margin +header_padding_h 
        content_y =header_y +header_padding_v 
        content_width =viewport_width -(viewport_margin *2 )-(header_padding_h *2 )

        dropdown =components .get ('model_dropdown')
        if dropdown :
            dropdown .set_position (content_x ,content_y )

        if buttons_components :
            buttons_start_x =content_x +content_width -total_width 
            current_x =buttons_start_x 
            for comp in buttons_components :
                comp .set_position (current_x ,content_y )
                current_x +=comp .bounds .width +button_gap 

    def _update_input_layout (self ,viewport_width :int )->Bounds :
        viewport_margin =Styles .get_viewport_margin ()
        text_input_margin =Styles .get_text_input_margin ()
        input_bounds =Bounds (
        viewport_margin +text_input_margin ,
        viewport_margin +text_input_margin ,
        viewport_width -(viewport_margin *2 )-(text_input_margin *2 ),
        Styles .get_input_area_height ()
        )
        self .layout_manager .update_layout (self .layouts ['input_area'],input_bounds )

        activity_indicator =self .components .get ('activity_indicator')
        if activity_indicator :
            indicator_height =CoordinateSystem .scale_int (24 )
            indicator_spacing =CoordinateSystem .scale_int (8 )
            indicator_y =input_bounds .y +input_bounds .height +indicator_spacing 
            activity_indicator .set_position (input_bounds .x ,indicator_y )
            activity_indicator .set_size (input_bounds .width ,indicator_height )

        return input_bounds 

    def _get_activity_indicator_reserved_height (self )->int :
        indicator_height =CoordinateSystem .scale_int (24 )
        indicator_spacing =CoordinateSystem .scale_int (8 )
        return indicator_height +indicator_spacing 

    def _update_message_area_layout (self ,viewport_width :int ,viewport_height :int ,components :Dict [str ,Any ],input_bounds :Bounds ):
        viewport_margin =Styles .get_viewport_margin ()
        header_height =Styles .get_header_height ()
        header_y =viewport_height -header_height -viewport_margin 

        message_area_spacing =CoordinateSystem .scale_int (20 )
        activity_indicator_space =self ._get_activity_indicator_reserved_height ()
        message_y =input_bounds .y +input_bounds .height +message_area_spacing +activity_indicator_space 
        message_height =max (Styles .get_min_message_height (),header_y -message_y -Styles .get_header_vertical_margin ())

        message_bounds =Bounds (0 ,message_y ,viewport_width ,message_height )
        self .layout_manager .update_layout (self .layouts ['message_area'],message_bounds )

        message_scrollview =components .get ('message_scrollview')
        if message_scrollview :
            self ._check_empty_state_position (message_scrollview )

    def _check_empty_state_position (self ,message_scrollview :ScrollView ):
        if not message_scrollview .children :
            return 

        first_child =message_scrollview .children [0 ]
        if hasattr (first_child ,'get_text')and first_child .get_text ()=="Ready when you are.":
            self ._position_empty_state_label (message_scrollview ,first_child )

    def _position_empty_state_label (self ,scrollview :ScrollView ,label ):
        label_height =30 
        message_padding =Styles .get_message_padding ()
        label_width =scrollview .bounds .width -(message_padding *2 )
        label .set_position (
        (scrollview .bounds .width -label_width )//2 ,
        (scrollview .bounds .height -label_height )//2 
        )
        label .set_size (label_width ,label_height )
        scrollview ._update_content_bounds ()

    def _reflow_scrollview_children (self ,message_scrollview :ScrollView ):
        if not message_scrollview .children :
            return 

        first_child =message_scrollview .children [0 ]
        if hasattr (first_child ,'get_text')and first_child .get_text ()=="Ready when you are.":
            return 

        max_width =self ._get_message_max_width (message_scrollview )
        message_padding =Styles .get_message_padding ()

        for child in message_scrollview .children :
            if hasattr (child ,'auto_resize_to_content'):
                child .auto_resize_to_content (max_width )

        current_y =0 
        for i ,child in enumerate (message_scrollview .children ):
            is_ai =self ._is_ai_message (child )
            message_x =message_padding if is_ai else message_scrollview .bounds .width -child .bounds .width -message_padding 

            child .set_position (message_x ,current_y if i ==0 else current_y )

            if i <len (message_scrollview .children )-1 :
                next_child =message_scrollview .children [i +1 ]
                next_is_ai =self ._is_ai_message (next_child )

                is_tool_block =hasattr (child ,'is_tool_block')and child .is_tool_block 
                next_is_tool_block =hasattr (next_child ,'is_tool_block')and next_child .is_tool_block 

                if is_tool_block or next_is_tool_block :
                    gap =Styles .get_tool_block_gap ()
                elif is_ai ==next_is_ai :
                    gap =Styles .get_same_role_message_gap ()
                else :
                    gap =Styles .get_different_role_message_gap ()

                current_y +=child .bounds .height +gap 
            else :
                current_y +=child .bounds .height 

        message_scrollview ._update_content_bounds ()

        for child in message_scrollview .children :
            if hasattr (child ,'update_layout'):
                child .update_layout ()
            if hasattr (child ,'invalidate'):
                child .invalidate ()

    def _get_message_max_width (self ,scrollview :ScrollView )->int :
        max_width =scrollview .bounds .width -(Styles .get_message_padding ()*2 )
        if scrollview .show_scrollbars and scrollview .scroll_direction in [ScrollDirection .VERTICAL ,ScrollDirection .BOTH ]:
            if scrollview .max_scroll_y >0 :
                max_width -=scrollview .scrollbar_width 
        return max_width 

    def _is_ai_message (self ,child )->bool :
        return hasattr (child ,'style')and getattr (child .style ,'border_width',0 )==0 

    def _handle_add_click (self ):
        if self .callbacks .get ('on_stop_generation'):
            self .callbacks ['on_stop_generation']()

        message_scrollview =self .components .get ('message_scrollview')
        if message_scrollview :
            message_scrollview .children .clear ()
            message_scrollview ._update_content_bounds ()
            self ._show_empty_chat_message (message_scrollview )

        try :
            import bpy 
            from ...utils .history_manager import history_manager 
            history_manager .create_new_chat (bpy .context )
        except Exception as e :
            logger .error (f"Failed to start new chat: {e}")

        if self .callbacks .get ('on_add'):
            self .callbacks ['on_add']()

    def _handle_history_click (self ):
        if self .callbacks .get ('on_view_change'):
            from ..ui_factory import ViewState 
            self .callbacks ['on_view_change'](ViewState .HISTORY )

        if self .callbacks .get ('on_history'):
            self .callbacks ['on_history']()

    def _handle_settings_click (self ):
        if self .callbacks .get ('on_view_change'):
            from ..ui_factory import ViewState 
            self .callbacks ['on_view_change'](ViewState .SETTINGS )

        if self .callbacks .get ('on_settings'):
            self .callbacks ['on_settings']()

    def _setup_unfocus_handlers (self ,components :Dict [str ,Any ]):
        message_scrollview =components .get ('message_scrollview')
        if not message_scrollview :
            return 

        original_handle_event =message_scrollview .handle_event 

        def scrollview_handle_event (event ):
            try :
                if original_handle_event (event ):
                    return True 

                from ..types import EventType 
                if event .event_type !=EventType .MOUSE_PRESS or event .data .get ('button')!='LEFT':
                    return False 

                if not message_scrollview .bounds .contains_point (event .mouse_x ,event .mouse_y ):
                    return False 

                content_width =message_scrollview .bounds .width 
                content_height =message_scrollview .bounds .height 

                if message_scrollview .show_scrollbars :
                    if message_scrollview .scroll_direction in [ScrollDirection .VERTICAL ,ScrollDirection .BOTH ]and message_scrollview .max_scroll_y >0 :
                        content_width -=message_scrollview .scrollbar_width 
                    if message_scrollview .scroll_direction in [ScrollDirection .HORIZONTAL ,ScrollDirection .BOTH ]and message_scrollview .max_scroll_x >0 :
                        content_height -=message_scrollview .scrollbar_width 

                if event .mouse_x <message_scrollview .bounds .x +content_width and event .mouse_y <message_scrollview .bounds .y +content_height :
                    text_input =components .get ('text_input')
                    if text_input and hasattr (text_input ,'ui_state')and text_input .ui_state :
                        text_input .ui_state .set_focus (None )
                    return True 

                return False 
            except Exception as e :
                logger .error (f"Error in scrollview handle_event: {e}")
                return False 

        message_scrollview .handle_event =scrollview_handle_event 

    def _convert_tool_message_to_block_format (self ,content :str ,tool_name :str =None )->str :
        try :
            from ...tools .display import get_completed_message_for_tool 
            import json 

            success =True 

            try :
                parsed =json .loads (content )if isinstance (content ,str )else content 
                if isinstance (parsed ,dict ):
                    status =parsed .get ('status','success')
                    success =status =='success'
            except (json .JSONDecodeError ,TypeError ):
                pass 

            if tool_name :
                return get_completed_message_for_tool (tool_name ,success )

            if not content .strip ()or content .strip ()in ['{}','{"status": "success"}','null','None']:
                return "[Tool completed]"

            return "[Tool completed]"

        except Exception as e :
            logger .error (f"Error converting tool message: {e}")
            return "[Tool completed]"

    def _load_existing_chat_history (self ):
        try :
            import bpy 
            context =bpy .context 
            message_scrollview =self .get_message_scrollview ()

            if not context or not context .scene or not message_scrollview :
                if message_scrollview :
                    message_scrollview .clear_children ()
                    self ._show_empty_chat_message (message_scrollview )
                return 

            current_chat_id =getattr (context .scene ,'vibe4d_current_chat_id','')

            if context .scene .name =="Scene":
                from ...utils .scene_handler import scene_handler 
                if scene_handler .check_and_clear_file_new_flag ():
                    if len (context .scene .vibe4d_chat_messages )>0 :
                        context .scene .vibe4d_chat_messages .clear ()
                        context .scene .vibe4d_current_chat_id =""
                        context .scene .vibe4d_current_text_input =""
                    message_scrollview .clear_children ()
                    self ._show_empty_chat_message (message_scrollview )
                    return 
                elif not current_chat_id :
                    message_scrollview .clear_children ()
                    self ._show_empty_chat_message (message_scrollview )
                    return 

            if not current_chat_id :
                message_scrollview .clear_children ()
                self ._show_empty_chat_message (message_scrollview )
                return 

            from ...utils .history_manager import history_manager 
            openai_messages =history_manager .get_chat_messages (context )
            message_scrollview .clear_children ()

            if not openai_messages :
                self ._show_empty_chat_message (message_scrollview )
                self ._restore_unsent_text_for_current_chat ()
                return 

            self ._render_messages (openai_messages )
            self ._restore_unsent_text_for_current_chat ()

        except Exception as e :
            logger .error (f"Failed to load chat history: {e}")
            message_scrollview =self .get_message_scrollview ()
            if message_scrollview :
                message_scrollview .clear_children ()
                self ._show_empty_chat_message (message_scrollview )

    def _render_messages (self ,openai_messages :list ):
        non_system =[msg for msg in openai_messages if msg .get ('role')!='system']

        ui_manager =None 
        if hasattr (self .callbacks .get ('on_send'),'__self__'):
            ui_manager =self .callbacks ['on_send'].__self__ 

        if not ui_manager or not hasattr (ui_manager ,'factory'):
            self ._load_messages_fallback (non_system ,self .get_message_scrollview ())
            return 

        factory =ui_manager .factory 

        tool_call_map ={}
        for msg in non_system :
            if msg .get ('role')=='assistant':
                for call in msg .get ('tool_calls',[]):
                    call_id =call .get ('id')
                    func =call .get ('function',{})
                    tool_name =func .get ('name','')
                    if call_id and tool_name :
                        tool_call_map [call_id ]=tool_name 

        i =0 
        while i <len (non_system ):
            msg =non_system [i ]
            role =msg .get ('role')

            if role =='user':
                self ._add_message_to_ui (factory ,msg ,is_ai_response =False )
                i +=1 
            elif role =='assistant':
                tool_calls =msg .get ('tool_calls',[])
                content =self ._extract_content_from_message (msg )

                if content or tool_calls :
                    self ._add_message_to_ui (factory ,msg ,is_ai_response =True )

                    for call in tool_calls :
                        call_id =call .get ('id')
                        if not call_id :
                            continue 
                        func =call .get ('function',{})
                        tool_name =func .get ('name','')
                        for j in range (i +1 ,len (non_system )):
                            resp =non_system [j ]
                            if resp .get ('role')=='tool'and resp .get ('tool_call_id')==call_id :
                                self ._add_message_to_ui (factory ,resp ,is_ai_response =True ,is_tool_message =True ,tool_name =tool_name )
                                non_system .pop (j )
                                break 
                i +=1 
            elif role =='tool':
                call_id =msg .get ('tool_call_id','')
                tool_name =tool_call_map .get (call_id ,'')
                self ._add_message_to_ui (factory ,msg ,is_ai_response =True ,is_tool_message =True ,tool_name =tool_name )
                i +=1 
            else :
                self ._add_message_to_ui (factory ,msg ,is_ai_response =True )
                i +=1 

    def _restore_unsent_text_for_current_chat (self ):
        try :
            import bpy 
            from ...utils .history_manager import history_manager 
            current_chat_id =getattr (bpy .context .scene ,'vibe4d_current_chat_id','')
            if current_chat_id :
                history_manager .restore_unsent_text (bpy .context ,current_chat_id )
        except Exception :
            pass 

    def _setup_text_input_change_handler (self ):
        try :
            text_input =self .components .get ('text_input')
            if not text_input or not hasattr (text_input ,'on_change'):
                return 

            original_on_change =text_input .on_change 

            def combined_on_change (text ):
                if original_on_change :
                    original_on_change (text )
                self ._save_unsent_text_on_change (text )

            text_input .on_change =combined_on_change 
        except Exception :
            pass 

    def _save_unsent_text_on_change (self ,text ):
        try :
            import bpy 
            from ...utils .history_manager import history_manager 
            current_chat_id =getattr (bpy .context .scene ,'vibe4d_current_chat_id','')
            if current_chat_id :
                history_manager .save_unsent_text (bpy .context ,current_chat_id ,text )
        except Exception :
            pass 

    def _load_messages_fallback (self ,messages :list ,message_scrollview :ScrollView ):
        try :
            tool_call_map ={}
            for msg in messages :
                if msg .get ('role')=='assistant':
                    for call in msg .get ('tool_calls',[]):
                        call_id =call .get ('id')
                        func =call .get ('function',{})
                        tool_name =func .get ('name','')
                        if call_id and tool_name :
                            tool_call_map [call_id ]=tool_name 

            for msg in messages :
                content =msg .get ('content','')
                if msg .get ('role')=='tool':
                    call_id =msg .get ('tool_call_id','')
                    tool_name =tool_call_map .get (call_id ,'')
                    content =self ._convert_tool_message_to_block_format (content ,tool_name )

                label =Label (content ,20 ,len (message_scrollview .children )*50 ,message_scrollview .bounds .width -40 ,40 )
                label .style =get_themed_component_style ("text")
                label .set_text_align ("left")
                message_scrollview .add_child (label )

            message_scrollview ._update_content_bounds ()
        except Exception as e :
            logger .error (f"Fallback message loading failed: {e}")

    def _show_empty_chat_message (self ,message_scrollview :ScrollView ):
        try :
            message_padding =Styles .get_message_padding ()
            label_height =30 
            label_width =message_scrollview .bounds .width -(message_padding *2 )

            label =Label (
            "Ready when you are.",
            (message_scrollview .bounds .width -label_width )//2 ,
            (message_scrollview .bounds .height -label_height )//2 ,
            label_width ,
            label_height 
            )
            label .style =get_themed_component_style ("text")
            label .style .text_color =get_theme_color ('text_muted')
            label .set_text_align ("center")

            message_scrollview .add_child (label )
            message_scrollview .show_scrollbars =False 
            message_scrollview .max_scroll_x =0 
            message_scrollview .max_scroll_y =0 
            message_scrollview .scroll_x =0 
            message_scrollview .scroll_y =0 
        except Exception as e :
            logger .error (f"Failed to show empty chat message: {e}")

    def _add_message_to_ui (self ,factory ,message ,is_ai_response =False ,is_tool_message =False ,tool_name :str =None ):
        try :
            content =self ._extract_content_from_message (message )

            if isinstance (content ,list ):
                for item in content :
                    if isinstance (item ,dict )and item .get ('type')=='text':
                        content =item .get ('text','')
                        break 
                else :
                    content ="[Image captured]"if any (isinstance (i ,dict )and i .get ('type')=='image_url'for i in content )else ""

            if is_tool_message and tool_name :
                success =self ._extract_tool_success (content )
                factory .add_tool_block_to_scrollview (tool_name ,"completed",success )
            elif is_tool_message :
                factory .add_markdown_message_to_scrollview (self ._convert_tool_message_to_block_format (content ,tool_name ),is_ai_response =True )
            elif is_ai_response :
                factory .add_markdown_message_to_scrollview (content ,is_ai_response =True )
            else :
                factory .add_message_to_scrollview (content ,is_ai_response =False )
        except Exception as e :
            logger .error (f"Failed to add message to UI: {e}")

    def _extract_tool_success (self ,content :str )->bool :
        """Extract success status from tool response content."""
        try :
            import json 
            parsed =json .loads (content )if isinstance (content ,str )else content 
            if isinstance (parsed ,dict ):
                return parsed .get ('status','success')=='success'
        except (json .JSONDecodeError ,TypeError ):
            pass 
        return True 

    def _extract_content_from_message (self ,message ):
        if isinstance (message ,dict ):
            return message .get ('content','')
        elif hasattr (message ,'content'):
            return getattr (message ,'content','')
        return str (message )
