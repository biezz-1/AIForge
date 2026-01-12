import threading 
import bpy 

from .logger import logger 
from .storage import secure_storage 


class SettingsManager :
    def __init__ (self ):
        self .is_initialized =False 

    def initialize_settings (self ,context )->bool :
        if self .is_initialized :
            return True 

        saved_settings =secure_storage .load_settings ()

        if saved_settings :
            model =saved_settings .get ("model","MiniMax-Text-01")
            # Force fix for legacy model names
            if model in ["claude-sonnet-4-5", "claude-opus-4-5", "MiniMax-VL-01"]:
                model = "MiniMax-Text-01"
            context .scene .vibe4d_model =model 
        else :
            logger .info ("No saved settings found, using defaults")

        self .is_initialized =True 
        return True 

    def save_settings (self ,context )->bool :
        current_model =getattr (context .scene ,'vibe4d_model','MiniMax-Text-01')
        settings_data ={
        "model":current_model ,
        "mode":"agent"
        }
        return secure_storage .save_settings (settings_data )

    def auto_save_settings (self ,context ):
        def save_in_background ():
            self .save_settings (context )

        thread =threading .Thread (target =save_in_background )
        thread .daemon =True 
        thread .start ()

    def clear_settings (self ,context )->bool :
        secure_storage .clear_settings ()
        context .scene .vibe4d_model ="MiniMax-Text-01"
        logger .info ("Global settings cleared and reset to defaults")
        return True 


settings_manager =SettingsManager ()
