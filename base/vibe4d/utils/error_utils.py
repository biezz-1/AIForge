from typing import List ,Dict ,Any 

from .logger import logger 


def format_error_message (error_code :str ,user_message :str ,suggestions :List [str ]=None ,
retryable :bool =True ,technical_info :str =None )->str :
    return user_message 


def extract_error_type (error_message :str )->str :
    error_lower =error_message .lower ()

    error_types =[
    (['connection','network','timeout','unreachable'],'network'),
    (['auth','license','credential','unauthorized'],'authentication'),
    (['rate limit','quota','too many requests'],'rate_limit'),
    (['syntax','indentation','nameerror','typeerror'],'code_error'),
    (['permission','access denied','forbidden'],'permission'),
    (['service','maintenance','unavailable'],'service'),
    ]

    for terms ,error_type in error_types :
        if any (term in error_lower for term in terms ):
            return error_type 

    return 'general'


def get_error_severity (error_code :str )->str :
    severity_map ={
    'critical':{'AUTHENTICATION_FAILED','SYSTEM_MISCONFIGURED','SKILL_LOADING_FAILED','FEATURE_NOT_AVAILABLE'},
    'high':{'PLAN_LIMIT_EXCEEDED','AI_SERVICE_UNAVAILABLE','CODE_GENERATION_FAILED','DB_ERROR'},
    'medium':{'RATE_LIMIT','INVALID_CODE_GENERATED','CODE_CORRECTION_FAILED','NO_ACTIONS_GENERATED'},
    'low':{'INVALID_REQUEST','INTERNAL_ERROR','LLM_ERROR','SKILL_SETUP_FAILED'}
    }

    for severity ,codes in severity_map .items ():
        if error_code in codes :
            return severity 

    return 'medium'


def should_show_retry_button (error_code :str ,retryable :bool )->bool :
    no_retry_errors ={'AUTHENTICATION_FAILED','PLAN_LIMIT_EXCEEDED','FEATURE_NOT_AVAILABLE','SYSTEM_MISCONFIGURED'}
    if error_code in no_retry_errors :
        return False 

    always_retry_errors ={'INTERNAL_ERROR','AI_SERVICE_UNAVAILABLE','LLM_ERROR','DB_ERROR'}
    if error_code in always_retry_errors :
        return True 

    return retryable 


def create_chat_error_message (error_type :str ,error_message :str ,suggestions :List [str ]=None )->str :
    return f"❌ **{error_type}**\n\n{error_message}\n\n"


def create_error_context (error_data )->Dict [str ,Any ]:
    if isinstance (error_data ,dict ):
        error_code =error_data .get ('code','UNKNOWN')
        user_message =error_data .get ('user_message','An error occurred')
        suggestions =[]
        retryable =error_data .get ('retryable',True )
        technical_info =error_data .get ('technical_info','')
    else :
        error_code =str (error_data )
        user_message =error_code if error_code .lower ().startswith ('error')else error_code 
        suggestions =[]
        retryable =True 
        technical_info =''

    return {
    'code':error_code ,
    'message':user_message ,
    'suggestions':suggestions ,
    'retryable':retryable ,
    'technical_info':technical_info ,
    'severity':get_error_severity (error_code ),
    'type':extract_error_type (user_message ),
    'show_retry':should_show_retry_button (error_code ,retryable ),
    'formatted_message':format_error_message (error_code ,user_message ,suggestions ,retryable ,technical_info )
    }