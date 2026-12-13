import os
import sys, re, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from hk import H
a = argparse.ArgumentParser(); a.add_argument("itemid"); a.add_argument("--rozdil", default="")
a.add_argument("--vid", type=int, default=0); a.add_argument("--do", type=int, default=99999)
a.add_argument("--d", type=int, default=350); a.add_argument("--zag", action="store_true")
a = a.parse_args()
p = H.tekst(a.itemid); ost = None
for x in p:
    if x["n"] is None or x["chastyna"] != "osnovna": continue
    if not (a.vid <= x["n"] <= a.do): continue
    if a.rozdil and not re.search(a.rozdil, x["rozdil"], re.I): continue
    if x["rozdil"] != ost:
        print("##", x["rozdil"]); ost = x["rozdil"]
    if not a.zag:
        print(f'{x["n"]}. {x["tekst"][:a.d]}')
    else:
        pass
