"""
High-level chat client API for MiniMax AI.
"""

import threading
import json
from typing import Dict, Any, Optional, List, Tuple, Callable

import bpy

from ..utils.logger import logger
from ..api.client import api_client


class ChatClient:
    """High-level API for LLM chat via MiniMax REST API."""

    DEFAULT_MODEL = "MiniMax-M2.1"
    SOFTWARE_NAME = "blender"
    DEFAULT_HISTORY_MESSAGE_LIMIT = 10

    FALLBACK_ADDON_INFO = {
        "name": "AIForge 3D",
        "version": "1.0.0",
        "author": "AIForge",
        "description": "AI-powered Blender addon with MiniMax",
        "category": "Development"
    }

    def __init__(self):
        self._is_generating = False
        self._lock = threading.Lock()
        self._current_response_data = None

    def send_chat(
        self,
        context,
        prompt: str,
        user_id: str,
        token: str,
        model: Optional[str] = None,
        include_history: bool = True,
        callbacks: Optional[Dict[str, Callable]] = None
    ) -> bool:
        """
        Send chat request to MiniMax API.
        
        Args:
            context: Blender context
            prompt: User prompt
            user_id: User ID for authentication (unused for MiniMax, uses API key)
            token: Auth token (unused for MiniMax, uses API key)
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
        try:
            with self._lock:
                if self._is_generating:
                    logger.warning("Generation already in progress")
                    if callbacks and 'on_error' in callbacks:
                        callbacks['on_error']("Generation already in progress")
                    return False

                self._is_generating = True
                self._current_response_data = None

            # Build request payload
            request_data = self._build_request(
                context=context,
                prompt=prompt,
                user_id=user_id,
                token=token,
                model=model,
                include_history=include_history
            )

            # Trigger status callback
            if callbacks and 'on_status' in callbacks:
                callbacks['on_status']({"message": "Sending request to MiniMax...", "progress": 10, "stage": "sending"}, None)

            # Start generation in background thread
            thread = threading.Thread(
                target=self._execute_chat,
                args=(request_data, callbacks)
            )
            thread.daemon = True
            thread.start()

            return True

        except Exception as e:
            logger.error(f"Failed to send chat request: {str(e)}")
            self._is_generating = False
            if callbacks and 'on_error' in callbacks:
                callbacks['on_error'](f"Failed to send request: {str(e)}")
            return False

    def _execute_chat(self, request_data: Dict[str, Any], callbacks: Optional[Dict[str, Callable]]):
        """Execute chat request in background thread."""
        try:
            # Get messages from request
            messages = request_data.get("messages", [])
            model = request_data.get("model", self.DEFAULT_MODEL)
            
            # Get API key from context
            context = bpy.context
            api_key = getattr(context.window_manager, 'vibe4d_api_key', None)
            
            # Set API key for client
            api_client.set_api_key(api_key)
            
            # Trigger status
            if callbacks and 'on_status' in callbacks:
                callbacks['on_status']({"message": "MiniMax is thinking...", "progress": 30, "stage": "thinking"}, None)

            # Call MiniMax API
            success, response = api_client.chat_completion(
                messages=messages,
                model=model,
                temperature=0.7,
                max_tokens=4096,
                stream=False,
                api_key=api_key
            )

            if not success:
                error_msg = response.get("error", "Unknown error")
                logger.error(f"MiniMax API error: {error_msg}")
                self._is_generating = False
                if callbacks and 'on_error' in callbacks:
                    callbacks['on_error'](error_msg)
                return

            # Parse response
            response_data = self._parse_minimax_response(response)
            
            # Store response data
            self._current_response_data = response_data

            # Trigger status
            if callbacks and 'on_status' in callbacks:
                callbacks['on_status']({"message": "Response received", "progress": 90, "stage": "complete"}, response_data)

            # Check for tool calls (if MiniMax supports tool calls)
            if response_data.get("has_tool_calls"):
                if callbacks and 'on_tool_call_request' in callbacks:
                    for tool_call in response_data.get("tool_calls", []):
                        callbacks['on_tool_call_request'](tool_call, response_data)

            # Send output chunks
            content = response_data.get("content", "")
            if content and callbacks and 'on_output_chunk' in callbacks:
                callbacks['on_output_chunk']({"content": content}, response_data)

            # Complete
            self._is_generating = False
            if callbacks and 'on_complete' in callbacks:
                callbacks['on_complete'](response_data)

        except Exception as e:
            logger.error(f"Error in chat execution: {str(e)}")
            self._is_generating = False
            if callbacks and 'on_error' in callbacks:
                callbacks['on_error'](f"Execution error: {str(e)}")

    def _parse_minimax_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """Parse MiniMax API response into standard format."""
        try:
            # MiniMax response structure
            choices = response.get("choices", [])
            if not choices:
                return {"content": "", "has_tool_calls": False}

            choice = choices[0]
            message = choice.get("message", {})
            
            content = message.get("content", "")
            
            # Check for tool calls
            tool_calls = message.get("tool_calls", [])
            has_tool_calls = len(tool_calls) > 0

            # Usage info
            usage = response.get("usage", {})
            usage_info = {
                "prompt_tokens": usage.get("prompt_tokens", 0),
                "completion_tokens": usage.get("completion_tokens", 0),
                "total_tokens": usage.get("total_tokens", 0)
            }

            return {
                "content": content,
                "has_tool_calls": has_tool_calls,
                "tool_calls": tool_calls,
                "message_id": response.get("id", ""),
                "usage_info": usage_info,
                "model": response.get("model", self.DEFAULT_MODEL),
                "success": True
            }

        except Exception as e:
            logger.error(f"Failed to parse MiniMax response: {e}")
            return {
                "content": "",
                "has_tool_calls": False,
                "error": str(e),
                "success": False
            }

    def close(self):
        """Close connection (not needed for REST API, but kept for compatibility)."""
        self._is_generating = False

    def is_ready(self) -> bool:
        """Check if ready for new request."""
        return not self._is_generating

    def is_connected(self) -> bool:
        """Check if currently connected (always True for REST API)."""
        return True

    def send_tool_response(
        self,
        tool_call_id: str,
        result: Dict[str, Any],
        callbacks: Optional[Dict[str, Callable]] = None
    ) -> bool:
        """
        Send tool execution result back to continue conversation.
        
        Args:
            tool_call_id: ID of the tool call
            result: Tool execution result
            callbacks: Event callbacks
            
        Returns:
            True if request sent successfully
        """
        try:
            # Build tool result message
            tool_message = {
                "role": "tool",
                "content": json.dumps(result),
                "tool_call_id": tool_call_id
            }

            # Trigger status
            if callbacks and 'on_status' in callbacks:
                callbacks['on_status']({"message": "Sending tool result...", "progress": 50, "stage": "tool_result"}, None)

            # Get API key from context
            context = bpy.context
            api_key = getattr(context.window_manager, 'vibe4d_api_key', None)
            
            # Set API key for client
            api_client.set_api_key(api_key)
            
            # Continue conversation with tool result
            success, response = api_client.chat_completion(
                messages=[tool_message],
                model=self.DEFAULT_MODEL,
                temperature=0.7,
                max_tokens=4096,
                stream=False,
                api_key=api_key
            )

            if not success:
                error_msg = response.get("error", "Unknown error")
                logger.error(f"MiniMax API error: {error_msg}")
                if callbacks and 'on_error' in callbacks:
                    callbacks['on_error'](error_msg)
                return False

            # Parse and trigger response
            response_data = self._parse_minimax_response(response)
            self._current_response_data = response_data

            content = response_data.get("content", "")
            if content and callbacks and 'on_output_chunk' in callbacks:
                callbacks['on_output_chunk']({"content": content}, response_data)

            if callbacks and 'on_complete' in callbacks:
                callbacks['on_complete'](response_data)

            return True

        except Exception as e:
            logger.error(f"Failed to send tool response: {str(e)}")
            if callbacks and 'on_error' in callbacks:
                callbacks['on_error'](str(e))
            return False

    def _build_request(
        self,
        context,
        prompt: str,
        user_id: str,
        token: str,
        model: Optional[str] = None,
        include_history: bool = True
    ) -> Dict[str, Any]:
        """Build chat request payload."""
        selected_model = model or self.DEFAULT_MODEL

        instructions = self._to_instruction_array(context)
        addon_info = self._get_addon_info()

        messages = []
        if include_history:
            recent_messages = self._get_chat_messages_from_history(
                context,
                limit=self.DEFAULT_HISTORY_MESSAGE_LIMIT
            )
            messages.extend(recent_messages)

        messages.append({
            "role": "user",
            "content": prompt.strip()
        })

        schema_summary = self._get_schema_summary(context)

        from ..utils.history_manager import history_manager
        chat_id = history_manager.get_current_chat_id(context)

        request = {
            "user": user_id,
            "token": token,
            "chat_id": chat_id,
            "messages": messages,
            "model": selected_model,
            "instructions": instructions,
            "tables_schemas_summary": schema_summary,
            "software": {
                "name": self.SOFTWARE_NAME,
                "version": self._get_blender_version()
            },
            "addon": {
                "version": addon_info["version"],
                "name": addon_info["name"]
            }
        }

        logger.debug(f"Built chat request with chat_id={chat_id}, {len(messages)} messages")
        return request

    def _get_model_and_instruction(self, context) -> Tuple[str, str]:
        """Get model and instruction from context."""
        model = getattr(context.scene, 'vibe4d_model', self.DEFAULT_MODEL)
        instruction = getattr(context.scene, 'vibe4d_custom_instruction', '')
        return model, instruction

    def _get_schema_summary(self, context) -> str:
        """Get scene schema summary"""
        try:
            from ..tools.query import scene_query_engine
            return scene_query_engine.get_llm_friendly_schema_summary(context)
        except Exception as e:
            logger.warning(f"Failed to get schema summary: {str(e)}")
            return ""

    def _get_chat_messages_from_history(self, context, limit: int) -> List[Dict[str, Any]]:
        """Get recent chat messages from history"""
        try:
            from ..utils.history_manager import history_manager
            messages = history_manager.get_chat_messages(context)
            return messages[-limit:] if len(messages) > limit else messages
        except Exception as e:
            logger.error(f"Failed to get chat messages from history: {str(e)}")
            return []

    def _get_blender_version(self) -> str:
        """Get Blender version string"""
        try:
            version = bpy.app.version
            return f"{version[0]}.{version[1]}"
        except Exception as e:
            logger.error(f"Failed to get Blender version: {str(e)}")
            return "4.5"

    def _to_instruction_array(self, instruction_text: str) -> List[str]:
        """Convert instruction text to array"""
        if instruction_text and instruction_text.strip():
            return [instruction_text.strip()]
        return []

    def _get_addon_info(self) -> Dict[str, Any]:
        """Get addon information from bl_info"""
        try:
            addon_module = (
                self._find_addon_module_by_package() or 
                self._find_addon_module_by_name() or 
                self._find_addon_module_by_pattern()
            )

            if addon_module and hasattr(addon_module, 'bl_info'):
                return self._extract_addon_info_from_module(addon_module)

            logger.warning("Could not find bl_info, using fallback addon information")
            return self.FALLBACK_ADDON_INFO

        except Exception as e:
            logger.error(f"Failed to extract addon info: {str(e)}")
            return self.FALLBACK_ADDON_INFO

    def _find_addon_module_by_package(self):
        """Find addon module by package name"""
        current_package = __name__.split('.')[0]
        addon_module = sys.modules.get(current_package)

        if addon_module and hasattr(addon_module, 'bl_info'):
            logger.debug(f"Found addon module via package name: {current_package}")
            return addon_module
        return None

    def _find_addon_module_by_name(self):
        """Find addon module by name"""
        for module_name, module in sys.modules.items():
            if (hasattr(module, 'bl_info') and 
                isinstance(module.bl_info, dict) and 
                module.bl_info.get('name') == 'AIForge 3D'):
                logger.debug(f"Found addon module via name search: {module_name}")
                return module
        return None

    def _find_addon_module_by_pattern(self):
        """Find addon module by pattern"""
        for module_name, module in sys.modules.items():
            if ('vibe4d' in module_name.lower() and 
                hasattr(module, 'bl_info') and 
                isinstance(module.bl_info, dict)):
                logger.debug(f"Found addon module via name pattern: {module_name}")
                return module
        return None

    def _extract_addon_info_from_module(self, addon_module) -> Dict[str, Any]:
        """Extract addon info from module"""
        bl_info = addon_module.bl_info
        version_tuple = bl_info.get('version', (0, 0, 0))
        version_str = '.'.join(map(str, version_tuple))

        return {
            "name": bl_info.get('name', 'Unknown Addon'),
            "version": version_str,
            "author": bl_info.get('author', 'Unknown'),
            "description": bl_info.get('description', ''),
            "category": bl_info.get('category', 'Unknown')
        }


# Singleton instance
chat_client = ChatClient()
