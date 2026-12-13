import os
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from hk import H; from build import nomery, punkty
L = [l.split() for l in open(sys.argv[1]) if l.strip() and not l.startswith('#')]
for i, pp, *_ in L:
    z = punkty(i, nomery(pp))
    for n, t in z.items(): print(f'--- {i} §{n}: {t[:int(sys.argv[2]) if len(sys.argv)>2 else 400]}')
    if set(z) != set(nomery(pp)): print('!!! немає', set(nomery(pp)) - set(z))
