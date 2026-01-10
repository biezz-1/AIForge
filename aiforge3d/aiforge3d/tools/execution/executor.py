"""
Code execution engine for AIForge 3D addon.

Handles code execution with Blender's native undo system for rollback.
"""

import ast 
import sys 
import textwrap 
import traceback 
from typing import Optional ,Tuple 

import bpy 

from ...utils .logger import logger 


def _safe_undo_push (message :str ="Before AI Code Execution")->bool :
    """Safely push undo state without crashing."""
    try :
        if not bpy .context .window :
            logger .warning ("No window context for undo_push")
            return False 
        bpy .ops .ed .undo_push (message =message )
        return True 
    except Exception as e :
        logger .warning (f"Failed to push undo: {e}")
        return False 


def _safe_undo ()->bool :
    """Safely perform undo without crashing."""
    try :
        if not bpy .context .window :
            logger .warning ("No window context for undo")
            return False 
        bpy .ops .ed .undo ()
        return True 
    except Exception as e :
        logger .warning (f"Failed to undo: {e}")
        return False 


def _safe_redraw ():
    """Safely redraw viewport without crashing."""
    try :
        if bpy .context .window :
            bpy .ops .wm .redraw_timer (type ='DRAW_WIN_SWAP',iterations =1 )
    except Exception :
        pass 


class OutputStore :
    """Wrapper for output storage, allowing easy migration to different storage backends."""

    @staticmethod 
    def set (context ,text :str ):
        """Set output text."""
        context .scene .vibe4d_console_output =text 

    @staticmethod 
    def get (context )->str :
        """Get output text."""
        return getattr (context .scene ,'vibe4d_console_output','')

    @staticmethod 
    def clear (context ):
        """Clear output text."""
        context .scene .vibe4d_console_output =""


class ExecutionState :
    """Minimal state tracking for accept/reject workflow."""

    def __init__ (self ):
        self .is_executing =False 
        self .undo_steps =0 

    def clear (self ):
        """Clear execution state."""
        self .is_executing =False 
        self .undo_steps =0 


class PrintCapture :
    """Captures stdout and stores it via OutputStore."""

    def __init__ (self ,context ):
        self .context =context 
        self .outputs =[]

    def write (self ,text ):
        """Capture written text."""
        if text .strip ():
            self .outputs .append (text .strip ())
            try :
                current_output =OutputStore .get (self .context )
                if current_output :
                    new_output =current_output +'\n'+text .strip ()
                else :
                    new_output =text .strip ()
                OutputStore .set (self .context ,new_output )
            except Exception as e :
                logger .error (f"Failed to update console output: {str(e)}")

    def flush (self ):
        """Required for stdout compatibility."""
        pass 

    def get_output (self ):
        """Get captured output as string."""
        return '\n'.join (self .outputs )


class CodeExecutor :
    """Handles code execution with Blender's native undo system."""

    def __init__ (self ):
        self .execution_state =ExecutionState ()

    def extract_python_code (self ,text :str )->str :
        """Extract Python code from markdown code blocks while preserving indentation."""
        lines =text .split ('\n')
        code_lines =[]
        in_code_block =False 

        for line in lines :
            if line .strip ().startswith ('```python'):
                in_code_block =True 
                continue 
            elif line .strip ()=='```'and in_code_block :
                in_code_block =False 
                continue 
            elif in_code_block :
                code_lines .append (line )


        if not code_lines :


            return textwrap .dedent (text ).strip ()


        extracted_code ='\n'.join (code_lines )



        dedented_code =textwrap .dedent (extracted_code )


        return dedented_code .rstrip ()

    def validate_code (self ,code :str )->Tuple [bool ,Optional [str ]]:
        """Validate code for syntax errors only."""
        try :
            ast .parse (code )
            logger .debug ("Code validation passed")
            return True ,None 

        except SyntaxError as e :
            error_msg =f"Syntax error: {str(e)}"
            logger .warning (f"Code validation failed: {error_msg}")
            return False ,error_msg 

        except Exception as e :
            error_msg =f"Validation error: {str(e)}"
            logger .error (f"Code validation failed: {error_msg}")
            return False ,error_msg 

    def prepare_execution (self ,code :str )->Tuple [bool ,Optional [str ]]:
        """Prepare code for execution by extracting and validating syntax."""
        try :
            python_code =self .extract_python_code (code )

            if not python_code .strip ():
                return False ,"No Python code found to execute"

            is_valid ,error_msg =self .validate_code (python_code )
            if not is_valid :
                return False ,error_msg 

            return True ,None 

        except Exception as e :
            error_msg =f"Failed to prepare code execution: {str(e)}"
            logger .error (error_msg )
            return False ,error_msg 

    def execute_code (self ,code :str ,context )->Tuple [bool ,Optional [str ]]:
        """Execute Python code with undo tracking and output capture."""
        original_stdout =sys .stdout 

        try :

            python_code =self .extract_python_code (code )
            if not python_code .strip ():
                return False ,"No Python code found to execute"

            is_valid ,error_msg =self .validate_code (python_code )
            if not is_valid :
                return False ,error_msg 

            OutputStore .clear (context )
            if _safe_undo_push ("Before AI Code Execution"):
                self .execution_state .undo_steps =1 
            else :
                self .execution_state .undo_steps =0 
            self .execution_state .is_executing =True 


            exec_globals =self ._prepare_globals ()
            print_capture =PrintCapture (context )


            try :
                sys .stdout =print_capture 
                exec (python_code ,exec_globals ,exec_globals )
            finally :
                sys .stdout =original_stdout 

            context .view_layer .update ()
            _safe_redraw ()

            return True ,None 

        except Exception as e :
            sys .stdout =original_stdout 

            error_msg =str (e )
            error_traceback =traceback .format_exc ()

            logger .error (f"Code execution failed: {error_msg}")
            logger .debug (f"Full traceback: {error_traceback}")

            return self ._handle_execution_error (context ,error_msg ,error_traceback )

    def _prepare_globals (self ):
        """Prepare globals dict with bpy, bmesh, and mathutils."""
        import builtins 

        exec_globals ={
        '__builtins__':builtins ,
        'bpy':bpy ,
        }

        try :
            import bmesh 
            exec_globals ['bmesh']=bmesh 
        except ImportError :
            pass 

        try :
            import mathutils 
            exec_globals ['mathutils']=mathutils 
        except ImportError :
            pass 

        return exec_globals 

    def _rollback_changes (self ,context )->bool :
        """Rollback changes using Blender's undo system."""
        logger .debug ("Rolling back changes using Blender undo")

        if self .execution_state .undo_steps ==0 :
            logger .warning ("No undo steps to rollback")
            return True 

        success =True 
        for _ in range (self .execution_state .undo_steps ):
            if not _safe_undo ():
                success =False 
                break 

        context .view_layer .update ()
        _safe_redraw ()

        if success :
            logger .info ("Successfully rolled back changes using undo")
        else :
            logger .warning ("Rollback partially failed, continuing anyway")
        return True 

    def _handle_execution_error (self ,context ,error_msg :str ,traceback_str :str )->Tuple [bool ,Optional [str ]]:
        """Handle execution errors by rolling back and returning clean error message."""
        clean_error_msg =self ._extract_clean_error_message (error_msg )

        logger .info ("Rolling back changes due to execution error")
        self ._rollback_changes (context )

        OutputStore .clear (context )
        self .execution_state .clear ()

        return False ,clean_error_msg 

    def _extract_clean_error_message (self ,error_msg :str )->str :
        """Extract clean, LLM-readable error message from exception."""
        try :
            import re 
            clean_msg =error_msg 


            clean_msg =re .sub (r'File "[^"]*", line \d+, in [^\n]*\n','',clean_msg )
            clean_msg =re .sub (r'^\s*File "[^"]*", line \d+','',clean_msg ,flags =re .MULTILINE )


            lines =clean_msg .strip ().split ('\n')
            if lines :
                for line in reversed (lines ):
                    if line .strip ():
                        clean_msg =line .strip ()
                        break 

            return "ERROR: "+clean_msg 

        except Exception as e :
            logger .error (f"Failed to extract clean error message: {str(e)}")
            return error_msg 

    def accept_execution (self ,context )->bool :
        """Accept the executed code and keep changes."""
        try :
            if not self .execution_state .is_executing :
                logger .warning ("No execution to accept")
                return False 

            logger .info ("Accepting execution")

            self .execution_state .clear ()
            OutputStore .clear (context )

            for area in bpy .context .screen .areas :
                if area .type =='VIEW_3D':
                    area .tag_redraw ()

            logger .info ("Execution accepted successfully")
            return True 

        except Exception as e :
            logger .error (f"Failed to accept execution: {str(e)}")
            return False 

    def reject_execution (self ,context )->bool :
        """Reject the executed code and undo changes."""
        try :
            if not self .execution_state .is_executing :
                logger .warning ("No execution to reject")
                return False 

            logger .info ("Rejecting execution")

            rollback_success =self ._rollback_changes (context )

            if not rollback_success :
                logger .error ("Rollback failed during rejection")
                return False 

            self .execution_state .clear ()
            OutputStore .clear (context )

            for area in bpy .context .screen .areas :
                if area .type =='VIEW_3D':
                    area .tag_redraw ()

            logger .info ("Execution rejected and changes rolled back successfully")
            return True 

        except Exception as e :
            logger .error (f"Failed to reject execution: {str(e)}")
            return False 


code_executor =CodeExecutor ()
