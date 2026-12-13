import os
"""pokaz.py itemid punkty [--ukr]: текст пунктів (оригінал або переклад Мін'юсту)."""
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from hk import H; from build import nomery, punkty, tekst_punktiv, MINIUST
i, s = sys.argv[1], sys.argv[2]; nn = nomery(s)
if "--ukr" in sys.argv:
    r = H.metadani_dok(i)
    for t in H.ukr_pereklady(ecli=r["ecli"]):
        if t["status"].startswith(MINIUST) and t["vyd"] == "повний переклад":
            z = punkty(t["itemid"], nn)
            if z: print(f"[{t['itemid']}]"); print(tekst_punktiv(z, nn)); break
    else:
        print("немає перекладу")
else:
    print(tekst_punktiv(punkty(i, nn), nn))
