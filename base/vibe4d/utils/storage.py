import json 
import os 
import shutil 
import tempfile 
import time 
from pathlib import Path 
from typing import Dict ,Optional ,List 

from .logger import logger 


class SecureStorage :
    def __init__ (self ):
        self .config_dir =Path .home ()/".config"/"blender"/"vibe4d"
        self .credentials_file =self .config_dir /"credentials.json"
        self .instructions_file =self .config_dir /"instructions.json"
        self .settings_file =self .config_dir /"settings.json"
        self .config_dir .mkdir (parents =True ,exist_ok =True )

    def _atomic_write (self ,file_path :Path ,data :dict ,max_retries :int =3 )->bool :
        for attempt in range (max_retries ):
            temp_file =None 
            try :
                with tempfile .NamedTemporaryFile (
                mode ='w',
                dir =file_path .parent ,
                prefix =f".{file_path.name}.",
                suffix =".tmp",
                delete =False 
                )as temp_file :
                    json .dump (data ,temp_file ,indent =2 ,ensure_ascii =False )
                    temp_file .flush ()
                    os .fsync (temp_file .fileno ())
                    temp_file_path =temp_file .name 

                os .chmod (temp_file_path ,0o600 )
                shutil .move (temp_file_path ,file_path )
                logger .debug (f"Successfully wrote {file_path} on attempt {attempt + 1}")
                return True 

            except Exception as e :
                logger .warning (f"Write attempt {attempt + 1} failed for {file_path}: {str(e)}")
                if temp_file and os .path .exists (temp_file .name ):
                    os .unlink (temp_file .name )

                if attempt <max_retries -1 :
                    time .sleep (0.1 *(2 **attempt ))
                else :
                    logger .error (f"Failed to write {file_path} after {max_retries} attempts")

        return False 

    def _read_json (self ,file_path :Path )->Optional [dict ]:
        if not file_path .exists ():
            return None 
        with open (file_path ,'r')as f :
            return json .load (f )

    def _clear_file (self ,file_path :Path )->bool :
        if file_path .exists ():
            file_path .unlink ()
        return True 

    def save_credentials (self ,user_id :str ,token :str ,email :str ="",plan :str ="")->bool :
        credentials ={
        "user_id":user_id ,
        "token":token ,
        "email":email ,
        "plan":plan 
        }
        success =self ._atomic_write (self .credentials_file ,credentials )
        if not success :
            logger .error ("Failed to save credentials")
        return success 

    def load_credentials (self )->Optional [Dict [str ,str ]]:
        if not self .credentials_file .exists ():
            logger .debug ("No saved credentials found")
            return None 

        data =self ._read_json (self .credentials_file )
        if not data or not data .get ("user_id")or not data .get ("token"):
            logger .warning ("Invalid credentials file - missing required fields")
            return None 
        return data 

    def clear_credentials (self )->bool :
        return self ._clear_file (self .credentials_file )

    def save_custom_instruction (self ,instruction_text :str )->bool :
        if not isinstance (instruction_text ,str ):
            logger .error (f"Invalid instruction format: expected str, got {type(instruction_text)}")
            return False 
        instruction_data ={"instruction":instruction_text .strip ()}
        return self ._atomic_write (self .instructions_file ,instruction_data )

    def load_custom_instruction (self )->Optional [str ]:
        if not self .instructions_file .exists ():
            return None 

        data =self ._read_json (self .instructions_file )
        if not data :
            return None 

        if isinstance (data ,list ):
            combined_instructions =[
            instruction .get ("text","").strip ()
            for instruction in data 
            if isinstance (instruction ,dict )and instruction .get ("enabled",True )and instruction .get ("text","").strip ()
            ]
            if combined_instructions :
                combined_text ="\n\n".join (combined_instructions )
                self .save_custom_instruction (combined_text )
                return combined_text 
            return None 

        if isinstance (data ,dict ):
            return data .get ("instruction","")or None 

        logger .error (f"Invalid instruction file format: got {type(data)}")
        return None 

    def clear_custom_instruction (self )->bool :
        return self ._clear_file (self .instructions_file )

    def save_settings (self ,settings_data :Dict [str ,str ])->bool :
        if not isinstance (settings_data ,dict ):
            logger .error (f"Invalid settings format: expected dict, got {type(settings_data)}")
            return False 

        normalized_settings ={
        "model":str (settings_data .get ("model","claude-sonnet-4-5")),
        "mode":str (settings_data .get ("mode","agent"))
        }

        return self ._atomic_write (self .settings_file ,normalized_settings )

    def load_settings (self )->Optional [Dict [str ,str ]]:
        if not self .settings_file .exists ():
            logger .debug ("No saved settings found, using defaults")
            return None 

        data =self ._read_json (self .settings_file )
        if not data or not isinstance (data ,dict ):
            logger .error ("Invalid settings file format: expected dict")
            return None 

        return {
        "model":str (data .get ("model","claude-sonnet-4-5")),
        "mode":str (data .get ("mode","agent"))
        }

    def clear_settings (self )->bool :
        return self ._clear_file (self .settings_file )


secure_storage =SecureStorage ()
