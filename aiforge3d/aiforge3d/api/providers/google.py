
import json
import urllib.request
import urllib.error
import ssl
import logging
from typing import Tuple, Any, Dict

from ..base import BaseLLMClient
from ...utils.json_utils import BlenderJSONEncoder

logger = logging.getLogger(__name__)

class GoogleProvider(BaseLLMClient):
    """Google Gemini API implementation."""
    
    BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
    
    def __init__(self):
        self.timeout = 60
        
    def _make_request(self, endpoint: str, json_data: Dict[str, Any], api_key: str) -> Tuple[bool, Any]:
        # Key is passed in query param for Google
        url = f"{self.BASE_URL}{endpoint}?key={api_key}"
        
        headers = {"Content-Type": "application/json"}
        
        try:
            data = json.dumps(json_data, cls=BlenderJSONEncoder).encode('utf-8')
            req = urllib.request.Request(url, data=data, headers=headers)
            
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            
            response = urllib.request.urlopen(req, context=ctx, timeout=self.timeout)
            
            # Google streaming is different (server-sent events), needs specific handling if stream=True
            # For now, we return response object if stream=True similar to others, 
            # but ChatClient might need adapter for Google's stream format.
            # Google REST API returns a list of JSON objects wrapped in brackets for stream.
            
            if json_data.get("stream"):
                 # Note: Standard urllib handling of Google Stream acts differently than SSE.
                 # Usually standard HTTP stream reading logic applies.
                return True, response
                
            with response:
                return True, json.loads(response.read().decode('utf-8'))
                
        except Exception as e:
            logger.error(f"Google Request Failure: {e}")
            return False, {"error": str(e)}

    def _convert_messages_to_gemini(self, messages: list) -> list:
        """Convert standard OpenAI/MiniMax format to Gemini Content format."""
        gemini_contents = []
        for msg in messages:
            role = "user" if msg['role'] == "user" else "model"
            if msg['role'] == "system":
                # Gemini often handles system instructions separately or as first user msg
                # We'll just prepend to user or treat as user for simplicity in this MVP
                role = "user"
                
            parts = []
            content = msg.get('content')
            
            if isinstance(content, str):
                parts.append({"text": content})
            elif isinstance(content, list):
                # Handle OpenAI-style multimodal content list
                for item in content:
                    if item.get("type") == "text":
                        parts.append({"text": item.get("text")})
                    elif item.get("type") == "image_url":
                        # Convert OpenAI base64 url to Gemini inline data
                        # Data URI: data:image/jpeg;base64,....
                        url = item["image_url"]["url"]
                        if "base64," in url:
                            mime_type = url.split(";")[0].split(":")[1]
                            b64_data = url.split("base64,")[1]
                            parts.append({
                                "inline_data": {
                                    "mime_type": mime_type,
                                    "data": b64_data
                                }
                            })
                            
            gemini_contents.append({
                "role": role,
                "parts": parts
            })
        return gemini_contents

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
        
        # Endpoint construction
        method = "streamGenerateContent" if stream else "generateContent"
        endpoint = f"/models/{model}:{method}"
        
        if image_data:
             # Inject image into the last user message for conversion
            new_messages = []
            for i, msg in enumerate(messages):
                if i == len(messages) - 1 and msg['role'] == 'user':
                    content_text = msg.get('content', '')
                    if isinstance(content_text, list):
                        new_content = content_text
                    else:
                        new_content = [
                            {"type": "image_url", "image_url": {"url": image_data}},
                            {"type": "text", "text": content_text}
                        ]
                    new_messages.append({"role": "user", "content": new_content})
                else:
                    new_messages.append(msg)
            messages = new_messages
        
        contents = self._convert_messages_to_gemini(messages)
        
        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_tokens
            }
        }
        
        # TODO: Add tool support mapping for Gemini
        
        return self._make_request(endpoint, payload, api_key)

    def get_embedding(self, input_text: str, model: str, api_key: str = None) -> Tuple[bool, list]:
        endpoint = f"/models/{model}:embedContent"
        payload = {
            "content": {"parts": [{"text": input_text}]}
        }
        success, response = self._make_request(endpoint, payload, api_key)
        if success:
            try:
                return True, response["embedding"]["values"]
            except:
                pass
        return False, []

    def validate_api_key(self, api_key: str = None) -> Tuple[bool, str]:
        if not api_key: return False, "No Key"
        # List models is a good cheap check
        try:
            # Need strict URL construction for GET
            url = f"{self.BASE_URL}/models?key={api_key}"
            req = urllib.request.Request(url)
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            urllib.request.urlopen(req, context=ctx, timeout=10)
            return True, "Valid"
        except:
            return False, "Invalid Key or Connection Failed"

    def list_models(self) -> Tuple[bool, list]:
        return True, [
            {"id": "gemini-1.5-pro", "name": "Gemini 1.5 Pro"},
            {"id": "gemini-1.5-flash", "name": "Gemini 1.5 Flash"},
        ]
