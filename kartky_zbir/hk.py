import os
import sys, importlib.util
spec = importlib.util.spec_from_file_location("hudoc", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hudoc.py"))
H = importlib.util.module_from_spec(spec); spec.loader.exec_module(H)
