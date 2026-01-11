"""
Response handler for MiniMax API events and tool execution.
"""

import json
import time
import os
from typing import Dict, Any, Callable, Optional, List

from ..utils.logger import logger
from .streaming_response import StreamingResponse
from .tools import TOOL_DEFINITIONS


import threading

class ResponseHandler:
    """Handles API responses and coordinates tool execution for MiniMax."""

    def __init__(self):
        self.response: Optional[StreamingResponse] = None
        self._callbacks: Dict[str, Callable] = {}
        self._last_content_length = 0
        self._messages_history: List[Dict[str, Any]] = []
        self._model = "MiniMax-M2.1"
        self._lock = threading.Lock()
        self._pending_tool_calls = 0
        self._tool_results_to_append = []
        self._bot_setting: Optional[List[Dict[str, Any]]] = None
        self._api_key: Optional[str] = None

    def start_new_response(self, callbacks: Dict[str, Callable], history: List[Dict[str, Any]] = None, model: str = "MiniMax-M2.1", bot_setting: List[Dict[str, Any]] = None, api_key: str = None):
        """Initialize new response state and callbacks."""
        with self._lock:
            self.response = StreamingResponse()
            self._callbacks = callbacks
            self._last_content_length = 0
            self._messages_history = history or []
            self._model = model
            self._pending_tool_calls = 0
            self._tool_results_to_append = []
            self._bot_setting = bot_setting
            self._api_key = api_key

    def handle_response(self, response_data: Dict[str, Any]):
        """Handle complete API response from MiniMax."""
        try:
            if not response_data:
                logger.error("Empty response received")
                self._call('on_error', "Empty response")
                return

            logger.debug(f"Processing response: {response_data}")

            # Update response state
            self.response.message_id = response_data.get("message_id", "")
            self.response.success = response_data.get("success", False)
            self.response.usage_info = response_data.get("usage_info", {})
            
            # Robust fallback: If streaming didn't enable output_content, take it from final packet
            final_content = response_data.get("content", "")
            if final_content and not self.response.output_content:
                logger.info("ResponseHandler: Streaming didn't capture content, using final content.")
                self.response.output_content = final_content
            # Optionally append if it was partial? No, usually final packet has full or delta.
            # Assuming chat_client returns 'full_content' in 'content' field for success return.
            if len(final_content) > len(self.response.output_content):
                 self.response.output_content = final_content
            
            # self.response.output_content = response_data.get("content", "") # OLD LINE
            
            # Check for errors
            if response_data.get("error"):
                self.response.error = response_data.get("error")
                self.response.success = False
                self.response.is_complete = True
                self._set_generating(False)
                self._call('on_error', self.response.error)
                return

            # Check for tool calls
            tool_calls = response_data.get("tool_calls", [])
            has_tool_calls = len(tool_calls) > 0
            
            if has_tool_calls:
                with self._lock:
                    self._pending_tool_calls = len(tool_calls)
                    self._tool_results_to_append = []
                
                # Update history with the assistant's tool call message
                assistant_message = {
                    "role": "assistant",
                    "content": response_data.get("content", ""),
                    "tool_calls": tool_calls
                }
                self._messages_history.append(assistant_message)
                
                # Signal tool call request and start execution
                for tool_call in tool_calls:
                    if self._callbacks and 'on_tool_call_request' in self._callbacks:
                        self._callbacks['on_tool_call_request'](tool_call, self.response)
                    self._handle_tool_call(tool_call)
            else:
                # No more tools, we are truly done
                self.response.is_complete = True
                self._set_generating(False)
                
                # Trigger output chunk callback if content exists
                content = response_data.get("content", "")
                if content:
                    logger.info(f"ResponseHandler: Triggering on_output_chunk with content length {len(content)}")
                    self._call('on_output_chunk', {"content": content}, self.response)
                
                # Trigger final completion
                logger.info("ResponseHandler: Triggering on_complete")
                self._call('on_complete', self.response)

        except Exception as e:
            logger.error(f"Error handling response: {str(e)}")
            self.response.error = str(e)
            self.response.is_complete = True
            self._set_generating(False)
            self._call('on_error', str(e))

    def _set_generating(self, value: bool):
        """Set generating state on chat_client safely."""
        try:
            from .chat_client import chat_client
            chat_client._is_generating = value
        except Exception:
            pass

    def _handle_tool_call(self, tool_call: Dict[str, Any]):
        """Handle a tool call request."""
        try:
            call_id = tool_call.get("id", "")
            function = tool_call.get("function", {})
            tool_name = function.get("name", "")
            arguments_json = function.get("arguments", "{}")

            if not arguments_json or arguments_json.strip() == "":
                arguments_json = "{}"

            try:
                arguments = json.loads(arguments_json)
            except json.JSONDecodeError:
                arguments = {}

            # Trigger tool started callback
            self._call('on_tool_started', {
                "tool_name": tool_name,
                "call_id": call_id,
                "arguments": arguments_json,
                "timestamp": int(time.time() * 1000)
            }, self.response)

            # Schedule tool execution
            self._schedule_tool_execution(call_id, tool_name, arguments)

        except Exception as e:
            logger.error(f"Error handling tool call: {str(e)}")
            self._on_tool_finished(tool_call.get("id", ""), {"status": "error", "result": str(e)})

    def _on_tool_finished(self, call_id: str, result: Dict[str, Any]):
        """Callback when a single tool execution finishes."""
        with self._lock:
                # Truncate extremely long results to avoid context window overflow
                content_str = json.dumps(result)
                if len(content_str) > 30000:
                    logger.warning(f"Tool result for {call_id} is too long ({len(content_str)} chars). Truncating.")
                    # Keep start and end
                    truncated_result = {
                        "status": result.get("status"),
                        "result": str(result.get("result"))[:15000] + "\n... [TRUNCATED DUE TO LENGTH] ...\n" + str(result.get("result"))[-5000:]
                    }
                    content_str = json.dumps(truncated_result)

                # Construct standard tool message
                tool_message = {
                    "role": "tool",
                    "content": content_str,
                    "tool_call_id": call_id
                }
                self._tool_results_to_append.append(tool_message)
                self._pending_tool_calls -= 1
                
                # If all pending tools for this turn are done, continue conversation
                if self._pending_tool_calls <= 0:
                    self._messages_history.extend(self._tool_results_to_append)
                    self._tool_results_to_append = []
                    self._continue_conversation()

    def _continue_conversation(self):
        """Send all collected tool results back to MiniMax."""
        from ..api.client import api_client

        def send_result_thread():
            try:
                # Call MiniMax API with full history
                success, raw_response = api_client.chat_completion(
                    messages=self._messages_history,
                    model=self._model,
                    temperature=0.7,
                    max_tokens=16384,
                    stream=True,  # ENABLE STREAMING
                    tools=TOOL_DEFINITIONS,
                    bot_setting=self._bot_setting,
                    api_key=self._api_key
                )

                if not success:
                    error_msg = raw_response .get ("error", "Unknown error") if isinstance(raw_response, dict) else f"Conversation Continue Error ({type(raw_response).__name__})"
                    logger.error(f"Continue conversation error: {error_msg}")
                    self.response.error = error_msg
                    self.response.is_complete = True
                    self._set_generating(False)
                    self._call('on_error', error_msg)
                    return

                # Process stream using chat_client's common logic
                from .chat_client import chat_client
                response_data = chat_client._process_stream(raw_response, self.response, self._callbacks)
                
                if not response_data:
                    return

                # Recalculate usage
                if "usage_info" in response_data:
                    self.response.usage_info = response_data["usage_info"]

                # Handle next turn (recursive)
                self.handle_response(response_data)

            except Exception as e:
                logger.error(f"Error in continue thread: {str(e)}")
                self.response.error = str(e)
                self.response.is_complete = True
                self._set_generating(False)
                self._call('on_error', str(e))

        thread = threading.Thread(target=send_result_thread)
        thread.daemon = True
        thread.start()

    def _schedule_tool_execution(self, call_id: str, tool_name: str, arguments: Dict[str, Any]):
        """Schedule tool execution on Blender main thread."""
        def execute_on_main_thread():
            from ..tools.manager import tools_manager
            try:
                result_data = tools_manager.handle_tool_call(tool_name, arguments)
                status = result_data.get("status", "error")
                
                tool_result = result_data.get("result", "")
                ui_status_message = self._generate_ui_status_message(tool_name, tool_result, result_data)
                
                # Trigger tool completed callback
                callback_data = {
                    "tool_name": tool_name,
                    "call_id": call_id,
                    "success": status == "success",
                    "result": str(tool_result),
                    "timestamp": int(time.time() * 1000)
                }
                
                # Include image data if available (for screenshot tools)
                if "_image_data" in result_data:
                    callback_data["image_data"] = result_data["_image_data"]
                
                self._call('on_tool_completed', callback_data, self.response)

                # Report back to orchestrator
                self._on_tool_finished(call_id, result_data)
            except Exception as e:
                logger.error(f"Tool execution failed: {e}")
                self._on_tool_finished(call_id, {"status": "error", "result": str(e)})
            return None

        import bpy
        bpy.app.timers.register(execute_on_main_thread, first_interval=0.0)

    def _generate_ui_status_message(
        self,
        tool_name: str,
        tool_result: Any,
        backend_result: Dict[str, Any]
    ) -> str:
        """Generate user-friendly status message for tool execution."""
        if tool_name == "execute_code":
            if isinstance(tool_result, str):
                 return tool_result.strip() if tool_result.strip() else "Code executed successfully"
            return "Code executed successfully"

        elif tool_name in ["screenshot_viewport", "render", "screenshot", "screenshot_camera_view", "screenshot_object"]:
            image_data_key = "data_uri" if "data_uri" in (
                tool_result if isinstance(tool_result, dict) else {}) else "image_data"

            if isinstance(tool_result, dict) and image_data_key in tool_result:
                image_width = tool_result.get("width", 0)
                image_height = tool_result.get("height", 0)

                image_message_text = "[Render captured]" if tool_name == "render" else "[Viewport captured]"
                
                image_info = {
                    "data_uri": tool_result[image_data_key],
                    "message_text": image_message_text
                }
                
                # If image_path is available (new feature), add it
                if "image_path" in tool_result:
                    image_info["file_path"] = tool_result["image_path"]
                    image_info["message_text"] = f"[Image saved to: {os.path.basename(tool_result['image_path'])}]"

                backend_result["_image_data"] = image_info

                return f"Captured {image_width}x{image_height} image successfully"
            else:
                backend_result["status"] = "error"
                return "Image capture failed"

        elif tool_name == "query_scene":
            if isinstance(tool_result, dict) and "count" in tool_result:
                count = tool_result.get("count", 0)
                return f"Found {count} results"
            else:
                return "Query executed successfully"

        else:
            return "Tool executed successfully"

    def _call(self, callback_name: str, *args):
        """Call a callback if registered."""
        if callback_name in self._callbacks:
            try:
                self._callbacks[callback_name](*args)
            except Exception as e:
                logger.error(f"Error in {callback_name} callback: {str(e)}")

    def handle_close(self, close_status_code: int, close_msg: str):
        """Handle connection close (not used for REST API)."""
        if not self.response:
            return

        if not self.response.is_complete:
            self.response.error = close_msg or "Connection closed"
            self._call('on_error', self.response.error)

    def _trigger_event_callback(self, event: str, data: Dict[str, Any]):
        """Trigger event-specific callback if registered."""
        callback_name = f"on_{event}"

        if callback_name in self._callbacks:
            try:
                self._callbacks[callback_name](data, self.response)
            except Exception as e:
                logger.error(f"Error in {callback_name} callback: {str(e)}")
