"""
Streaming response state model
"""

from dataclasses import dataclass ,field 
from typing import Dict ,Any ,List ,Optional 


@dataclass 
class StreamingResponse :
    """State container for streaming LLM responses"""


    output_content :str =""
    message_id :Optional [str ]=None 
    request_id :Optional [str ]=None 


    status_messages :List [str ]=field (default_factory =list )
    progress :int =0 
    stage :str =""


    current_tool_call :Optional [Dict [str ,Any ]]=None 
    current_tool_name :Optional [str ]=None 
    current_tool_status :Optional [str ]=None 
    current_tool_call_id :Optional [str ]=None 
    current_tool_arguments :Optional [str ]=None 
    current_tool_success :bool =False 
    tool_events :List [Dict [str ,Any ]]=field (default_factory =list )


    current_search_query :Optional [str ]=None 
    current_search_status :Optional [str ]=None 
    current_search_success :bool =False 
    current_search_result_count :int =0 
    web_search_events :List [Dict [str ,Any ]]=field (default_factory =list )


    content_events :List [Dict [str ,Any ]]=field (default_factory =list )
    output_events :List [Dict [str ,Any ]]=field (default_factory =list )
    response_events :List [Dict [str ,Any ]]=field (default_factory =list )


    is_complete :bool =False 
    success :bool =False 
    usage_info :Dict [str ,Any ]=field (default_factory =dict )


    error :Optional [str ]=None 
    error_code :Optional [str ]=None 

