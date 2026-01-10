"""
API client for Vibe4D addon.

Handles communication with Emalak AI API.
"""

import json 
import urllib .error 
import urllib .parse 
import urllib .request 
from typing import Dict ,Any ,Tuple 

from ..utils .json_utils import BlenderJSONEncoder 
from ..utils .logger import logger 


class APIClient :
    """Client for Emalak AI API communication."""

    BASE_URL ="https://api.vibe4d.ai"
    USER_AGENT ="Vibe4D-Blender-Addon/0.3.0"


    SUCCESS_TYPE =2 
    SUCCESS_CODE =0 
    MAINTENANCE_TYPE =0 
    MAINTENANCE_CODE =6 


    ERROR_CODES ={
    0 :"CLIENT_ERROR",
    6 :"MAINTENANCE_MODE",
    101 :"INVALID_REQUEST",
    102 :"INTERNAL_SERVER_ERROR",
    103 :"AUTHORIZATION_FAILED",
    106 :"NOT_FOUND",
    109 :"TOO_MANY_REQUESTS",
    110 :"ALREADY_EXISTS",
    111 :"YOU_ARE_BEING_RATE_LIMITED",
    112 :"OUTDATED_CLIENT",
    1404 :"WRONG_PATH"
    }

    def __init__ (self ):
        self .timeout =60 

    def _build_url (self ,endpoint :str ,params :Dict [str ,str ]=None )->str :
        """Build URL with optional query parameters."""
        url =f"{self.BASE_URL}{endpoint}"
        if params :
            query_string =urllib .parse .urlencode (params )
            url =f"{url}?{query_string}"
        return url 

    def _build_auth_params (self ,user_id :str ,token :str )->Dict [str ,str ]:
        """Build authentication parameters dictionary."""
        return {
        "user":user_id .strip (),
        "token":token .strip ()
        }

    def _check_api_result (self ,response :Dict [str ,Any ])->Tuple [bool ,str ]:
        """Check API response result and return success status and error message."""
        result =response .get ("result",{})

        if result .get ("type")==self .SUCCESS_TYPE and result .get ("code")==self .SUCCESS_CODE :
            return True ,""

        error_code =result .get ("code",0 )
        error_name =self .ERROR_CODES .get (error_code ,"UNKNOWN_ERROR")
        error_msg =result .get ("message","Unknown error")

        return False ,f"{error_name}: {error_msg}"

    def _handle_http_error (self ,error :urllib .error .HTTPError )->Dict [str ,Any ]:
        """Handle HTTP error and extract error data."""
        logger .error (f"HTTP error {error.code}: {error.reason}")
        try :
            error_data =json .loads (error .read ().decode ('utf-8'))
            return error_data 
        except Exception as e :
            logger .debug (f"Could not parse error response: {e}")
            return {"error":f"HTTP {error.code}: {error.reason}"}

    def _make_request (
    self ,
    endpoint :str ,
    method :str ="POST",
    json_data :Dict [str ,Any ]=None ,
    params :Dict [str ,str ]=None ,
    extra_headers :Dict [str ,str ]=None ,
    binary_data :bytes =None ,
    expect_json :bool =True ,
    check_result :bool =True 
    )->Tuple [bool ,Any ]:
        """Make HTTP request to API.
        
        Args:
            check_result: If True, validates API result status and returns error on failure
        """
        url =self ._build_url (endpoint ,params )

        try :

            headers ={'User-Agent':self .USER_AGENT }
            if extra_headers :
                headers .update (extra_headers )


            request_body =None 
            if binary_data :
                request_body =binary_data 
            elif json_data :
                headers ['Content-Type']='application/json'
                request_body =json .dumps (json_data ,cls =BlenderJSONEncoder ).encode ('utf-8')


            req =urllib .request .Request (url ,data =request_body ,headers =headers ,method =method )
            logger .debug (f"Making {method} request to {url}")

            with urllib .request .urlopen (req ,timeout =self .timeout )as response :
                if expect_json :
                    response_data =response .read ().decode ('utf-8')
                    result =json .loads (response_data )
                    logger .debug (f"API response: {result}")


                    if check_result :
                        is_success ,error_msg =self ._check_api_result (result )
                        if not is_success :
                            logger .warning (f"API error: {error_msg}")
                            return False ,{"error":error_msg }

                    return True ,result 
                else :

                    return True ,response 

        except urllib .error .HTTPError as e :
            error_data =self ._handle_http_error (e )
            return False ,error_data 

        except urllib .error .URLError as e :
            logger .error (f"URL error: {e.reason}")
            return False ,{"error":f"Connection error: {e.reason}"}

        except json .JSONDecodeError as e :
            logger .error (f"JSON decode error: {e}")
            return False ,{"error":"Invalid JSON response"}

        except Exception as e :
            logger .error (f"Unexpected error: {e}")
            return False ,{"error":f"Unexpected error: {str(e)}"}

    def verify_license (self ,license_key :str )->Tuple [bool ,Dict [str ,Any ]]:
        if not license_key .strip ():
            return False ,{"error":"License key cannot be empty"}

        json_data ={"license_key":license_key .strip ()}
        success ,response =self ._make_request ("/v1/license/verify",json_data =json_data )

        if not success :
            return False ,response 

        data =response .get ("data",{})
        if not data .get ("valid",False ):
            error_msg =data .get ("error_message","License verification failed")
            logger .warning (f"License invalid: {error_msg}")
            return False ,{"error":error_msg }

        logger .info ("License verified successfully")
        return True ,data 

    def validate_user_token (self ,user_id :str ,token :str )->Tuple [bool ,str ]:
        if not user_id .strip ()or not token .strip ():
            logger .warning ("Missing user_id or token for validation")
            return False ,"auth"

        params ={"id":user_id .strip (),"token":token .strip ()}
        success ,response =self ._make_request ("/api/validateUserToken",method ="GET",params =params ,check_result =False )

        if not success :
            error_msg =response .get ('error','Unknown error')
            logger .warning (f"Token validation request failed (network error): {error_msg}")
            return False ,"network"

        result =response .get ("result",{})

        if (result .get ("type")==self .MAINTENANCE_TYPE and 
        result .get ("code")==self .MAINTENANCE_CODE and 
        result .get ("message")=="maintenance"):
            logger .warning ("API is in maintenance mode - keeping saved credentials")
            return False ,"network"

        if result .get ("type")==self .SUCCESS_TYPE and result .get ("code")==self .SUCCESS_CODE :
            return True ,""

        error_code =result .get ("code",0 )
        error_name =self .ERROR_CODES .get (error_code ,"UNKNOWN_ERROR")
        error_msg =result .get ("message","Token validation failed")
        logger .warning (f"Token validation failed - {error_code} ({error_name}): {error_msg}")
        return False ,"auth"

    def get_usage_info (self ,user_id :str ,token :str )->Tuple [bool ,Dict [str ,Any ]]:
        """Get usage information for authenticated user."""
        if not user_id .strip ()or not token .strip ():
            logger .warning ("Missing user_id or token for usage request")
            return False ,{"error":"Missing authentication credentials"}

        params =self ._build_auth_params (user_id ,token )
        success ,response =self ._make_request ("/v1/usage",method ="GET",params =params )

        if not success :
            return False ,response 

        return True ,response .get ("data",{})

    def upload_image (self ,chat_id :str ,image_data :bytes ,source_type :str ,user_id :str ,token :str )->Tuple [bool ,str ]:
        """Upload image to gateway and get image_id."""
        if not chat_id or not image_data or not user_id or not token :
            logger .warning ("Missing parameters for image upload")
            return False ,""

        params =self ._build_auth_params (user_id ,token )
        extra_headers ={
        'Content-Type':'image/png',
        'X-Image-Source':source_type 
        }

        logger .debug (f"Uploading image to chat {chat_id}, source: {source_type}, size: {len(image_data)} bytes")

        success ,response =self ._make_request (
        f"/api/images/{chat_id}/upload",
        method ="POST",
        params =params ,
        extra_headers =extra_headers ,
        binary_data =image_data 
        )

        if not success :
            logger .error (f"Failed to upload image: {response.get('error', 'Unknown error')}")
            return False ,""

        image_id =response .get ('data',{}).get ('image_id','')
        logger .debug (f"Successfully uploaded image: {image_id}")
        return True ,image_id 

    def download_image (self ,chat_id :str ,image_id :str ,user_id :str ,token :str )->Tuple [bool ,bytes ]:
        """Download image from gateway with authentication."""
        if not chat_id or not image_id or not user_id or not token :
            logger .warning ("Missing parameters for image download")
            return False ,b""

        params =self ._build_auth_params (user_id ,token )
        logger .debug (f"Downloading image: {chat_id}/{image_id}")

        success ,response =self ._make_request (
        f"/api/images/{chat_id}/{image_id}",
        method ="GET",
        params =params ,
        expect_json =False 
        )

        if not success :
            logger .error (f"Failed to download image: {response.get('error', 'Unknown error')}")
            return False ,b""

        try :
            content_type =response .headers .get ('Content-Type','')


            if 'application/json'in content_type :
                response_data =response .read ().decode ('utf-8')
                try :
                    error_data =json .loads (response_data )
                    error_msg =error_data .get ('result',{}).get ('message','Unknown error')
                    logger .error (f"Server returned JSON error: {error_msg}")
                except Exception as e :
                    logger .error (f"Server returned unexpected JSON response: {e}")
                return False ,b""


            if 'image/'not in content_type :
                logger .error (f"Unexpected content type: {content_type}")
                return False ,b""


            image_data =response .read ()

            if len (image_data )<8 :
                logger .error (f"Image data too small: {len(image_data)} bytes")
                return False ,b""

            png_signature =b'\x89PNG\r\n\x1a\n'
            if not image_data .startswith (png_signature ):
                logger .error (f"Downloaded data is not a valid PNG image (first bytes: {image_data[:20].hex()})")
                return False ,b""

            logger .debug (f"Downloaded valid PNG image: {len(image_data)} bytes")
            return True ,image_data 

        except Exception as e :
            logger .error (f"Error processing downloaded image: {str(e)}")
            return False ,b""

    def list_chats (self ,user_id :str ,token :str )->Tuple [bool ,list ]:
        if not user_id .strip ()or not token .strip ():
            logger .warning ("list_chats: missing user_id or token")
            return False ,[]

        params =self ._build_auth_params (user_id ,token )
        success ,response =self ._make_request ("/api/chats",method ="GET",params =params )

        if not success :
            logger .error (f"Failed to list chats: {response.get('error', 'Unknown error')}")
            return False ,[]

        data =response .get ("data",{})
        chats =data .get ("chats",[])
        logger .info (f"list_chats: got {len(chats)} chats from API")
        return True ,chats 

    def get_chat (self ,chat_id :str ,user_id :str ,token :str )->Tuple [bool ,Dict [str ,Any ]]:
        if not chat_id or not user_id .strip ()or not token .strip ():
            logger .warning ("get_chat: missing chat_id, user_id or token")
            return False ,{}

        params =self ._build_auth_params (user_id ,token )
        success ,response =self ._make_request (f"/api/chats/{chat_id}",method ="GET",params =params )

        if not success :
            logger .error (f"Failed to get chat: {response.get('error', 'Unknown error')}")
            return False ,{}

        data =response .get ("data",{})
        msg_count =len (data .get ("messages",[]))
        logger .info (f"get_chat: chat {chat_id[:8]} has {msg_count} messages")
        return True ,data 

    def create_chat (self ,user_id :str ,token :str ,chat_id :str =None ,title :str =None )->Tuple [bool ,Dict [str ,Any ]]:
        if not user_id .strip ()or not token .strip ():
            return False ,{}

        params =self ._build_auth_params (user_id ,token )
        if chat_id :
            params ["chat_id"]=chat_id 
        if title :
            params ["title"]=title 

        success ,response =self ._make_request ("/api/chats",method ="POST",params =params )

        if not success :
            logger .error (f"Failed to create chat: {response.get('error', 'Unknown error')}")
            return False ,{}

        return True ,response .get ("data",{})

    def delete_chat (self ,chat_id :str ,user_id :str ,token :str )->bool :
        if not chat_id or not user_id .strip ()or not token .strip ():
            return False 

        params =self ._build_auth_params (user_id ,token )
        success ,response =self ._make_request (f"/api/chats/{chat_id}",method ="DELETE",params =params )

        if not success :
            logger .error (f"Failed to delete chat: {response.get('error', 'Unknown error')}")
            return False 

        return True 


api_client =APIClient ()
