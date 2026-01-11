"""
High-level chat client API for MiniMax AI.
"""

import threading
import json
import sys
from typing import Dict, Any, Optional, List, Tuple, Callable

import bpy

from ..utils.logger import logger
from ..api.client import api_client
from .streaming_response import StreamingResponse
from .response_handler import ResponseHandler
from .tools import TOOL_DEFINITIONS


class ChatClient:
    """High-level API for LLM chat via MiniMax REST API."""

    DEFAULT_MODEL = "MiniMax-Text-01"  # Supports vision with image input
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
        self._response_handler = ResponseHandler()

    def send_chat(
        self,
        context,
        prompt: str,
        user_id: str,
        token: str,
        model: Optional[str] = None,
        image_data: Optional[str] = None,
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
                image_data=image_data,
                include_history=include_history
            )

            # Trigger status callback
            if callbacks and 'on_status' in callbacks:
                callbacks['on_status']({"message": "Sending request to MiniMax...", "progress": 10, "stage": "sending"}, None)

            # Start generation in background thread
            # Capture API key in main thread
            api_key = getattr(context.window_manager, 'vibe4d_api_key', None)

            thread = threading.Thread(
                target=self._execute_chat,
                args=(request_data, callbacks, api_key)
            )
            thread.daemon = True
            thread.start()
            print("[AIForge] Chat thread started.")

            return True

        except Exception as e:
            logger.error(f"Failed to send chat request: {str(e)}")
            self._is_generating = False
            if callbacks and 'on_error' in callbacks:
                callbacks['on_error'](f"Failed to send request: {str(e)}")
            return False

    def _execute_chat(self, request_data: Dict[str, Any], callbacks: Optional[Dict[str, Callable]], api_key: Optional[str] = None):
        """Execute chat request in background thread."""
        response_obj = StreamingResponse()
        
        try:
            # Get messages from request
            messages = request_data.get("messages", [])
            model = request_data.get("model", self.DEFAULT_MODEL)
            
            # API key is now passed in from the main thread
            # Set API key for client
            
            # Set API key for client
            api_client.set_api_key(api_key)
            
            # Trigger status
            if callbacks and 'on_status' in callbacks:
                response_obj.stage = "thinking"
                response_obj.progress = 30
                callbacks['on_status']({"message": "MiniMax is thinking...", "progress": 30, "stage": "thinking"}, response_obj)

            # Call MiniMax API
            print(f"[AIForge] Sending API request (Stream: True, Key Present: {bool(api_key)})")
            success, raw_response = api_client.chat_completion(
                messages=messages,
                model=model,
                temperature=0.7,
                max_tokens=16384,
                stream=True,  # ENABLE STREAMING
                api_key=api_key,
                tools=request_data.get("tools"),
                bot_setting=request_data.get("bot_setting"),
                image_data=request_data.get("image_data")
            )

            if not success:
                error_msg = raw_response .get ("error", "Unknown error") if isinstance(raw_response, dict) else f"API Error (Non-dict response: {type(raw_response).__name__})"
                logger.error(f"MiniMax API error: {error_msg}")
                self._is_generating = False
                response_obj.error = error_msg
                response_obj.success = False
                if callbacks and 'on_error' in callbacks:
                    callbacks['on_error'](error_msg)
                return

            # Process stream
            print("[AIForge] Processing response stream...")
            full_response_data = self._process_stream(raw_response, response_obj, callbacks)
            print(f"[AIForge] Stream processing complete. Data obtained: {bool(full_response_data)}")
            
            if not full_response_data:
                # Error already handled in _process_stream
                return

            # Update response object final state
            response_obj.message_id = full_response_data.get("message_id", "")
            response_obj.output_content = full_response_data.get("content", "")
            response_obj.success = True
            response_obj.is_complete = True
            response_obj.usage_info = full_response_data.get("usage_info", {})
            
            # Store response data
            self._current_response_data = full_response_data

            # Use ResponseHandler to coordinate tool execution and callbacks
            self._response_handler.start_new_response(
                callbacks or {}, 
                history=messages, 
                model=model,
                bot_setting=request_data.get("bot_setting"),
                api_key=api_key
            )
            self._response_handler.handle_response(full_response_data)

            # We DO NOT set self._is_generating = False here because 
            # the tool chain might still be running in the background.
            # ResponseHandler will call self._set_generating(False) when done.

        except Exception as e:
            logger.error(f"Error in chat execution: {str(e)}")
            self._is_generating = False
            response_obj.error = str(e)
            if callbacks and 'on_error' in callbacks:
                callbacks['on_error'](f"Execution error: {str(e)}")

    def _process_stream(self, response_stream, response_obj, callbacks):
        """Process standardized stream from APIClientFacade."""
        full_content = ""
        tool_calls = []
        message_id = ""
        model_name = self.DEFAULT_MODEL
        usage_info = {}
        
        try:
            # response_stream is now a generator yielding dicts
            for chunk in response_stream:
                
                # Update Message ID / Model if present
                if chunk.get("id") and not message_id:
                    message_id = chunk.get("id")
                if chunk.get("model"):
                    model_name = chunk.get("model")
                if chunk.get("usage"):
                    # Accumulate or replace usage info
                    usage_info = chunk.get("usage")

                # 1. Update content
                chunk_content = chunk.get("content", "")
                if chunk_content:
                    logger.info(f"DEBUG: Chunk content received: '{chunk_content}'")
                    full_content += chunk_content
                    response_obj.output_content = full_content
                    
                    if callbacks and 'on_output_chunk' in callbacks:
                        # logger.info(f"ChatClient: Stream chunk received: {chunk_content[:20]}...")
                        callbacks['on_output_chunk']({"content": chunk_content}, response_obj)
                else:
                    logger.debug(f"DEBUG: Empty content in chunk: {chunk}")
                
                # 2. Accumulate tool calls
                # Normalized tool_calls are usually list of dicts: [{"id":..., "function": {"name":..., "arguments":...}}]
                # BUT deltas might be partial. Standardizer currently just passes delta.
                # Use same logic as before for accumulating delta
                raw_tool_calls_delta = chunk.get("tool_calls", [])
                if raw_tool_calls_delta:
                    for tc_delta in raw_tool_calls_delta:
                        index = tc_delta.get("index", 0)
                        while len(tool_calls) <= index:
                            tool_calls.append({"id": "", "type": "function", "function": {"name": "", "arguments": ""}})
                        
                        target_tc = tool_calls[index]
                        if tc_delta.get("id"):
                            target_tc["id"] = tc_delta.get("id")
                        if tc_delta.get("function"):
                            func_delta = tc_delta.get("function")
                            if func_delta.get("name"):
                                target_tc["function"]["name"] += func_delta.get("name")
                            if func_delta.get("arguments"):
                                target_tc["function"]["arguments"] += func_delta.get("arguments")

            return {
                "content": full_content,
                "has_tool_calls": len(tool_calls) > 0,
                "tool_calls": tool_calls,
                "usage_info": usage_info,
                "message_id": message_id,
                "model": model_name,
                "success": True
            }

        except Exception as e:
            logger.error(f"Stream processing error: {str(e)}")
            if callbacks and 'on_error' in callbacks:
                callbacks['on_error'](f"Streaming error: {str(e)}")
            return None

    def _parse_minimax_response(self, response: Any) -> Dict[str, Any]:
        """Parse MiniMax API response into standard format."""
        try:
            if not isinstance(response, dict):
                return {
                    "content": f"Error: Received non-dict response from API ({type(response).__name__})",
                    "has_tool_calls": False,
                    "message_id": "",
                    "success": False,
                    "error": "Non-dictionary response"
                }
                
            # MiniMax response structure
            choices = response.get("choices", [])
            message_id = response.get("id", "")
            
            if not choices:
                return {
                    "content": "",
                    "has_tool_calls": False,
                    "message_id": message_id,
                    "success": True,
                    "usage_info": {}
                }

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
                "usage_info": usage_info,
                "message_id": message_id,
                "model": response.get("model", self.DEFAULT_MODEL),
                "success": True
            }

        except Exception as e:
            logger.error(f"Failed to parse MiniMax response: {e}")
            return {
                "content": "",
                "has_tool_calls": False,
                "message_id": "",
                "success": False,
                "error": str(e)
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
        callbacks: Optional[Dict[str, Callable]] = None,
        api_key: Optional[str] = None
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

            # API key should be set via api_client.set_api_key() before or passed here
            # For tool continuation, we use the key already in the client or passed if needed
            
            # Continue conversation with tool result
            success, response = api_client.chat_completion(
                messages=[tool_message],
                model=self.DEFAULT_MODEL,
                temperature=0.7,
                max_tokens=4096,
                stream=False,
                api_key=api_key or api_client._api_key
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
        image_data: Optional[str] = None,
        include_history: bool = True
    ) -> Dict[str, Any]:
        """Build chat request payload."""
        model_name, instruction_text = self._get_model_and_instruction(context)
        selected_model = model or model_name
        
        # Hard override for legacy/invalid models
        if selected_model in ["claude-sonnet-4-5", "claude-opus-4-5", "gpt-4o"]:
            logger.warning(f"Detected invalid model '{selected_model}', forcing fallback to {self.DEFAULT_MODEL}")
            selected_model = self.DEFAULT_MODEL

        instructions = self._to_instruction_array(instruction_text)
        addon_info = self._get_addon_info()

        # 1. PREPARE BOT SETTING (MiniMax V2 specific)
        combined_instruction = "\n\n".join(instructions)
        schema_summary = self._get_schema_summary(context)
        if schema_summary:
            combined_instruction += f"\n\nContext: Current Blender Scene Schema:\n{schema_summary}"
            
        bot_setting = [{
            "bot_name": "AIForge Assistant",
            "content": combined_instruction
        }]

        # 2. ADD HISTORY (Truncated if needed)
        messages = []
        if include_history:
            recent_messages = self._get_chat_messages_from_history(
                context,
                limit=self.DEFAULT_HISTORY_MESSAGE_LIMIT
            )
            messages.extend(recent_messages)

        # 4. ADD HISTORY & CURRENT PROMPT
        # Enhanced history handling: convert messages with image_data to multimodal format
        formatted_messages = []
        for msg in recent_messages:
            if msg.get("image_data") and isinstance(msg.get("content"), str):
                # Convert string content + image_data to multimodal list
                formatted_messages.append({
                    "role": msg["role"],
                    "content": [
                        {"type": "image_url", "image_url": {"url": msg["image_data"]}},
                        {"type": "text", "text": msg["content"]}
                    ]
                })
            else:
                formatted_messages.append(msg)
        
        messages.extend(formatted_messages)

        messages.append({
            "role": "user",
            "content": prompt.strip()
        })

        from ..utils.history_manager import history_manager
        chat_id = history_manager.get_current_chat_id(context)

        request = {
            "user": user_id,
            "token": token,
            "chat_id": chat_id,
            "messages": messages,
            "model": selected_model,
            "tools": TOOL_DEFINITIONS,
            "bot_setting": bot_setting,
            "image_data": image_data
        }

        logger.debug(f"Built chat request with {len(messages)} messages (including system context)")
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
        """Convert instruction text to array with agent-specific logic."""
        import bpy
        from .agent_prompts import AGENT_REGISTRY
        
        # Get active agent from scene
        active_agent = getattr(bpy.context.scene, 'vibe4d_active_agent', 'GENERAL')
        
        # Load specialized base instruction
        base_instruction = AGENT_REGISTRY.get(active_agent, AGENT_REGISTRY['GENERAL'])
        
        instructions = [base_instruction]
        if instruction_text and instruction_text.strip():
            instructions.append(instruction_text.strip())
        return instructions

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
