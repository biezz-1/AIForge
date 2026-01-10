
import json
import urllib.error
import urllib.parse
import urllib.request
import ssl
import logging
from typing import Dict, Any, Tuple, Optional, List

from ..base import BaseLLMClient
from ...utils.json_utils import BlenderJSONEncoder

logger = logging.getLogger(__name__)

class MiniMaxProvider(BaseLLMClient):
    """MiniMax AI API implementation."""
    
    BASE_URL = "https://api.minimax.io"
    BASE_URL_CN = "https://api.minimaxi.com"
    CHAT_COMPLETION_URL = "/v1/text/chatcompletion_v2"
    EMBEDDINGS_URL = "/v1/text/embeddings"
    USER_AGENT = "AIForge3D-Blender/1.0.0"

    def __init__(self):
        self.timeout = 60
        self.api_base = self.BASE_URL

    def _build_headers(self, api_key: str) -> Dict[str, str]:
        return {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
            'User-Agent': self.USER_AGENT,
        }

    def _make_request(
        self,
        endpoint: str,
        method: str = "POST",
        json_data: Dict[str, Any] = None,
        api_key: str = None
    ) -> Tuple[bool, Any]:
        
        base = getattr(self, 'api_base', self.BASE_URL)
        url = f"{base}{endpoint}"
        
        try:
            headers = self._build_headers(api_key)
            if json_data:
                data = json.dumps(json_data, cls=BlenderJSONEncoder).encode('utf-8')
            else:
                data = None

            req = urllib.request.Request(url, data=data, headers=headers, method=method)
            
            # Start SSL Bypass
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            # End SSL Bypass
            
            response = urllib.request.urlopen(req, context=ctx, timeout=self.timeout)
            
            if json_data and json_data.get("stream"):
                return True, response
                
            with response:
                return True, json.loads(response.read().decode('utf-8'))

        except Exception as e:
            logger.error(f"MiniMax Request Error: {e}")
            if isinstance(e, urllib.error.HTTPError):
                try:
                    return False, json.loads(e.read().decode('utf-8'))
                except:
                    pass
            return False, {"error": str(e)}

    def chat_completion(
        self,
        messages: list,
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        stream: bool = False,
        api_key: str = None,
        tools: list = None,
        image_data: str = None
    ) -> Tuple[bool, Any]:
        
        # MiniMax specific payload structure
        payload = {
            "model": model,
            "temperature": temperature,
            "max_output_tokens": max_tokens,
            "stream": stream
        }
        
        if image_data:
            logger.info(f"MiniMaxProvider: Injecting image into message history. Image data size: {len(image_data)}")
            print(f"[MiniMax DEBUG] Received image_data. Length: {len(image_data)}. Starts with: {image_data[:60]}...")
            # Inject image into the last user message
            new_messages = []
            for i, msg in enumerate(messages):
                if i == len(messages) - 1 and msg['role'] == 'user':
                    # Ensure content is string for simple injection or list if already complex
                    orig_content = msg.get('content', '')
                    
                    if isinstance(orig_content, list):
                        # Avoid double injection if already list
                        new_content = orig_content
                    else:
                        # Put image FIRST for better attention in some models
                        new_content = [
                            {"type": "image_url", "image_url": {"url": image_data}},
                            {"type": "text", "text": str(orig_content)}
                        ]
                    new_messages.append({"role": "user", "content": new_content})
                else:
                    new_messages.append(msg)
            payload["messages"] = new_messages
        else:
             payload["messages"] = messages

        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"

        # Handle Image (MiniMax handles multimodal in messages appropriately if formatted right)
        # Note: We just handled it above by modifying payload["messages"]
            
        logger.debug(f"MiniMax payload built with {len(payload['messages'])} messages.")
        
        # Debug: Print the last message content structure
        if payload["messages"]:
            last_msg = payload["messages"][-1]
            if isinstance(last_msg.get("content"), list):
                print(f"[MiniMax DEBUG] Last message is multimodal. Content parts: {len(last_msg['content'])}")
                for i, part in enumerate(last_msg["content"]):
                    part_type = part.get("type", "unknown")
                    if part_type == "image_url":
                        url_preview = part.get("image_url", {}).get("url", "")[:60]
                        print(f"  Part {i}: {part_type} - URL starts with: {url_preview}...")
                    else:
                        text_preview = str(part.get("text", ""))[:50]
                        print(f"  Part {i}: {part_type} - Text: {text_preview}...")
            else:
                print(f"[MiniMax DEBUG] Last message content is string: {str(last_msg.get('content', ''))[:100]}...")
            
        success, response = self._make_request(
            self.CHAT_COMPLETION_URL,
            json_data=payload,
            api_key=api_key
        )
        
        if not success:
            return False, response
            
        # Check specific minimax error structure
        if isinstance(response, dict):
            base_resp = response.get("base_resp", {})
            if base_resp.get("status_code", 0) != 0:
                return False, {"error": base_resp.get("status_msg", "Unknown MiniMax Error")}
                
        return True, response

    def get_embedding(self, input_text: str, model: str, api_key: str = None) -> Tuple[bool, list]:
        payload = {"model": model, "input": input_text}
        success, response = self._make_request(self.EMBEDDINGS_URL, json_data=payload, api_key=api_key)
        if success:
            try:
                return True, response["data"][0]["embedding"]
            except:
                pass
        return False, []

    def validate_api_key(self, api_key: str = None) -> Tuple[bool, str]:
        if not api_key: return False, "No Key"
        
        # Simple test
        messages = [{"role": "user", "content": "Hi"}]
        success, _ = self.chat_completion(messages, "MiniMax-M2.1", api_key=api_key)
        if success: return True, "Valid"
        
        # Fallback to CN endpoint logic could be added here if needed
        return False, "Invalid"

    def list_models(self) -> Tuple[bool, list]:
        return True, [
            {"id": "MiniMax-Text-01", "name": "MiniMax Text 01 (Vision)"},
            {"id": "MiniMax-M2.1", "name": "MiniMax M2.1"},
        ]
