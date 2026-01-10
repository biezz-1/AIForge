"""
History manager for AIForge 3D.
Stores chat history locally since MiniMax doesn't provide a chat history API.
"""

import json
import uuid
from typing import Dict, Any, List

from .logger import logger


class HistoryManager:
    def __init__(self):
        self._unsent_text_per_chat: Dict[str, str] = {}
        self._messages_cache: Dict[str, List[Dict[str, Any]]] = {}
        self._chats_cache: List[Dict[str, Any]] = []
        self._cache_valid = False
        self._synced_chats: set = set()

    def _get_api_key(self, context):
        """Get API key from context."""
        try:
            return getattr(context.window_manager, 'vibe4d_api_key', '')
        except Exception as e:
            logger.error(f"Failed to get API key: {e}")
            return ''

    def _is_authenticated(self, context) -> bool:
        api_key = self._get_api_key(context)
        is_auth = bool(api_key)
        if not is_auth:
            logger.debug(f"Not authenticated: api_key={bool(api_key)}")
        return is_auth

    def invalidate_cache(self):
        self._cache_valid = False
        self._messages_cache.clear()
        self._chats_cache.clear()

    def save_unsent_text(self, context, chat_id: str = None, text: str = None):
        if not chat_id:
            chat_id = getattr(context.scene, 'vibe4d_current_chat_id', '')

        if not chat_id:
            return

        if text is None:
            try:
                from ..ui.manager import ui_manager
                if ui_manager and ui_manager.factory:
                    text = ui_manager.factory.get_send_text()
                else:
                    text = ""
            except Exception:
                text = ""

        self._unsent_text_per_chat[chat_id] = text
        context.scene.vibe4d_current_text_input = text

    def restore_unsent_text(self, context, chat_id: str = None):
        if not chat_id:
            chat_id = getattr(context.scene, 'vibe4d_current_chat_id', '')

        if not chat_id:
            return

        saved_text = self._unsent_text_per_chat.get(chat_id, "")

        try:
            from ..ui.manager import ui_manager
            if ui_manager and ui_manager.factory:
                current_view = ui_manager.factory.views.get(ui_manager.factory.current_view)
                if current_view and hasattr(current_view, 'components'):
                    text_input = current_view.components.get('text_input')
                    if text_input and hasattr(text_input, 'set_text'):
                        text_input.set_text(saved_text)

            context.scene.vibe4d_current_text_input = saved_text

        except Exception as e:
            logger.warning(f"Failed to restore unsent text to UI: {str(e)}")
            context.scene.vibe4d_current_text_input = saved_text

    def clear_unsent_text(self, context, chat_id: str = None):
        if not chat_id:
            chat_id = getattr(context.scene, 'vibe4d_current_chat_id', '')

        if not chat_id:
            return

        if chat_id in self._unsent_text_per_chat:
            del self._unsent_text_per_chat[chat_id]

        context.scene.vibe4d_current_text_input = ""

    def create_new_chat(self, context) -> str:
        current_chat_id = getattr(context.scene, 'vibe4d_current_chat_id', '')
        if current_chat_id:
            self.save_unsent_text(context, current_chat_id)

        chat_id = str(uuid.uuid4())
        context.scene.vibe4d_current_chat_id = chat_id
        context.scene.vibe4d_current_text_input = ""
        self.clear_unsent_text(context, chat_id)

        # Initialize empty message list for this chat
        self._messages_cache[chat_id] = []

        try:
            from ..ui.manager import ui_manager
            if ui_manager and ui_manager.factory:
                current_view = ui_manager.factory.views.get(ui_manager.factory.current_view)
                if current_view and hasattr(current_view, 'components'):
                    text_input = current_view.components.get('text_input')
                    if text_input and hasattr(text_input, 'set_text'):
                        text_input.set_text("")
        except Exception as e:
            logger.debug(f"Could not clear UI text input: {e}")

        return chat_id

    def ensure_chat_on_server(self, context, chat_id: str = None) -> bool:
        """Note: MiniMax doesn't provide chat sync API, so this is a no-op."""
        if not chat_id:
            chat_id = getattr(context.scene, 'vibe4d_current_chat_id', '')

        if not chat_id:
            return False

        if chat_id in self._synced_chats:
            return True

        self._synced_chats.add(chat_id)
        return True

    def get_current_chat_id(self, context) -> str:
        chat_id = getattr(context.scene, 'vibe4d_current_chat_id', '')

        if not chat_id:
            chat_id = self.create_new_chat(context)

        return chat_id

    def get_chat_messages(self, context, chat_id: str = None) -> List[Dict[str, Any]]:
        if not chat_id:
            chat_id = self.get_current_chat_id(context)

        if not chat_id:
            logger.debug("get_chat_messages: no chat_id")
            return []

        # Try to load from scene properties if cache is empty or invalid
        if chat_id not in self._messages_cache or not self._messages_cache[chat_id]:
            self._load_messages_from_scene(context, chat_id)

        return self._messages_cache.get(chat_id, [])

    def _load_messages_from_scene(self, context, chat_id: str):
        """Load messages from Blender scene properties into cache."""
        try:
            messages = []
            for msg_prop in context.scene.vibe4d_chat_messages:
                if msg_prop.chat_id == chat_id:
                    msg = {
                        "role": msg_prop.role,
                        "content": msg_prop.content
                    }
                    if msg_prop.tool_calls_json:
                        try:
                            msg["tool_calls"] = json.loads(msg_prop.tool_calls_json)
                        except:
                            pass
                    if msg_prop.tool_call_id:
                        msg["tool_call_id"] = msg_prop.tool_call_id
                    if msg_prop.image_data:
                        msg["image_data"] = msg_prop.image_data
                    
                    messages.append(msg)
            
            if messages:
                self._messages_cache[chat_id] = messages
                logger.debug(f"Loaded {len(messages)} messages from scene for chat {chat_id}")
        except Exception as e:
            logger.error(f"Failed to load messages from scene: {e}")

    def save_message_to_cache(self, context, chat_id: str, role: str, content: str,
                               tool_calls: List[Dict] = None,
                               image_data: str = None,
                               tool_call_id: str = None):
        """Save a message to the local chat cache and scene properties."""
        if not chat_id:
            chat_id = self.get_current_chat_id(context)

        if chat_id not in self._messages_cache:
            self._messages_cache[chat_id] = []

        message = {"role": role, "content": content}

        if tool_calls:
            message["tool_calls"] = tool_calls

        if tool_call_id:
            message["tool_call_id"] = tool_call_id

        if image_data:
            message["image_data"] = image_data

        self._messages_cache[chat_id].append(message)
        
        # PERSIST TO SCENE
        try:
            msg_prop = context.scene.vibe4d_chat_messages.add()
            msg_prop.chat_id = chat_id
            msg_prop.role = role
            msg_prop.content = content
            if tool_calls:
                msg_prop.tool_calls_json = json.dumps(tool_calls)
            if tool_call_id:
                msg_prop.tool_call_id = tool_call_id
            if image_data:
                msg_prop.image_data = image_data
            
            import time
            msg_prop.timestamp = str(time.time())
        except Exception as e:
            logger.error(f"Failed to save message to scene properties: {e}")

        self.invalidate_cache()

    def get_all_chats(self, context) -> List[Dict[str, Any]]:
        """Return list of local chats (from cache)."""
        if self._cache_valid and self._chats_cache:
            logger.debug(f"Returning {len(self._chats_cache)} cached chats")
            return self._chats_cache

        return self._chats_cache

    def fetch_chats_fresh(self, context) -> List[Dict[str, Any]]:
        """Refresh chat list from cache."""
        return self._get_local_chats(context)

    def _get_local_chats(self, context) -> List[Dict[str, Any]]:
        """Get list of chats from local cache."""
        # Build chat list from messages cache
        chats = []
        for chat_id in self._messages_cache.keys():
            messages = self._messages_cache[chat_id]
            first_message = messages[0] if messages else {}
            title = first_message.get('content', 'New conversation')[:50] if first_message else 'New conversation'

            chats.append({
                'chat_id': chat_id,
                'title': title,
                'created_at': 0,
                'updated_at': 0,
                'message_count': len(messages)
            })

        self._chats_cache = chats
        self._cache_valid = True
        return self._chats_cache

    def save_current_text_input(self, context, text: str):
        context.scene.vibe4d_current_text_input = text

    def get_current_text_input(self, context) -> str:
        return getattr(context.scene, 'vibe4d_current_text_input', '')

    def switch_to_chat(self, context, chat_id: str):
        current_chat_id = getattr(context.scene, 'vibe4d_current_chat_id', '')

        if current_chat_id and current_chat_id != chat_id:
            self.save_unsent_text(context, current_chat_id)

        context.scene.vibe4d_current_chat_id = chat_id
        self._synced_chats.add(chat_id)
        self.restore_unsent_text(context, chat_id)

        if chat_id not in self._messages_cache:
            self._messages_cache[chat_id] = []

        logger.info(f"Switched to chat: {chat_id}")

    def on_scene_change(self, context):
        context.scene.vibe4d_current_chat_id = ""
        context.scene.vibe4d_current_text_input = ""

    def clear_chat(self, context, chat_id: str = None):
        """Clear a chat from local cache."""
        if not chat_id:
            chat_id = self.get_current_chat_id(context)

        if chat_id in self._messages_cache:
            del self._messages_cache[chat_id]

        if chat_id in self._unsent_text_per_chat:
            del self._unsent_text_per_chat[chat_id]

        self.invalidate_cache()
        self._synced_chats.discard(chat_id)

    def add_message(self, context, role: str, content: str, tool_calls: List[Dict] = None,
                    image_data: str = None, tool_call_id: str = None) -> bool:
        """Add a message to the current chat."""
        chat_id = self.get_current_chat_id(context)
        self.save_message_to_cache(context, chat_id, role, content, tool_calls, image_data, tool_call_id)
        self.invalidate_cache()
        return True

    def add_error_message(self, context, error_content: str) -> bool:
        """Add an error message to the current chat."""
        chat_id = self.get_current_chat_id(context)
        self.save_message_to_cache(context, chat_id, 'assistant', error_content)
        self.invalidate_cache()
        return True

    def add_message_after_tool_response(self, context, role: str, content: str, tool_call_id: str,
                                        image_data: str = None) -> bool:
        """Add a message after tool response."""
        chat_id = self.get_current_chat_id(context)
        self.save_message_to_cache(context, chat_id, role, content, None, image_data, tool_call_id)
        self.invalidate_cache()
        return True


# Singleton instance
history_manager = HistoryManager()
