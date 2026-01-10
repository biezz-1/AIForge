"""
WebSocket transport layer for LLM communication
"""

import json 
import threading 
import time 
from typing import Dict ,Any ,Callable ,Optional 
from collections import deque 

from ..external .websocket import WebSocketApp 
from ..utils .json_utils import BlenderJSONEncoder 
from ..utils .logger import logger 


SEND_RETRY_ATTEMPTS =3 
SEND_RETRY_DELAY =0.5 
RECONNECT_DELAY =2 

def _is_websocket_connection_error (error_message :str )->bool :
    error_lower =error_message .lower ()

    websocket_error_patterns =[
    'websocket','connection refused','connection failed','connection closed',
    'connection timeout','connection reset','connection aborted','connection error',
    'network unreachable','network error','timeout','timed out','unreachable',
    'refused','reset by peer','broken pipe','no route to host','host unreachable',
    'socket','ssl','certificate','handshake','protocol error','ping/pong timed out',
    'remote host was lost','host was lost','connection lost','lost connection'
    ]

    return any (pattern in error_lower for pattern in websocket_error_patterns )


def get_user_friendly_error (error_message :str )->str :
    if _is_websocket_connection_error (error_message ):
        return "Connection problems. Try again later"
    return error_message 


class WebSocketClient :
    """Low-level WebSocket connection manager with retry logic"""

    WEBSOCKET_URL ="wss://vibe4d.ai/v1/chat"

    def __init__ (self ):
        self ._ws =None 
        self ._is_connected =False 
        self ._is_connecting =False 
        self ._request_data =None 
        self ._pending_messages :deque =deque ()
        self ._send_lock =threading .Lock ()
        self ._reconnecting =False 
        self ._error_already_fired =False 

        self ._on_open_callback =None 
        self ._on_message_callback =None 
        self ._on_error_callback =None 
        self ._on_close_callback =None 

    def connect (
    self ,
    request_data :Dict [str ,Any ],
    on_open :Optional [Callable ]=None ,
    on_message :Optional [Callable [[str ],None ]]=None ,
    on_error :Optional [Callable [[str ],None ]]=None ,
    on_close :Optional [Callable [[int ,str ],None ]]=None 
    )->bool :
        try :
            if self ._is_connecting :
                logger .warning ("WebSocket connection already in progress")
                return False 

            if self ._ws is not None :
                try :
                    self ._ws .close ()
                except Exception as e :
                    logger .debug (f"Error closing previous connection: {e}")
                finally :
                    self ._reset_state ()

            self ._is_connecting =True 
            self ._request_data =request_data 
            self ._error_already_fired =False 

            self ._on_open_callback =on_open 
            self ._on_message_callback =on_message 
            self ._on_error_callback =on_error 
            self ._on_close_callback =on_close 

            self ._ws =WebSocketApp (
            self .WEBSOCKET_URL ,
            on_open =self ._handle_open ,
            on_message =self ._handle_message ,
            on_error =self ._handle_error ,
            on_close =self ._handle_close 
            )

            ws_thread =threading .Thread (target =self ._ws .run_forever )
            ws_thread .daemon =True 
            ws_thread .start ()

            return True 

        except Exception as e :
            self ._is_connecting =False 
            logger .error (f"Failed to start WebSocket connection: {str(e)}")
            if self ._on_error_callback :
                self ._on_error_callback (get_user_friendly_error (f"Connection failed: {str(e)}"))
            return False 

    def send (self ,data :Dict [str ,Any ])->bool :
        with self ._send_lock :
            return self ._send_with_retry (data )

    def _send_with_retry (self ,data :Dict [str ,Any ])->bool :
        for attempt in range (SEND_RETRY_ATTEMPTS ):
            if self ._try_send (data ):
                return True 

            if attempt <SEND_RETRY_ATTEMPTS -1 :
                logger .warning (f"Send failed, retrying ({attempt + 1}/{SEND_RETRY_ATTEMPTS})...")
                time .sleep (SEND_RETRY_DELAY )

                if not self .is_connected ()and self ._try_reconnect ():
                    continue 

        logger .error ("All send attempts failed, queueing message for later")
        self ._pending_messages .append (data )
        return False 

    def _try_send (self ,data :Dict [str ,Any ])->bool :
        try :
            if not self .is_connected ():
                return False 

            message =json .dumps (data ,cls =BlenderJSONEncoder )
            self ._ws .send (message )
            logger .debug (f"Sent message: {message}")
            return True 

        except Exception as e :
            logger .error (f"Failed to send message: {str(e)}")
            if "Connection is already closed"in str (e )or "'NoneType' object has no attribute"in str (e ):
                self ._is_connected =False 
            return False 

    def _try_reconnect (self )->bool :
        if self ._reconnecting :
            return False 

        self ._reconnecting =True 
        try :
            logger .info ("Attempting to reconnect WebSocket...")

            if self ._ws :
                try :
                    self ._ws .close ()
                except Exception :
                    pass 

            time .sleep (RECONNECT_DELAY )

            self ._ws =WebSocketApp (
            self .WEBSOCKET_URL ,
            on_open =self ._handle_reconnect_open ,
            on_message =self ._handle_message ,
            on_error =self ._handle_error ,
            on_close =self ._handle_close 
            )

            ws_thread =threading .Thread (target =self ._ws .run_forever )
            ws_thread .daemon =True 
            ws_thread .start ()

            timeout =5 
            start =time .time ()
            while not self ._is_connected and time .time ()-start <timeout :
                time .sleep (0.1 )

            return self ._is_connected 

        except Exception as e :
            logger .error (f"Reconnection failed: {str(e)}")
            return False 
        finally :
            self ._reconnecting =False 

    def _handle_reconnect_open (self ,ws ):
        self ._is_connected =True 
        self ._is_connecting =False 
        logger .info ("WebSocket reconnected successfully")
        self ._flush_pending_messages ()

    def _flush_pending_messages (self ):
        while self ._pending_messages :
            data =self ._pending_messages .popleft ()
            if not self ._try_send (data ):
                self ._pending_messages .appendleft (data )
                break 
            logger .info (f"Sent queued message: call_id={data.get('call_id', 'unknown')}")

    def close (self ):
        if self ._ws :
            try :
                self ._ws .close ()
            except Exception as e :
                logger .debug (f"Error during manual close: {e}")
            finally :
                self ._reset_state ()

    def is_connected (self )->bool :
        if not self ._ws :
            return False 
        if not hasattr (self ._ws ,'sock'):
            return False 
        if not self ._ws .sock or not hasattr (self ._ws .sock ,'sock'):
            return False 
        if not self ._is_connected :
            return False 
        return True 

    def is_ready (self )->bool :
        return not self ._is_connecting and not self ._is_connected 

    def _handle_open (self ,ws ):
        self ._is_connected =True 
        self ._is_connecting =False 

        try :
            message =json .dumps (self ._request_data ,cls =BlenderJSONEncoder )
            ws .send (message )
            logger .debug (f"Sent initial request: {message}")

            if self ._on_open_callback :
                self ._on_open_callback ()

        except Exception as e :
            logger .error (f"Failed to send initial request: {str(e)}")
            self ._is_connected =False 
            if self ._on_error_callback :
                self ._on_error_callback (get_user_friendly_error (f"Failed to send request: {str(e)}"))

    def _handle_message (self ,ws ,message ):
        if self ._on_message_callback :
            self ._on_message_callback (message )

    def _handle_error (self ,ws ,error ):
        error_msg =str (error )
        error_lower =error_msg .lower ()

        recoverable_errors =['ping/pong','remote host was lost','connection lost','host was lost']
        is_recoverable =any (pattern in error_lower for pattern in recoverable_errors )

        if is_recoverable :
            logger .warning (f"WebSocket connection issue ({error_msg}), will attempt reconnect on next send")
            self ._is_connected =False 
            return 

        logger .error (f"WebSocket error: {error_msg}")

        self ._is_connected =False 
        self ._is_connecting =False 

        if self ._on_error_callback and not self ._error_already_fired :
            self ._error_already_fired =True 
            self ._on_error_callback (get_user_friendly_error (error_msg ))

    def _handle_close (self ,ws ,close_status_code ,close_msg ):
        was_connected =self ._is_connected 
        self ._is_connected =False 
        self ._is_connecting =False 

        if close_status_code ==1006 and self ._pending_messages :
            logger .info ("Connection closed abnormally with pending messages, will retry on next operation")
            return 

        if close_status_code ==1006 :
            self ._reset_state ()

        if self ._on_close_callback and was_connected :
            self ._on_close_callback (close_status_code ,close_msg or "")

    def _reset_state (self ):
        self ._ws =None 
        self ._is_connected =False 
        self ._is_connecting =False 

