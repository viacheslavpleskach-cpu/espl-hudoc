import os, re, sys, json, collections, glob
sys.path.insert(0, os.environ.get('SDI', '/home/claude/sdi-tools'))
import vrp_vidkryti_dani as V
D = sorted(glob.glob(os.path.expanduser('~/.cache/vrp_od/teksty_decisions_*')))[-1]   # тексти розпаковує vrp_vidkryti_dani.py --teksty
for f in os.listdir(D):
    if f.endswith('.doc'):
        q = os.path.join(D, '.soffice', f[:-4] + '.txt'); tp = os.path.join(D, f + '.txt')
        if os.path.exists(q) and not os.path.exists(tp):
            open(tp, 'w').write(open(q, encoding='utf-8', errors='ignore').read())
out = {}
for f in sorted(os.listdir(D)):
    if f.endswith('.txt') or f.startswith('.'): continue
    t = V.to_text(os.path.join(D, f))
    out[f] = re.sub(r'\s+', ' ', t)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vrp_texts.json'), 'w'), ensure_ascii=False)
print(len(out), sum(1 for v in out.values() if len(v) > 500))
