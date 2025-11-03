import win32com.client
import sys
import time
from helperfuncs import *

#example is: D:\WEST User data\Ralph Bulanadi

if __name__ == "__main__":
    script_str_arg = sys.argv[1]
    script_int_arg = sys.argv[2]
    script_float_arg = sys.argv[3]
    
    client = "IgorPro.Application"
    igor = win32com.client.Dispatch(client)

    data = igor.DataFolder(r"root:packages:MFP3D:Main:Variables").Wave("MasterVariablesWave")
    #if above doesn't work, go to: Programming -> Global Variables -> Master, Right Click a variable, Browser MasterVariablesWave, copy Data Folder in full
    dim = data.GetDimensions()[1]

    gmv = {}
    for i in range(dim):
        gmv[data.DimensionLabel(0,i,0)] = data.GetNumericWavePointValue(i)
    #check with tip moving

    gmv = initialise_tip_motion(igor)
    time.sleep(1)

    x, y = script_str_arg.split(',')
    go_to_xy_point(igor, gmv, float(x), float(y), 0.5)