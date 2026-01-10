
import json
import urllib.request
import urllib.error
import ssl
import logging
from typing import Tuple, Any, Dict

from ..base import BaseLLMClient
from ...utils.json_utils import BlenderJSONEncoder

logger = logging.getLogger(__name__)

class OpenAIProvider(BaseLLMClient):
    """OpenAI API implementation (also supports compatible APIs like DeepSeek, etc)."""
    
    DEFAULT_BASE_URL = "https://api.openai.com/v1"
    
    def __init__(self, base_url: str = None):
        self.base_url = base_url or self.DEFAULT_BASE_URL
        self.timeout = 60
        
    def _make_request(self, endpoint: str, json_data: Dict[str, Any], api_key: str) -> Tuple[bool, Any]:
        url = f"{self.base_url}{endpoint}"
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        
        try:
            data = json.dumps(json_data, cls=BlenderJSONEncoder).encode('utf-8')
            req = urllib.request.Request(url, data=data, headers=headers)
            
            # Using same SSL bypass as MiniMax for consistency in Blender's environment
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            
            response = urllib.request.urlopen(req, context=ctx, timeout=self.timeout)
            
            if json_data.get("stream"):
                return True, response
                
            with response:
                return True, json.loads(response.read().decode('utf-8'))
                
        except Exception as e:
            logger.error(f"OpenAI Request Failure: {e}")
            if hasattr(e, 'read'):
                try:
                    err_body = e.read().decode('utf-8')
                    logger.error(f"Error Body: {err_body}")
                    return False, json.loads(err_body)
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
        
        # Standard OpenAI Chat Payload
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": stream
        }
        
        if image_data:
             # Inject image into the last user message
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
            payload["messages"] = new_messages
        
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"
            
        return self._make_request("/chat/completions", payload, api_key)

    def get_embedding(self, input_text: str, model: str, api_key: str = None) -> Tuple[bool, list]:
        payload = {"model": model, "input": input_text}
        success, response = self._make_request("/embeddings", payload, api_key)
        if success:
            try:
                return True, response["data"][0]["embedding"]
            except:
                pass
        return False, []
        
    def validate_api_key(self, api_key: str = None) -> Tuple[bool, str]:
        if not api_key: return False, "No Key"
        # Cheap model for validation
        success, _ = self.chat_completion(
            [{"role": "user", "content": "hi"}], 
            "gpt-3.5-turbo", 
            max_tokens=5, 
            api_key=api_key
        )
        return (True, "Valid") if success else (False, "Invalid Key or Connection Failed")

    def list_models(self) -> Tuple[bool, list]:
        # Return common OpenAI models
        return True, [
            {"id": "gpt-4o", "name": "GPT-4o"},
            {"id": "gpt-4-turbo", "name": "GPT-4 Turbo"},
            {"id": "gpt-3.5-turbo", "name": "GPT-3.5 Turbo"},
        ]
