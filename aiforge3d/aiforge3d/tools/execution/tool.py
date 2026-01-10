"""
Code execution tool.
"""

from typing import Dict ,Any 

from .executor import code_executor ,OutputStore 
from ...utils .logger import logger 


def execute_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    """Execute Python code with undo tracking and output capture."""
    code =arguments .get ("code","")
    if not code :
        return {"status":"error","result":"No code provided"}

    success ,error =code_executor .execute_code (code ,context )

    if success :
        console_output =OutputStore .get (context )
        return {"status":"success","result":"Success","console_output":console_output }

    return {"status":"error","result":error or "Code execution failed"}

