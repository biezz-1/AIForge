"""
WebSocket client - simplified for REST API usage.
Note: MiniMax uses REST API, so WebSocket is not needed.
This module provides compatibility stubs for the existing architecture.
"""

import threading
import time
from typing import Dict, Any, Callable, Optional
from collections import deque

from ..utils.logger import logger


class WebSocketClient:
    """Minimal WebSocket client for REST API compatibility."""

    def __init__(self):
        self._is_connected = False
        self._is_connecting = False
        self._request_data = None
        self._pending_messages = deque()
        self._send_lock = threading.Lock()

    def connect(
        self,
        request_data: Dict[str, Any],
        on_open: Optional[Callable] = None,
        on_message: Optional[Callable[[str], None]] = None,
        on_error: Optional[Callable[[str], None]] = None,
        on_close: Optional[Callable[[int, str], None]] = None
    ) -> bool:
        """
        Simulate WebSocket connection for REST API.
        In reality, this is a no-op since we use REST API.
        """
        try:
            if self._is_connecting:
                logger.warning("Connection already in progress")
                return False

            self._is_connecting = True
            self._request_data = request_data

            # Simulate connection
            def simulate_connect():
                time.sleep(0.1)  # Simulate network delay
                self._is_connected = True
                self._is_connecting = False
                if on_open:
                    on_open()

            thread = threading.Thread(target=simulate_connect)
            thread.daemon = True
            thread.start()

            return True

        except Exception as e:
            self._is_connecting = False
            logger.error(f"Failed to start connection: {str(e)}")
            if on_error:
                on_error(f"Connection failed: {str(e)}")
            return False

    def send(self, data: Dict[str, Any]) -> bool:
        """Simulate sending message."""
        with self._send_lock:
            if not self._is_connected:
                logger.warning("Not connected, queuing message")
                self._pending_messages.append(data)
                return False
            return True

    def close(self):
        """Close connection."""
        self._is_connected = False
        self._is_connecting = False
        logger.debug("Connection closed")

    def is_connected(self) -> bool:
        """Check if connected."""
        return self._is_connected

    def is_ready(self) -> bool:
        """Check if ready for new request."""
        return not self._is_connecting and not self._is_connected


def get_user_friendly_error(error_message: str) -> str:
    """Convert error to user-friendly message."""
    if "connection" in error_message.lower():
        return "Connection problems. Try again later"
    return error_message
