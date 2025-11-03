from mss import mss
import sys
import os
from helperfuncs import *

#Note; the example use case is --str "Z:\Screenshot.png"

if __name__ == "__main__":
    script_str_arg = sys.argv[1]
    script_int_arg = int(sys.argv[2])
    script_float_arg = float(sys.argv[3])
    # Define the directory and filename
    
    output_dir, filename = script_str_arg.rsplit('\\',1)
    base_name, filetype = filename.rsplit('.',1)
    filetype = '.'+filetype
    
    final_filename = get_next_filename(base_name, output_dir, filetype)
    
    # Full path to save the screenshot
    output_path = os.path.join(output_dir, final_filename)
    
    # Take and save the screenshot
    with mss() as sct:
        sct.shot(output=output_path)
    
    print(f"Screenshot saved to {output_path}")