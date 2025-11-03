import numpy as np
import time
import re
import os
from igor import binarywave

def do_scan(igor, wait=False):
    ex(igor, 'DownScan_0','MasterPanel')
    time.sleep(10)
    if wait:
        while scanning(igor):
            time.sleep(1)

def ex(igor, variable = "", panel = "", val = 0, string = "", verbose=False):
    execution_line = ""
    if verbose:
        execution_line += "print "
    execution_line += 'ARExecuteControl("'
    execution_line += variable
    execution_line += '", "'
    execution_line += panel
    execution_line += '", '
    execution_line += str(val)
    execution_line += ', "'
    execution_line += string
    execution_line += '")'
    igor.Execute(execution_line)
    return execution_line

def ex2(igor, variable = "", val = 0, string = "", name = ""):
    execution_line = 'ARSetVarFunc("'
    execution_line += variable
    execution_line += '", '
    execution_line += str(val)
    execution_line += ', "'
    execution_line += string
    execution_line += '", "'
    execution_line += name
    execution_line += '")'
    igor.Execute(execution_line)
    return execution_line

def scanning(igor):
    data = igor.DataFolder(r"root:packages:MFP3D").Wave("OutWaves")
    outputting = bool(data.GetTextWavePointValue(0,0))
    return outputting

def scale_xy_points(gmv, x_pos, y_pos):
    #converts to internal values
    gmv["GridXLocMat"] = (gmv["ScanSize"]*x_pos)/(2*gmv["FastRatio"]) #height ratio
    gmv["GridYLocMat"] = (gmv["ScanSize"]*y_pos)/(2*gmv["SlowRatio"]) #width ratio

    theta = - gmv["ScanAngle"]*np.pi/180

    R1 = np.array([gmv["GridXLocMat"], gmv["GridYLocMat"]])
    R2 = np.array([[np.cos(theta), np.sin(theta)],
                 [-np.sin(theta), np.cos(theta)]])
    GridXLocMatRot, GridYLocMatRot = np.dot(R1,R2)
  
    
    XLocVMat = ((GridXLocMatRot + gmv["XOffset"])/gmv["XLVDTSens"])+gmv["XLVDTOffset"]
    YLocVMat = ((GridYLocMatRot + gmv["YOffset"])/gmv["YLVDTSens"])+gmv["YLVDTOffset"]
    
    return XLocVMat, YLocVMat

def go_to_xy_point(igor, gmv, x_pos, y_pos, transit_time, wait=True):
    #moves tip from values
    XLocVMat, YLocVMat = scale_xy_points(gmv, x_pos, y_pos)
    final_string = (f'td_SetRamp({transit_time:.6f},"$outputXloop.Setpoint",0,{XLocVMat:.6f},"$outputYloop.Setpoint",0,{YLocVMat:.6f},"",0,0,"")')
    igor.Execute(final_string)
    if wait:
        time.sleep(transit_time)
    return XLocVMat, YLocVMat


def initialise_tip_motion(igor):
    #must be run once to allow once per boot to allow tip to move
    data = igor.DataFolder(r"root:packages:MFP3D:Main:Variables").Wave("MasterVariablesWave")
    #if above doesn't work, go to: Programming -> Global Variables -> Master, Right Click a variable, Browser MasterVariablesWave, copy Data Folder in full
    dim = data.GetDimensions()[1]

    gmv = {}
    for i in range(dim):
        gmv[data.DimensionLabel(0,i,0)] = data.GetNumericWavePointValue(i)
    
    igor.Execute('print ARExecuteControl("GoForce_1","ARDoIVPanel",1,"")')
    igor.Execute('print ARExecuteControl("ShowXYSpotCheck_1", "ARDoIVPanel", 1, "")')
    return gmv

def stop_scan(igor, wait=False):
    ex(igor, 'StopScan_0','MasterPanel')


def get_next_filename(base_name, directory, filetype):
    """
    Generates the next available filename with a zero-padded numeric suffix,
    based on all files starting with the base name, regardless of extension.
    
    Parameters:
        base_name (str): The base filename (e.g., "Test").
        directory (str): The directory to search in.
        filetype (str): The file extension to return (e.g., ".ibw").
    
    Returns:
        str: The next available filename (e.g., "Test0002.ibw").
    """
    pattern = re.compile(rf"^{re.escape(base_name)}(\d{{4}})\..+$")
    max_index = -1

    for filename in os.listdir(directory):
        match = pattern.match(filename)
        if match:
            index = int(match.group(1))
            if index > max_index:
                max_index = index

    next_index = max_index + 1
    return f"{base_name}{next_index:04d}{filetype}"


def get_notes_dict(filename):
    notes = binarywave.load(filename)['wave']['note']
    notes_split = notes.split(b'\r')

    # Convert the byte strings to regular strings and split into key-value pairs
    notes_dict = {}

    for item in notes_split:
        try:
            # Try decoding with utf-8
            decoded = item.decode('utf-8')
        except UnicodeDecodeError:
            # Fallback to latin1 (ISO-8859-1)
            decoded = item.decode('latin1')
        # Split into key and value if possible
        if ':' in decoded:
            key, value = decoded.split(':', 1)
            notes_dict[key.strip()] = value.strip()
    return notes_dict

def copy_scan_location_from_notes_dict(igor, notes_dict):
    ex(igor, 'ScanSizeSetVar_0', 'MasterPanel', val = notes_dict['ScanSize'])
    ex2(igor, 'ScanAngleSetVar_0', val = notes_dict['ScanAngle'])
    ex2(igor, 'XOffsetSetVar_0', val = notes_dict['XOffset'])
    ex2(igor, 'YOffsetSetVar_0', val = notes_dict['YOffset'])
    ex2(igor, 'FastRatioSetVar_0', val = notes_dict['FastRatio'])
    ex2(igor, 'SlowRatioSetVar_0', val = notes_dict['SlowRatio'])
    ex(igor, 'PointsLinesSetVar_0', 'MasterPanel', val = notes_dict['PointsLines'])

def get_gmv(igor):
    data = igor.DataFolder(r"root:packages:MFP3D:Main:Variables").Wave("MasterVariablesWave")
    #if above doesn't work, go to: Programming -> Global Variables -> Master, Right Click a variable, Browser MasterVariablesWave, copy Data Folder in full
    dim = data.GetDimensions()[1]
    gmv = {}
    for i in range(dim):
        gmv[data.DimensionLabel(0,i,0)] = data.GetNumericWavePointValue(i)

def rotate_frame(x, y, angle_degrees):
    a = np.radians(angle_degrees)
    x_rot = x*np.cos(a)-y*np.sin(a)
    y_rot = x*np.sin(a)+y*np.cos(a)
    return x_rot, y_rot
	

def rotate_clockwise(x, y, angle_degrees):
    a = np.radians(angle_degrees)
    x_rot = x*np.cos(a)+y*np.sin(a)
    y_rot = -x*np.sin(a)+y*np.cos(a)
    return x_rot, y_rot
    
def change_offset_to_xy_point(igor, gmv, x_pos, y_pos):
    rot_x, rot_y = rotate_clockwise(x_pos, y_pos, gmv["ScanAngle"])
    new_afm_x = (rot_x * gmv["ScanSize"]/2)+gmv["XOffset"]
    new_afm_y = (rot_y * gmv["ScanSize"]/2)+gmv["YOffset"]
    print(new_afm_x)
    print(new_afm_y)
    ex2(igor, 'XOffsetSetVar_0', val = new_afm_x)
    ex2(igor, 'YOffsetSetVar_0', val = new_afm_y)