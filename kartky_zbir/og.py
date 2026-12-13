import os
import sys, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from hk import H
i, rx = sys.argv[1], re.compile(sys.argv[2], re.I); d = int(sys.argv[3]) if len(sys.argv) > 3 else 900
for x in H.tekst(i):
    if x["n"] is None or x["chastyna"] != "osnovna": continue
    if rx.search(x["tekst"]): print(f'[{x["n"]}] {x["tekst"][:d]}\n')
