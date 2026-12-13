import os
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from hk import H
for i in sys.argv[1:]:
    p = H.tekst(i); print("=====", i)
    cur, a, b = None, None, None
    for x in p:
        if x["n"] is None or x["chastyna"] != "osnovna": continue
        if x["rozdil"] != cur:
            if cur and a: print(f"{a}-{b}: {cur[-150:]}")
            cur, a = x["rozdil"], x["n"]
        b = x["n"]
    print(f"{a}-{b}: {cur[-150:]}")
