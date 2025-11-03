import sys

def print_arg(arg):
    print(arg.upper())

if __name__ == "__main__":
    script_str_arg = sys.argv[1]
    script_int_arg = sys.argv[2]
    script_float_arg = sys.argv[3]
    print_arg(script_str_arg)