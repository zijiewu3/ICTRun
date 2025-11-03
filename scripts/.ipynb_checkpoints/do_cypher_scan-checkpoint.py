import win32com.client
import sys


base_filename = "RB180392_"
file_loc_igor = 'C:Users:Asylum User:Desktop:CNMS STAFF Software:Ralph:3DPFM2:TestFolder2:'
file_loc = file_loc_igor.split(':', 1)
file_loc[1] = file_loc[1].replace(':', '/')
file_loc = file_loc[0]+':/'+file_loc[1]

os.chdir(file_loc)
igor = win32com.client.Dispatch(client)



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


if __name__ == "__main__":
    script_str_arg = sys.argv[1]
    script_int_arg = sys.argv[2]
    script_float_arg = sys.argv[3]

    #put the filename into the system

    path, base_filename = script_str_arg.rsplit('//', 1)

    
    client = "IgorPro.Application"
    igor = win32com.client.Dispatch(client)
    ex(igor, "SaveImageSetVar_0", "ARSavePanel", string = path)
    igor.Execute('root:Packages:MFP3D:Main:Variables:BaseName = "'+base_filename+'"')
    igor.Execute('PV("BaseSuffix", 0000)')
    igor.Execute('ARCheckSuffix()')

    do_scan(igor, wait=True)

    