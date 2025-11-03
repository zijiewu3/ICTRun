from pydantic import BaseModel, Field
from datetime import datetime
from pathlib import Path
import os
from datetime import datetime
from typing import Optional

class ScriptNameAndArgs(BaseModel):
    script_name: str
    script_str_arg: Optional[str] = str(" ")
    script_int_arg: Optional[int] = int(0)
    script_float_arg: Optional[float] = float(0)

def sysarg_to_params(sys_arg):
    script_name = str(sys_arg[0])
    
    if '--str' in sys_arg:
        index = sys_arg.index('--str')+1
        script_str_arg = str(sys_arg[index])
    else:
        script_str_arg = str(" ")

    if '--int' in sys_arg:
        index = sys_arg.index('--int')+1
        script_int_arg = int(sys_arg[index])
    else:
        script_int_arg = int(0)
        
    if '--float' in sys_arg:
        index = sys_arg.index('--float')+1
        script_float_arg = float(sys_arg[index])
    else:
        script_float_arg = float(0)
    
    return ScriptNameAndArgs(
        script_name = script_name,
        script_str_arg = script_str_arg,
        script_int_arg = script_int_arg,
        script_float_art = script_float_arg,
    )