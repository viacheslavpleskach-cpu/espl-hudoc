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

def punkty(itemid, nn, obriz=None, problemy=None, mitka=""):
    """Пункти для картки — через H.punkty_dlia_tsytaty (ті самі перевірки, що в hudoc.py punkt, з 0.7.0):
    пункт із дублем номера не береться; виправлений чи відокремлений номер («…).151. Фраза…» — тепер це робить
    сам розбір hudoc.py) береться з проблемою «перевірити межі»."""
    z, pr = H.punkty_dlia_tsytaty(H.tekst(itemid), nn)
    if problemy is not None:
        problemy += [f"{mitka}{itemid}: {x}" for x in pr if "у тексті немає" not in x]
    z = {n: bez_zaholovkiv(t) for n, t in z.items()}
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
        en = punkty(e["itemid"], nn, e.get("obriz"), problemy, f'{e["id"]}: оригінал ')
        if set(en) != set(nn):
            problemy.append(f'{e["id"]}: в оригіналі немає пп. {sorted(set(nn) - set(en))}')
        if e["itemid"] not in kesh_tr:   # переклад того самого акта (ECLI або дата й вид), повний за назвою (№ 16–17)
            kesh_tr[e["itemid"]] = H.pereklady_aktu(r)
        trs = kesh_tr[e["itemid"]]
        u, prychyna, akt = H.vybraty_pereklad(r, trs)
        tr_itemid = tr_status = ukr = ""; sprava_ukr = e.get("sprava_ukr", "")
        if u and u["status"] == MINIUST:
            z = punkty(u["itemid"], nn, e.get("obriz"), problemy, f'{e["id"]}: переклад ')
            if set(z) == set(nn):
                tr_itemid, tr_status, ukr = u["itemid"], f'{u["status"]} ({u["perekladach"]})', tekst_punktiv(z, nn)
                sprava_ukr = sprava_ukr or H.nazva_ukr(u["itemid"])
            else:
                problemy.append(f'{e["id"]}: у перекладі {u["itemid"]} немає пп. {sorted(set(nn) - set(z))}')
        elif not u and any(x["status"] == MINIUST for x in akt):
            problemy.append(f'{e["id"]}: переклад Мін\'юсту не обрано — {prychyna}')
        if not ukr and e.get("moj"):
            tr_itemid, ukr = e["moj"][0], e["moj"][1].strip()
            tr_status = f'{MINIUST} (Ministry of Justice of Ukraine; у тексті HUDOC номерів пунктів немає — пункт зіставлено за змістом)'
            sprava_ukr = sprava_ukr or H.nazva_ukr(tr_itemid)
        if not ukr:
            inshi = [t["itemid"] for t in akt if t["vyd"] == "повний переклад"]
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
            "dodano": e.get("dodano", "2026-12-13"), "url": row["url"]})
    json.dump(rez, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kartky.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Карток: {len(rez)}"); print("\n".join(problemy) or "проблем немає")

if __name__ == "__main__":
    main()
