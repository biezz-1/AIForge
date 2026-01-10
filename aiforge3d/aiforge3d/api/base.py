from abc import ABC, abstractmethod
from typing import Tuple, Dict, Any, List, Optional

class BaseLLMClient(ABC):
    """Abstract base class for LLM providers."""
    
    @abstractmethod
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
        """Send chat completion request."""
        pass

    @abstractmethod
    def get_embedding(
        self, 
        input_text: str, 
        model: str, 
        api_key: str = None
    ) -> Tuple[bool, list]:
        """Get text embedding."""
        pass

    @abstractmethod
    def validate_api_key(self, api_key: str = None) -> Tuple[bool, str]:
        """Validate API connectivity."""
        pass
        
    @abstractmethod
    def list_models(self) -> Tuple[bool, list]:
        """List available models."""
        pass
