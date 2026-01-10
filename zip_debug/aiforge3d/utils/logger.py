import logging 
import sys 

class AddonLogger :
    def __init__ (self ,name :str ="AIForge 3D"):
        self .name =name 
        self .logger =logging .getLogger (name )
        self ._setup_logger ()

    def _setup_logger (self ):
        if self .logger .handlers :
            return 

        self .logger .setLevel (logging .DEBUG )
        self .logger .propagate =False 

        handler =logging .StreamHandler (sys .stdout )
        handler .setLevel (logging .INFO )
        formatter =logging .Formatter ('[%(name)s] %(levelname)s: %(message)s')
        handler .setFormatter (formatter )
        self .logger .addHandler (handler )

    def _truncate_message (self ,message :str ,max_length :int =4096 )->str :
        if len (message )<=max_length :
            return message 
        return f"{message[:max_length]}... [truncated, original length: {len(message)} chars]"

    def debug (self ,message :str ):
        self .logger .debug (self ._truncate_message (message ))

    def info (self ,message :str ):
        self .logger .info (self ._truncate_message (message ))

    def warning (self ,message :str ):
        self .logger .warning (self ._truncate_message (message ))

    def error (self ,message :str ):
        self .logger .error (self ._truncate_message (message ))

    def critical (self ,message :str ):
        self .logger .critical (self ._truncate_message (message ))

logger =AddonLogger ()

def setup_vibe4d_logging ():
    vibe4d_logger =logging .getLogger ('vibe4d')
    vibe4d_logger .propagate =False 

    if not vibe4d_logger .handlers :
        handler =logging .StreamHandler (sys .stdout )
        handler .setLevel (logging .INFO )
        formatter =logging .Formatter ('[AIForge 3D] %(levelname)s: %(message)s')
        handler .setFormatter (formatter )
        vibe4d_logger .addHandler (handler )
        vibe4d_logger .addHandler (handler )
        vibe4d_logger .setLevel (logging .DEBUG )

setup_vibe4d_logging ()
