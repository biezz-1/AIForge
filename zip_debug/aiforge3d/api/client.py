"""
API client for AIForge 3D - MiniMax AI integration.

Handles communication with MiniMax API for chat, embeddings, and other AI services.
"""

import json
import urllib.error
import urllib.parse
import urllib.request
import time
from typing import Dict, Any, Tuple, Optional

from ..utils.json_utils import BlenderJSONEncoder
from ..utils.logger import logger


class MiniMaxAPIClient:
    """Client for MiniMax AI API communication."""

    # MiniMax API endpoints
    BASE_URL = "https://api.minimax.io"
    BASE_URL_CN = "https://api.minimaxi.com"
    USER_AGENT = "AIForge3D-Blender/1.0.0"
    
    CHAT_COMPLETION_URL = "/v1/text/chatcompletion_v2"
    EMBEDDINGS_URL = "/v1/text/embeddings"
    
    def __init__(self):
        self.timeout = 60
        self._api_key = None
        self.api_base = self.BASE_URL

    def set_api_key(self, api_key: str):
        """Set the API key for requests."""
        self._api_key = api_key

    def get_api_key(self) -> Optional[str]:
        """Get the current API key."""
        return self._api_key

    def _build_headers(self, api_key: str = None, content_type: str = "application/json") -> Dict[str, str]:
        """Build authentication headers for MiniMax API."""
        use_api_key = api_key if api_key else self._api_key
        
        return {
            'Authorization': f'Bearer {use_api_key}',
            'Content-Type': content_type,
            'User-Agent': self.USER_AGENT,
        }

    def _build_url(self, endpoint: str, params: Dict[str, str] = None) -> str:
        """Build URL with optional query parameters."""
        # Use simple string concatenation to allow switching base URL dynamically
        base = getattr(self, 'api_base', self.BASE_URL)
        url = f"{base}{endpoint}"
        if params:
            query_string = urllib.parse.urlencode(params)
            url = f"{url}?{query_string}"
        return url

    def _handle_http_error(self, error: urllib.error.HTTPError) -> Dict[str, Any]:
        """Handle HTTP error and extract error data."""
        logger.error(f"HTTP error {error.code}: {error.reason}")
        try:
            error_body = error.read().decode('utf-8')
            logger.error(f"Error response body: {error_body}")
            error_data = json.loads(error_body)
            return error_data
        except Exception as e:
            logger.debug(f"Could not parse error response: {e}")
            return {"error": f"HTTP {error.code}: {error.reason}", "detail": error_body if 'error_body' in locals() else "No body"}

    def _make_request(
        self,
        endpoint: str,
        method: str = "POST",
        json_data: Dict[str, Any] = None,
        params: Dict[str, str] = None,
        extra_headers: Dict[str, str] = None,
        expect_json: bool = True,
        api_key: str = None
    ) -> Tuple[bool, Any]:
        """Make HTTP request to MiniMax API."""
        url = self._build_url(endpoint, params)

        try:
            headers = self._build_headers(api_key=api_key)
            if extra_headers:
                headers.update(extra_headers)

            request_body = None
            if json_data:
                headers['Content-Type'] = 'application/json'
                request_body = json.dumps(json_data, cls=BlenderJSONEncoder).encode('utf-8')

            req = urllib.request.Request(url, data=request_body, headers=headers, method=method)
            logger.debug(f"Making {method} request to {url}")
            logger.debug(f"Headers: {headers}")

            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                if expect_json:
                    response_data = response.read().decode('utf-8')
                    result = json.loads(response_data)
                    logger.debug(f"API response: {result}")
                    return True, result
                else:
                    return True, response

        except urllib.error.HTTPError as e:
            error_data = self._handle_http_error(e)
            return False, error_data

        except urllib.error.URLError as e:
            logger.error(f"URL error: {e.reason} ({url})")
            return False, {"error": f"Connection error: {e.reason}"}

        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {e}")
            return False, {"error": "Invalid JSON response"}

        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return False, {"error": f"Unexpected error: {str(e)}"}

    def chat_completion(
        self,
        messages: list,
        model: str = "MiniMax-M2.1",
        temperature: float = 0.7,
        max_tokens: int = 2048,
        stream: bool = False,
        api_key: str = None
    ) -> Tuple[bool, Dict[str, Any]]:
        """
        Send chat completion request to MiniMax.
        
        Args:
            messages: List of message objects with 'role' and 'content'
            model: Model name (default: MiniMax-Text-01)
            temperature: Sampling temperature (0.0 - 1.0)
            max_tokens: Maximum tokens to generate
            stream: Whether to stream the response
            api_key: Optional API key to use for this request
            
        Returns:
            Tuple of (success, response)
        """
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_output_tokens": max_tokens,
            "stream": stream
        }
        
        success, response = self._make_request(
            self.CHAT_COMPLETION_URL, 
            json_data=payload,
            api_key=api_key
        )
        
        if not success:
            return False, response
            
        # MiniMax response structure check
        if response.get("base_resp", {}).get("status_code") != 0:
            error_msg = response.get("base_resp", {}).get("status_msg", "Unknown error")
            logger.error(f"MiniMax API error: {error_msg}")
            return False, {"error": error_msg}
            
        return True, response

    def get_embedding(self, input_text: str, model: str = "embedding-1", api_key: str = None) -> Tuple[bool, list]:
        """
        Get embedding for input text.
        
        Args:
            input_text: Text to embed
            model: Embedding model name
            api_key: Optional API key to use for this request
            
        Returns:
            Tuple of (success, embedding_vector)
        """
        payload = {
            "model": model,
            "input": input_text
        }
        
        success, response = self._make_request(
            self.EMBEDDINGS_URL, 
            json_data=payload,
            api_key=api_key
        )
        
        if not success:
            return False, []
            
        # Extract embedding from response
        try:
            data = response.get("data", [])
            if data:
                embedding = data[0].get("embedding", [])
                return True, embedding
            return False, []
        except (KeyError, IndexError) as e:
            logger.error(f"Failed to extract embedding: {e}")
            return False, []

    def list_models(self) -> Tuple[bool, list]:
        """List available MiniMax models."""
        known_models = [
            {
                "id": "MiniMax-Text-01",
                "name": "MiniMax Text 01",
                "type": "text",
                "max_tokens": 16384,
                "description": "General purpose text model"
            },
            {
                "id": "MiniMax-Text-01-Turbo",
                "name": "MiniMax Text 01 Turbo",
                "type": "text",
                "max_tokens": 8192,
                "description": "Faster text model"
            },
            {
                "id": "embedding-1",
                "name": "Embedding V1",
                "type": "embedding",
                "dimensions": 1024,
                "description": "Text embedding model"
            }
        ]
        return True, known_models

    def validate_api_key(self, api_key: str = None) -> Tuple[bool, str]:
        """
        Validate if the API key is working.
        Automatically checks both International and China endpoints.
        """
        # Use provided API key or fallback to instance API key
        use_api_key = api_key if api_key else self._api_key
        
        if not use_api_key:
            return False, "No API key provided"
        
        logger.info(f"Validating API key: {use_api_key[:10]}... against {self.api_base}")
        
        # Try a simple chat completion to validate
        # We use MiniMax-M2.1 as it is the standard for international users
        test_messages = [{"role": "user", "content": "Hello"}]
        success, response = self.chat_completion(
            test_messages, 
            model="MiniMax-M2.1",
            api_key=use_api_key
        )
        
        if success:
            logger.info("API key validation successful")
            return True, "API key is valid"
        
        # Analyze the error to decide whether to try fallback
        first_error_msg = response.get("error", "")
        if not first_error_msg:
             base_resp = response.get("base_resp", {})
             first_error_msg = base_resp.get("status_msg", "")
             
        # Known indicators that the endpoint is CORRECT but the account has issues
        # (Balance, Quota, Rate Limit, etc.)
        # In these cases, we should NOT try the other endpoint, because we found the right one.
        stop_fallback_triggers = [
            "insufficient balance",
            "balance", 
            "quota",
            "rate limit",
            "bad request"
        ]
        
        should_fallback = True
        for trigger in stop_fallback_triggers:
            if trigger in str(first_error_msg).lower():
                should_fallback = False
                logger.warning(f"Validation failed with '{first_error_msg}', but endpoint seems correct. Skipping fallback.")
                break

        # If the first attempt failed (and we are on the default Int'l endpoint), try the CN endpoint
        if should_fallback and self.api_base == self.BASE_URL:
            logger.info(f"Validation failed on {self.BASE_URL} ({first_error_msg}), trying CN endpoint {self.BASE_URL_CN}")
            
            # Temporarily switch to CN endpoint
            original_base = self.api_base
            self.api_base = self.BASE_URL_CN
            
            success_cn, response_cn = self.chat_completion(test_messages, api_key=use_api_key)
            
            if success_cn:
                logger.info(f"API key validation successful on CN endpoint")
                return True, "API key is valid (CN)"
            else:
                # If CN also failed, logical priority for error message:
                # If the first error was 'invalid api key' and second is too, then clearly invalid.
                # If first was something else (e.g. timeout) and second is invalid, maybe return first?
                # For simplicity, we usually revert to the first error if the fallback didn't succeed
                # UNLESS the second error suggests a partial success. 
                # But here, we'll just stick to the original error if fallback failed to find a valid key.
                
                self.api_base = original_base
                # We do NOT overwrite response with response_cn here, unless response_cn was somehow 'better'.
                # But typically if fallback fails, the first error (e.g. connection timeout) is what prompted fallback.
                # If fallback yields 'invalid key', it confirms the fallback endpoint isn't the right one either.
                # The most common case: User has Int'l key. 
                # 1. Int'l returns 'invalid key' (maybe) -> Fallback CN -> 'invalid key'.
                # 2. Int'l returns 'timeout' -> Fallback CN -> 'invalid key'.
                # In case 2, we probably want to see the timeout error.
                
                # However, your specific issue was:
                # 1. Int'l -> 'insufficient balance'
                # 2. Fallback -> 'invalid key'
                # We solved that with `stop_fallback_triggers`.
                
                # If we are here, `should_fallback` was True.
                # So we probably want the last error (response_cn) or the first?
                # Let's keep the current behavior (last error) for the generic fallback cases,
                # as the user might be moving from a dead endpoint to a live one.
                response = response_cn
        
        # Log the full response for debugging
        logger.error(f"API response: {response}")
        
        # Extract error message properly from MiniMax response format
        error_msg = response.get("error", "")
        if not error_msg:
            base_resp = response.get("base_resp", {})
            error_code = base_resp.get("status_code", "")
            error_msg = base_resp.get("status_msg", "Unknown error")
            if error_code:
                error_msg = f"[{error_code}] {error_msg}"
        
        logger.error(f"API key validation failed: {error_msg}")
        return False, f"API key validation failed: {error_msg}"


# Singleton instance
api_client = MiniMaxAPIClient()
