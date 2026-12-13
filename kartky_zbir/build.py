import os
"""Збирання карток позицій ЄСПЛ зі специфікацій spec_*.json -> kartky.json (+ звіт про проблеми)."""
import sys, json, glob, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from hk import H
VLASNYI = "власний переклад (лише в картці; у документі — без позначки)"
MINIUST = "переклад Мін'юсту / Офісу Уповноваженого"

def nomery(s):
    r = []
    for ch in s.replace(" ", "").split(","):
        if "-" in ch:
            a, b = ch.split("-"); r += list(range(int(a), int(b) + 1))
        else:
            r.append(int(ch))
    return r

KINETS = re.compile(r'[.;:»"”)\]…]$')

def bez_zaholovkiv(t):
    """Прибирає заголовки наступного розділу, які розбір приєднав у кінець пункту."""
    r = t.split("\n")
    while len(r) > 1 and len(r[-1].strip()) < 120 and not KINETS.search(r[-1].strip()):
        r.pop()
    return "\n".join(r)

def punkty(itemid, nn, obriz=None):
    p = H.tekst(itemid)
    z = {x["n"]: bez_zaholovkiv(x["tekst"]) for x in p if x["n"] in nn and x["chastyna"] == "osnovna"}
    for n in [n for n in nn if n not in z]:      # «…посиланнями).151. Фраза…» — номер злився з попереднім пунктом
        for x in p:
            if x["chastyna"] != "osnovna" or not x["n"]:
                continue
            m = re.search(rf"(?<=[.)»”])\s*{n}\.\s", x["tekst"])
            if m:
                z[n] = bez_zaholovkiv(x["tekst"][m.end():])
                if x["n"] in z:
                    z[x["n"]] = x["tekst"][:m.start()].strip()
                break
    for n, k in (obriz or {}).items():   # k: кількість абзаців; «2!» — без позначки пропуску (решта — не текст пункту)
        if int(n) in z:
            bez = str(k).endswith("!")
            z[int(n)] = "\n".join(z[int(n)].split("\n")[:int(str(k).rstrip("!"))]) + ("" if bez else " […]")
    return z

def tekst_punktiv(z, nn):
    return "\n\n".join(f"{n}. {z[n]}" for n in nn if n in z)

def main(rezhym="vse"):
    sl = H.slovnyky()
    spec = []
    for f in sorted(glob.glob(os.environ.get("SPEC", os.path.join(os.path.dirname(os.path.abspath(__file__)), "spec_*.json")))):
        spec += json.load(open(f, encoding="utf-8"))
    kesh_tr, rez, problemy = {}, [], []
    for e in spec:
        r = H.metadani_dok(e["itemid"]); row = H.riadok(r, sl)
        nn = nomery(e["punkty"])
        en = punkty(e["itemid"], nn, e.get("obriz"))
        if set(en) != set(nn):
            problemy.append(f'{e["id"]}: в оригіналі немає пп. {sorted(set(nn) - set(en))}')
        if r["ecli"] not in kesh_tr:
            kesh_tr[r["ecli"]] = [t for t in H.ukr_pereklady(ecli=r["ecli"]) if t["vyd"] == "повний переклад"]
        trs = kesh_tr[r["ecli"]]
        tr_itemid = tr_status = ukr = ""; sprava_ukr = e.get("sprava_ukr", "")
        for t in [t for t in trs if t["status"].startswith(MINIUST)]:
            z = punkty(t["itemid"], nn, e.get("obriz"))
            if set(z) == set(nn):
                tr_itemid, tr_status, ukr = t["itemid"], f'{t["status"]} ({t["perekladach"]})', tekst_punktiv(z, nn)
                sprava_ukr = sprava_ukr or H.nazva_ukr(t["itemid"]); break
            else:
                problemy.append(f'{e["id"]}: у перекладі {t["itemid"]} немає пп. {sorted(set(nn) - set(z))}')
        if not ukr and e.get("moj"):
            tr_itemid, ukr = e["moj"][0], e["moj"][1].strip()
            tr_status = f'{MINIUST} (Ministry of Justice of Ukraine; у тексті HUDOC номерів пунктів немає — пункт зіставлено за змістом)'
            sprava_ukr = sprava_ukr or H.nazva_ukr(tr_itemid)
        if not ukr:
            inshi = [t["itemid"] for t in trs]
            if e.get("vlasnyi"):
                ukr, tr_status = e["vlasnyi"].strip(), VLASNYI + (f'; є переклад без статусу офіційного: {", ".join(inshi)}' if inshi else "")
            else:
                problemy.append(f'{e["id"]}: немає перекладу Мін\'юсту і власного перекладу')
        apps = [a for a in (row["zaiavy"] or "").split(";") if a]
        rez.append({
            "id": e["id"], "tema": e["tema"], "pidtema": e["pidtema"], "stattia": e["stattia"], "teza": e["teza"],
            "sprava_ukr": sprava_ukr, "sprava_en": re.sub(r"^CASE OF ", "", row["nazva"]).replace(" [Extracts]", ""),
            "zaiava": apps[0] + (" та ін." if len(apps) > 1 else "") if apps else "",
            "data": row["data"], "sklad": row["sklad"], "vazhlyvist": row["vazhlyvist"], "itemid": e["itemid"],
            "punkty": e["punkty"], "tsytata_en": tekst_punktiv(en, nn), "pereklad_itemid": tr_itemid,
            "pereklad_status": tr_status, "tsytata_ukr": ukr, "status_kartky": "зразок — на погодження",
            "dodano": "2026-12-13", "url": row["url"]})
    json.dump(rez, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kartky.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Карток: {len(rez)}"); print("\n".join(problemy) or "проблем немає")

if __name__ == "__main__":
    main()
