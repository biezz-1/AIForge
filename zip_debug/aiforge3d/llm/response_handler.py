"""
Response handler for MiniMax API events and tool execution.
"""

import json
import time
from typing import Dict, Any, Callable, Optional

from ..utils.logger import logger
from .streaming_response import StreamingResponse


class ResponseHandler:
    """Handles API responses and coordinates tool execution for MiniMax."""

    def __init__(self):
        self.response: Optional[StreamingResponse] = None
        self._callbacks: Dict[str, Callable] = {}
        self._last_content_length = 0

    def start_new_response(self, callbacks: Dict[str, Callable]):
        """Initialize new response state and callbacks."""
        self.response = StreamingResponse()
        self._callbacks = callbacks
        self._last_content_length = 0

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
            self.response.output_content = response_data.get("content", "")
            self.response.is_complete = True

            # Check for errors
            if response_data.get("error"):
                self.response.error = response_data.get("error")
                self.response.success = False
                self._call('on_error', self.response.error)
                return

            # Check for tool calls
            has_tool_calls = response_data.get("has_tool_calls", False)
            if has_tool_calls:
                tool_calls = response_data.get("tool_calls", [])
                for tool_call in tool_calls:
                    self._handle_tool_call(tool_call)

            # Trigger output chunk callback
            content = response_data.get("content", "")
            if content:
                self._call('on_output_chunk', {"content": content}, self.response)

            # Trigger completion callback
            self._call('on_complete', self.response)

        except Exception as e:
            logger.error(f"Error handling response: {str(e)}")
            self.response.error = str(e)
            self._call('on_error', str(e))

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
            except json.JSONDecodeError as json_err:
                logger.error(f"Failed to parse tool arguments JSON: {json_err}")
                raise ValueError(f"Invalid JSON in tool arguments: {json_err}")

            # Update response state
            self.response.current_tool_call = {
                "name": tool_name,
                "call_id": call_id,
                "arguments": arguments
            }
            self.response.current_tool_call_id = call_id
            self.response.current_tool_name = tool_name
            self.response.current_tool_status = "requested"
            self.response.current_tool_arguments = arguments_json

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
            call_id = tool_call.get("id", "")
            self._send_error_response(call_id, str(e))

    def _schedule_tool_execution(
        self,
        call_id: str,
        tool_name: str,
        arguments: Dict[str, Any]
    ):
        """Schedule tool execution on Blender main thread."""
        def execute_on_main_thread():
            from ..tools.manager import tools_manager

            try:
                result_data = tools_manager.handle_tool_call(tool_name, arguments)
                status = result_data.get("status", "error")

                if status == "error":
                    logger.debug(f"Tool {tool_name} failed")
                else:
                    logger.debug(f"Tool {tool_name} succeeded, status: {status}")

                backend_result = result_data

                if status == "success":
                    tool_result = result_data.get("result", "")
                    ui_status_message = self._generate_ui_status_message(
                        tool_name, tool_result, backend_result
                    )
                else:
                    error_message = result_data.get("result", "Tool execution failed")
                    ui_status_message = error_message

            except Exception as e:
                logger.error(f"Error executing tool '{tool_name}' on main thread: {str(e)}")
                backend_result = {
                    "status": "error",
                    "result": f"Tool call execution failed: {str(e)}"
                }
                ui_status_message = f"Tool call execution failed: {str(e)}"

            try:
                from ..ui.manager import ui_manager

                image_data = backend_result.get("_image_data")

                tool_response_data = {
                    'call_id': call_id,
                    'content': json.dumps(backend_result),
                    'success': backend_result.get("status") == "success",
                    'ui_message': ui_status_message,
                    'original_result': backend_result,
                    'image_data': image_data
                }
                ui_manager.handle_external_tool_response(tool_response_data)

                logger.debug(f"Used centralized tracking for tool response: {call_id}")
            except Exception as e:
                logger.warning(f"Failed to use centralized tool response tracking: {str(e)}")

            if "_image_data" in backend_result:
                del backend_result["_image_data"]

            # Trigger tool completed callback
            self._call('on_tool_completed', {
                "tool_name": tool_name,
                "call_id": call_id,
                "success": backend_result.get("status") == "success",
                "result": backend_result.get("result", ""),
                "timestamp": int(time.time() * 1000)
            }, self.response)

            # Continue conversation with tool result
            self._continue_with_tool_result(call_id, backend_result)

            return None

        import bpy
        bpy.app.timers.register(execute_on_main_thread, first_interval=0.0)

    def _continue_with_tool_result(self, call_id: str, result: Dict[str, Any]):
        """Send tool result back to MiniMax to continue conversation."""
        from ..api.client import api_client

        def send_result_thread():
            try:
                # Build tool result message
                tool_message = {
                    "role": "tool",
                    "content": json.dumps(result),
                    "tool_call_id": call_id
                }

                # Call MiniMax API
                success, response = api_client.chat_completion(
                    messages=[tool_message],
                    model="MiniMax-Text-01",
                    temperature=0.7,
                    max_tokens=4096,
                    stream=False
                )

                if not success:
                    error_msg = response.get("error", "Unknown error")
                    logger.error(f"Continue conversation error: {error_msg}")
                    self._call('on_error', error_msg)
                    return

                # Process continued response
                from .chat_client import chat_client
                response_data = chat_client._parse_minimax_response(response)

                # Update with continued response
                self.response.message_id = response_data.get("message_id", "")
                self.response.success = response_data.get("success", False)
                self.response.usage_info = response_data.get("usage_info", {})
                self.response.output_content = response_data.get("content", "")
                self.response.is_complete = True

                # Check for more tool calls
                if response_data.get("has_tool_calls"):
                    for tool_call in response_data.get("tool_calls", []):
                        self._handle_tool_call(tool_call)
                        return  # Wait for tool to complete before continuing

                # Trigger completion
                content = response_data.get("content", "")
                if content:
                    self._call('on_output_chunk', {"content": content}, self.response)

                self._call('on_complete', self.response)

            except Exception as e:
                logger.error(f"Error continuing conversation: {str(e)}")
                self._call('on_error', str(e))

        thread = threading.Thread(target=send_result_thread)
        thread.daemon = True
        thread.start()

    def _send_error_response(self, call_id: str, error_msg: str):
        """Send error response for a tool call."""
        error_result = {
            "status": "error",
            "result": error_msg
        }
        self._call('on_tool_completed', {
            "tool_name": "",
            "call_id": call_id,
            "success": False,
            "result": error_msg,
            "timestamp": int(time.time() * 1000)
        }, self.response)

    def _generate_ui_status_message(
        self,
        tool_name: str,
        tool_result: Any,
        backend_result: Dict[str, Any]
    ) -> str:
        """Generate user-friendly status message for tool execution."""
        if tool_name == "execute_code":
            return tool_result.strip() if tool_result.strip() else "Code executed successfully"

        elif tool_name in ["screenshot_viewport", "render", "screenshot", "screenshot_camera_view", "screenshot_object"]:
            image_data_key = "data_uri" if "data_uri" in (
                tool_result if isinstance(tool_result, dict) else {}) else "image_data"

            if isinstance(tool_result, dict) and image_data_key in tool_result:
                image_width = tool_result.get("width", 0)
                image_height = tool_result.get("height", 0)

                image_message_text = "[Render captured]" if tool_name == "render" else "[Viewport captured]"
                backend_result["_image_data"] = {
                    "data_uri": tool_result[image_data_key],
                    "message_text": image_message_text
                }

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

    def _call(self, callback_name: str, *args):
        """Call a callback if registered."""
        if callback_name in self._callbacks:
            try:
                self._callbacks[callback_name](*args)
            except Exception as e:
                logger.error(f"Error in {callback_name} callback: {str(e)}")
