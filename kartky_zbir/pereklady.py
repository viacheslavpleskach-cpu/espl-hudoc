import os
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from hk import H
for z in sys.argv[1:]:
    r = H.ukr_pereklady(appno=z)
    print(z, [(x["itemid"], x["status"][:12], x["vyd"]) for x in r])
