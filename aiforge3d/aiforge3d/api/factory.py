
from typing import Optional
from .base import BaseLLMClient
from .providers.minimax import MiniMaxProvider
from .providers.openai import OpenAIProvider
from .providers.google import GoogleProvider
from .providers.ollama import OllamaProvider

class ProviderFactory:
    """Factory for creating LLM providers."""
    
    @staticmethod
    def get_provider(provider_id: str, context=None) -> BaseLLMClient:
        """
        Get API provider instance.
        
        Args:
            provider_id: 'MINIMAX', 'OPENAI', 'GOOGLE', 'OLLAMA'
            context: Blender context (optional, to read custom urls)
        """
        if provider_id == 'OPENAI':
            base_url = None
            if context:
                base_url = getattr(context.window_manager, 'vibe4d_openai_base_url', "")
            return OpenAIProvider(base_url=base_url if base_url else None)
            
        elif provider_id == 'GOOGLE':
            return GoogleProvider()
            
        elif provider_id == 'OLLAMA':
            base_url = None
            if context:
                base_url = getattr(context.window_manager, 'vibe4d_ollama_base_url', "")
            return OllamaProvider(base_url=base_url if base_url else None)
            
        else: # Default or MINIMAX
            return MiniMaxProvider()
