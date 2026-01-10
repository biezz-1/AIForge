import json 
import uuid 
from typing import Dict ,Any ,List 

from .logger import logger 


class HistoryManager :
    def __init__ (self ):
        self ._unsent_text_per_chat :Dict [str ,str ]={}
        self ._messages_cache :Dict [str ,List [Dict [str ,Any ]]]={}
        self ._chats_cache :List [Dict [str ,Any ]]=[]
        self ._cache_valid =False 
        self ._synced_chats :set =set ()

    def _get_auth (self ,context ):
        try :
            user_id =getattr (context .window_manager ,'vibe4d_user_id','')
            token =getattr (context .window_manager ,'vibe4d_user_token','')
            return user_id ,token 
        except Exception as e :
            logger .error (f"Failed to get auth: {e}")
            return '',''

    def _is_authenticated (self ,context )->bool :
        user_id ,token =self ._get_auth (context )
        is_auth =bool (user_id and token )
        if not is_auth :
            logger .debug (f"Not authenticated: user_id={bool(user_id)}, token={bool(token)}")
        return is_auth 

    def invalidate_cache (self ):
        self ._cache_valid =False 
        self ._messages_cache .clear ()
        self ._chats_cache .clear ()

    def save_unsent_text (self ,context ,chat_id :str =None ,text :str =None ):
        if not chat_id :
            chat_id =getattr (context .scene ,'vibe4d_current_chat_id','')

        if not chat_id :
            return 

        if text is None :
            try :
                from ..ui .manager import ui_manager 
                if ui_manager and ui_manager .factory :
                    text =ui_manager .factory .get_send_text ()
                else :
                    text =""
            except Exception :
                text =""

        self ._unsent_text_per_chat [chat_id ]=text 
        context .scene .vibe4d_current_text_input =text 

    def restore_unsent_text (self ,context ,chat_id :str =None ):
        if not chat_id :
            chat_id =getattr (context .scene ,'vibe4d_current_chat_id','')

        if not chat_id :
            return 

        saved_text =self ._unsent_text_per_chat .get (chat_id ,"")

        try :
            from ..ui .manager import ui_manager 
            if ui_manager and ui_manager .factory :
                current_view =ui_manager .factory .views .get (ui_manager .factory .current_view )
                if current_view and hasattr (current_view ,'components'):
                    text_input =current_view .components .get ('text_input')
                    if text_input and hasattr (text_input ,'set_text'):
                        text_input .set_text (saved_text )

            context .scene .vibe4d_current_text_input =saved_text 

        except Exception as e :
            logger .warning (f"Failed to restore unsent text to UI: {str(e)}")
            context .scene .vibe4d_current_text_input =saved_text 

    def clear_unsent_text (self ,context ,chat_id :str =None ):
        if not chat_id :
            chat_id =getattr (context .scene ,'vibe4d_current_chat_id','')

        if not chat_id :
            return 

        if chat_id in self ._unsent_text_per_chat :
            del self ._unsent_text_per_chat [chat_id ]

        context .scene .vibe4d_current_text_input =""

    def create_new_chat (self ,context )->str :
        current_chat_id =getattr (context .scene ,'vibe4d_current_chat_id','')
        if current_chat_id :
            self .save_unsent_text (context ,current_chat_id )

        chat_id =str (uuid .uuid4 ())
        context .scene .vibe4d_current_chat_id =chat_id 
        context .scene .vibe4d_current_text_input =""
        self .clear_unsent_text (context ,chat_id )

        try :
            from ..ui .manager import ui_manager 
            if ui_manager and ui_manager .factory :
                current_view =ui_manager .factory .views .get (ui_manager .factory .current_view )
                if current_view and hasattr (current_view ,'components'):
                    text_input =current_view .components .get ('text_input')
                    if text_input and hasattr (text_input ,'set_text'):
                        text_input .set_text ("")
        except Exception as e :
            logger .debug (f"Could not clear UI text input: {e}")

        return chat_id 

    def ensure_chat_on_server (self ,context ,chat_id :str =None )->bool :
        if not chat_id :
            chat_id =getattr (context .scene ,'vibe4d_current_chat_id','')

        if not chat_id :
            return False 

        if chat_id in self ._synced_chats :
            return True 

        if not self ._is_authenticated (context ):
            return False 

        from ..api .client import api_client 
        user_id ,token =self ._get_auth (context )
        success ,data =api_client .create_chat (user_id ,token ,chat_id =chat_id )

        if success :
            logger .debug (f"Created chat on server: {chat_id}")
            self ._synced_chats .add (chat_id )
            self .invalidate_cache ()
            return True 

        logger .warning (f"Failed to create chat on server: {chat_id}")
        return False 

    def get_current_chat_id (self ,context )->str :
        chat_id =getattr (context .scene ,'vibe4d_current_chat_id','')

        if not chat_id :
            chat_id =self .create_new_chat (context )

        return chat_id 

    def get_chat_messages (self ,context ,chat_id :str =None )->List [Dict [str ,Any ]]:
        if not chat_id :
            chat_id =self .get_current_chat_id (context )

        if not chat_id :
            logger .debug ("get_chat_messages: no chat_id")
            return []

        if chat_id in self ._messages_cache :
            logger .debug (f"get_chat_messages: returning {len(self._messages_cache[chat_id])} cached messages")
            return self ._messages_cache [chat_id ]

        if not self ._is_authenticated (context ):
            logger .warning ("get_chat_messages: not authenticated")
            return []

        from ..api .client import api_client 
        user_id ,token =self ._get_auth (context )
        logger .info (f"get_chat_messages: fetching chat {chat_id[:8]}...")
        success ,data =api_client .get_chat (chat_id ,user_id ,token )

        if not success :
            logger .warning (f"Failed to fetch messages for chat {chat_id}")
            return []

        raw_messages =data .get ("messages",[])
        logger .info (f"get_chat_messages: API returned {len(raw_messages)} messages")
        messages =[]

        for msg in raw_messages :
            role =msg .get ("role","user")
            content =msg .get ("content","")

            message_dict ={"role":role ,"content":content }

            if msg .get ("tool_calls_json"):
                try :
                    message_dict ["tool_calls"]=json .loads (msg ["tool_calls_json"])
                except json .JSONDecodeError :
                    pass 

            if msg .get ("tool_call_id"):
                message_dict ["tool_call_id"]=msg ["tool_call_id"]

            messages .append (message_dict )

        self ._messages_cache [chat_id ]=messages 
        logger .debug (f"Fetched {len(messages)} messages for chat {chat_id}")
        return messages 

    def get_all_chats (self ,context )->List [Dict [str ,Any ]]:
        if self ._cache_valid and self ._chats_cache :
            logger .debug (f"Returning {len(self._chats_cache)} cached chats")
            return self ._chats_cache 

        return self ._fetch_chats_from_api (context )

    def fetch_chats_fresh (self ,context )->List [Dict [str ,Any ]]:
        return self ._fetch_chats_from_api (context )

    def _fetch_chats_from_api (self ,context )->List [Dict [str ,Any ]]:
        if not self ._is_authenticated (context ):
            logger .warning ("Not authenticated, cannot fetch chats")
            return self ._chats_cache if self ._chats_cache else []

        from ..api .client import api_client 
        user_id ,token =self ._get_auth (context )
        logger .info (f"Fetching chats for user {user_id[:8]}...")
        success ,chats =api_client .list_chats (user_id ,token )

        if not success :
            logger .warning ("Failed to fetch chats from server")
            return self ._chats_cache if self ._chats_cache else []

        logger .info (f"API returned {len(chats)} chats")
        self ._chats_cache =[
        {
        'chat_id':c .get ('id',''),
        'title':c .get ('title','New conversation'),
        'created_at':c .get ('created_at',0 ),
        'updated_at':c .get ('updated_at',0 ),
        }
        for c in chats 
        ]
        self ._cache_valid =True 
        return self ._chats_cache 

    def save_current_text_input (self ,context ,text :str ):
        context .scene .vibe4d_current_text_input =text 

    def get_current_text_input (self ,context )->str :
        return getattr (context .scene ,'vibe4d_current_text_input','')

    def switch_to_chat (self ,context ,chat_id :str ):
        current_chat_id =getattr (context .scene ,'vibe4d_current_chat_id','')

        if current_chat_id and current_chat_id !=chat_id :
            self .save_unsent_text (context ,current_chat_id )

        context .scene .vibe4d_current_chat_id =chat_id 
        self ._synced_chats .add (chat_id )
        self .restore_unsent_text (context ,chat_id )

        if chat_id in self ._messages_cache :
            del self ._messages_cache [chat_id ]

        logger .info (f"Switched to chat: {chat_id}")

    def on_scene_change (self ,context ):
        context .scene .vibe4d_current_chat_id =""
        context .scene .vibe4d_current_text_input =""

    def clear_chat (self ,context ,chat_id :str =None ):
        if not chat_id :
            chat_id =self .get_current_chat_id (context )

        if not self ._is_authenticated (context ):
            return 

        from ..api .client import api_client 
        user_id ,token =self ._get_auth (context )
        if api_client .delete_chat (chat_id ,user_id ,token ):
            logger .info (f"Deleted chat {chat_id}")
            self .invalidate_cache ()
            self ._synced_chats .discard (chat_id )
            if chat_id in self ._messages_cache :
                del self ._messages_cache [chat_id ]

    def add_message (self ,context ,role :str ,content :str ,tool_calls :List [Dict ]=None ,
    image_data :str =None ,tool_call_id :str =None )->bool :
        self .invalidate_cache ()
        return True 

    def add_error_message (self ,context ,error_content :str )->bool :
        self .invalidate_cache ()
        return True 

    def add_message_after_tool_response (self ,context ,role :str ,content :str ,tool_call_id :str ,
    image_data :str =None )->bool :
        self .invalidate_cache ()
        return True 

history_manager =HistoryManager ()
