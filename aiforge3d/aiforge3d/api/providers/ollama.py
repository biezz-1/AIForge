
import json
import urllib.request
import urllib.error
import logging
from typing import Tuple, Any, Dict

from ..base import BaseLLMClient
from ...utils.json_utils import BlenderJSONEncoder

logger = logging.getLogger(__name__)

class OllamaProvider(BaseLLMClient):
    """Ollama Local API implementation."""
    
    DEFAULT_BASE_URL = "http://localhost:11434/api"
    
    def __init__(self, base_url: str = None):
        self.base_url = base_url or self.DEFAULT_BASE_URL
        self.timeout = 120 # Longer timeout for local inference
        
    def _make_request(self, endpoint: str, json_data: Dict[str, Any]) -> Tuple[bool, Any]:
        url = f"{self.base_url}{endpoint}"
        
        try:
            data = json.dumps(json_data, cls=BlenderJSONEncoder).encode('utf-8')
            req = urllib.request.Request(url, data=data, method="POST")
            req.add_header('Content-Type', 'application/json')
            
            response = urllib.request.urlopen(req, timeout=self.timeout)
            
            if json_data.get("stream"):
                return True, response
                
            with response:
                return True, json.loads(response.read().decode('utf-8'))
                
        except Exception as e:
            logger.error(f"Ollama Request Failure: {e}")
            return False, {"error": str(e)}

    def chat_completion(
        self,
        messages: list,
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        stream: bool = False,
        api_key: str = None, # Unused for Ollama usually
        tools: list = None,
        image_data: str = None
    ) -> Tuple[bool, Any]:
        
        # Ollama /api/chat endpoint
        payload = {
            "model": model,
            "messages": messages,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            },
            "stream": stream
        }
        
        # Ollama supports images inside messages similar to OpenAI now,
        # need to ensure 'messages' passed here are compatible or converted.
        # Base 'messages' format (OpenAI-like) is widely supported by Ollama.
        
        if image_data:
            # Extract base64 from data URI if present
            img_b64 = image_data
            if "," in image_data:
                img_b64 = image_data.split(",", 1)[1]
            
            # Inject into last user message
            new_messages = []
            for i, msg in enumerate(messages):
                if i == len(messages) - 1 and msg['role'] == 'user':
                    # Create new message dict to avoid mutating original
                    new_msg = msg.copy()
                    new_msg["images"] = [img_b64]
                    new_messages.append(new_msg)
                else:
                    new_messages.append(msg)
            payload["messages"] = new_messages
        else:
             payload["messages"] = messages
        
        if tools:
            # Ollama tool support is evolving, but basic structure exists
            payload["tools"] = tools
            
        return self._make_request("/chat", payload)

    def get_embedding(self, input_text: str, model: str, api_key: str = None) -> Tuple[bool, list]:
        payload = {"model": model, "prompt": input_text}
        success, response = self._make_request("/embeddings", payload)
        if success:
            try:
                return True, response["embedding"]
            except:
                pass
        return False, []

    def validate_api_key(self, api_key: str = None) -> Tuple[bool, str]:
        # Just check connection to tags endpoint
        try:
            urllib.request.urlopen(f"{self.base_url}/tags", timeout=5)
            return True, "Connected to Ollama"
        except:
            return False, "Could not connect to Ollama"

    def list_models(self) -> Tuple[bool, list]:
        try:
            with urllib.request.urlopen(f"{self.base_url}/tags", timeout=5) as response:
                data = json.loads(response.read().decode('utf-8'))
                models = []
                for m in data.get("models", []):
                    models.append({
                        "id": m["name"],
                        "name": m["name"]
                    })
                return True, models
        except:
            return False, []
