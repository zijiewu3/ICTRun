import win32com.client
import sys
import os
import time
from helperfuncs import *

#example is: D:\WEST User data\Ralph Bulanadi


if __name__ == "__main__":
    script_str_arg = sys.argv[1]
    script_int_arg = sys.argv[2]
    script_float_arg = sys.argv[3]

    #put the filename into the system

    path, base_filename = script_str_arg.rsplit('\\', 1)
    
    client = "IgorPro.Application"
    igor = win32com.client.Dispatch(client)
    ex(igor, "SaveImageSetVar_0", "ARSavePanel", string = path)
    igor.Execute('root:Packages:MFP3D:Main:Variables:BaseName = "'+base_filename+'"')
    igor.Execute('PV("BaseSuffix", 0000)')
    igor.Execute('ARCheckSuffix()')

    do_scan(igor, wait=False)

    