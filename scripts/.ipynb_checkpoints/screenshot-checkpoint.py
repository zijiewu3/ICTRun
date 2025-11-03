from mss import mss
import sys
import re
import os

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