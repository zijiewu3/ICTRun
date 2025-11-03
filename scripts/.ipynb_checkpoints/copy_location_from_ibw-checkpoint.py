import win32com.client
import sys
from helperfuncs import *

#example is: D:\WEST User data\Ralph Bulanadi

if __name__ == "__main__":
    script_str_arg = sys.argv[1]
    script_int_arg = sys.argv[2]
    script_float_arg = sys.argv[3]
    
    client = "IgorPro.Application"
    igor = win32com.client.Dispatch(client)

    filename = script_str_arg
    copy_scan_location_from_notes_dict(igor, get_notes_dict(filename))
#check with tip moving
