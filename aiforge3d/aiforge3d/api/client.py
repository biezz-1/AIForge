"""
API client for AIForge 3D - MiniMax AI integration.

Handles communication with MiniMax API for chat, embeddings, and other AI services.
"""


import logging
from typing import Dict, Any, Tuple, Optional, List
import bpy

from .base import BaseLLMClient
from .factory import ProviderFactory
import json

logger = logging.getLogger(__name__)

class StreamParser:
    """Normalizes streaming responses from different providers."""
    
    @staticmethod
    def parse_sse(response_stream) -> Any:
        # Generic SSE parser (OpenAI, MiniMax)
        for line in response_stream:
            line = line.decode('utf-8').strip()
            if not line or not line.startswith("data:"):
                continue
            data_str = line[5:].strip()
            if data_str == "[DONE]":
                break
            try:
                yield json.loads(data_str)
            except json.JSONDecodeError:
                pass

    @staticmethod
    def parse_json_lines(response_stream) -> Any:
        # Ollama style (one JSON per line)
        for line in response_stream:
            line = line.decode('utf-8').strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                pass

    @staticmethod
    def normalize_chunk(chunk: Dict, provider_id: str) -> Dict:
        """Normalize chunk to standard format: {content, tool_calls, finish_reason, usage}"""
        normalized = {
            "content": "",
            "tool_calls": [],
            "finish_reason": None,
            "usage": None,
            "id": "",
            "model": ""
        }
        
        if provider_id in ['MINIMAX', 'OPENAI']:
            normalized["id"] = chunk.get("id", "")
            normalized["model"] = chunk.get("model", "")
            if chunk.get("usage"):
                normalized["usage"] = chunk.get("usage")
                
            choices = chunk.get("choices", [])
            if choices:
                delta = choices[0].get("delta", {})
                normalized["content"] = delta.get("content") or ""
                normalized["tool_calls"] = delta.get("tool_calls", [])
                normalized["finish_reason"] = choices[0].get("finish_reason")
                
        elif provider_id == 'OLLAMA':
            normalized["model"] = chunk.get("model", "")
            normalized["content"] = chunk.get("message", {}).get("content", "")
            if chunk.get("done"):
                normalized["finish_reason"] = "stop"
                normalized["usage"] = {
                    "total_tokens": chunk.get("eval_count", 0) + chunk.get("prompt_eval_count", 0)
                }
                
        elif provider_id == 'GOOGLE':
            # Gemini "candidates": [{"content": {"parts": [{"text": "..."}]}}]
            # Note: Gemini REST stream often returns a JSON array structure, needing manual parsing 
            # if not using their SDK. Assuming line-delimited or simple JSON for now if standard REST.
            # If using 'streamGenerateContent', it returns a JSON array.
            # We might need a smarter parser for Gemini if it's strictly a JSON array buffer.
            # For now, simplistic handling assuming per-line or similar structure.
            candidates = chunk.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                if parts and "text" in parts[0]:
                    normalized["content"] = parts[0]["text"]
                normalized["finish_reason"] = candidates[0].get("finishReason")
            if chunk.get("usageMetadata"):
                normalized["usage"] = chunk.get("usageMetadata")

        return normalized

    @staticmethod
    def create_generator(response, provider_id):
        parser = StreamParser.parse_sse if provider_id in ['MINIMAX', 'OPENAI'] else StreamParser.parse_json_lines
        
        # Gemini special case check (starts with '[')?
        # For simplicity, default to JSON lines for others
        
        for raw_chunk in parser(response):
            yield StreamParser.normalize_chunk(raw_chunk, provider_id)


class APIClientFacade:
    """
    Facade for interacting with different LLM providers.
    Dynamically routes requests to the active provider.
    """
    
    def __init__(self):
        self._active_provider: Optional[BaseLLMClient] = None
        self._cached_provider_id = None
        self._manual_api_key = None # For legacy set_api_key support

    def _get_provider(self, context=None) -> BaseLLMClient:
        """Get or initialize the current provider."""
        # Check current provider setting
        current_id = 'MINIMAX'
        
        # If context is available, read from properties
        if hasattr(bpy.context, 'window_manager') and hasattr(bpy.context.window_manager, 'vibe4d_provider'):
            current_id = bpy.context.window_manager.vibe4d_provider
        
        # Re-initialize if provider changed or not set
        if self._active_provider is None or self._cached_provider_id != current_id:
            logger.info(f"Switching API Provider to {current_id}")
            self._active_provider = ProviderFactory.get_provider(current_id, bpy.context if hasattr(bpy, 'context') else None)
            self._cached_provider_id = current_id
            
        return self._active_provider

    def set_api_key(self, api_key: str):
        """Set API key manually (Legacy support)."""
        self._manual_api_key = api_key

    def get_api_key(self) -> Optional[str]:
        """Get relevant API key for current provider from Blender context."""
        provider_id = self._cached_provider_id or 'MINIMAX'
        wm = getattr(bpy.context, 'window_manager', None)
        
        if not wm:
            return self._manual_api_key
            
        if provider_id == 'OPENAI':
            return getattr(wm, 'vibe4d_openai_key', '')
        elif provider_id == 'GOOGLE':
            return getattr(wm, 'vibe4d_google_key', '')
        elif provider_id == 'OLLAMA':
            return "ollama" # No key needed usually
        else:
            return getattr(wm, 'vibe4d_api_key', self._manual_api_key)

    def chat_completion(
        self,
        messages: list,
        model: str = None, # If None, provider/client defaults might be used
        temperature: float = 0.7,
        max_tokens: int = 4096,
        stream: bool = False,
        api_key: str = None,
        tools: list = None,
        bot_setting: list = None,
        image_data: str = None
    ) -> Tuple[bool, Any]:
        
        provider = self._get_provider()
        
        # Resolve API Key
        key_to_use = api_key or self.get_api_key()
        
        # Resolve Model (Client defaulting logic if not passed)
        if not model or 'MiniMax' in str(model):
            # Fallback for switching providers while "MiniMax-M2.1" is still selected/default
            if self._cached_provider_id == 'OPENAI':
                model = 'gpt-3.5-turbo'
            elif self._cached_provider_id == 'GOOGLE':
                model = 'gemini-pro'
            elif self._cached_provider_id == 'OLLAMA':
                model = 'llama3'
            elif not model:
                model = 'gemini-pro' # Default for MiniMax (Wait, logic in provided code sets this to MiniMax-M2.1 usually)
                model = 'MiniMax-M2.1' 
            
        if image_data:
            logger.info(f"APIClientFacade: Preparing request with image data (length: {len(image_data)})")
        
        result = provider.chat_completion(
            messages=messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=stream,
            api_key=key_to_use,
            tools=tools,
            image_data=image_data
        )
        
        if stream and result[0]:
            # Wrap response in standard generator
            return True, StreamParser.create_generator(result[1], self._cached_provider_id or 'MINIMAX')
            
        return result

    def get_embedding(self, input_text: str, model: str = "embedding-1", api_key: str = None) -> Tuple[bool, list]:
        provider = self._get_provider()
        key_to_use = api_key or self.get_api_key()
        return provider.get_embedding(input_text, model, key_to_use)

    def validate_api_key(self, api_key: str = None) -> Tuple[bool, str]:
        provider = self._get_provider()
        key_to_use = api_key or self.get_api_key()
        return provider.validate_api_key(key_to_use)

    def list_models(self) -> Tuple[bool, list]:
        provider = self._get_provider()
        return provider.list_models()

# Singleton instance
api_client = APIClientFacade()

