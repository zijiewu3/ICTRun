import win32com.client
import sys

if __name__ == "__main__":
    script_str_arg = sys.argv[1]
    script_int_arg = sys.argv[2]
    script_float_arg = sys.argv[3]
    
    client = "IgorPro.Application"
    igor = win32com.client.Dispatch(client)
    igor.Execute(script_str_arg)

    