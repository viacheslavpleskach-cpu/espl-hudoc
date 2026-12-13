import os
import sys, sqlite3; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from hk import H
db = H.indeks_db() if not hasattr(H.indeks_db(), 'execute') else H.indeks_db()
con = db if hasattr(db, 'execute') else sqlite3.connect(db)
cols = [r[1] for r in con.execute("PRAGMA table_info(echr)")]
for ap in sys.argv[1:]:
    rows = con.execute("SELECT itemid, docname, kpdate, doctype, importance, languageisocode FROM echr WHERE appno LIKE ? AND doctype IN ('HEJUD','HEDEC','HJUDUKR','HDECUKR') ORDER BY kpdate", (f'%{ap}%',)).fetchall()
    for r in rows:
        if ap in (con.execute("SELECT appno FROM echr WHERE itemid=?", (r[0],)).fetchone()[0] or '').split(';')[0]:
            print(ap, '|', r[0], r[3], str(r[2])[:10], 'imp', r[4], '|', (r[1] or '')[:90])
