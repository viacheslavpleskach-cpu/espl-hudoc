import json, re, collections, os, glob
T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vrp_texts.json')))
d = json.load(open(sorted(glob.glob(os.path.expanduser('~/.cache/vrp_od/decisions_*.json')))[-1]))
org = {}
for x in d:
    for n in x.get('texts') or []:
        org[n] = x.get('authority')
rx = re.compile(r'[«"“]([^«»"“”]{2,90}?)\s+проти\s+([А-ЯІЇЄҐ][^«»"“”,;]{2,40}?)[»"”]')
cnt = collections.Counter(); docs = collections.defaultdict(set); esp = 0
for f, t in T.items():
    if re.search(r'ЄСПЛ|Європейськ\w+ суд\w* з прав людини|Європейськ\w+ Суд\w*', t): esp += 1
    seen = set()
    for m in rx.finditer(t):
        k = (re.sub(r'\s+', ' ', m.group(1)).strip(' «') + ' проти ' + m.group(2).strip()).replace('’', "'")
        if len(k) > 120: continue
        if k not in seen:
            seen.add(k); cnt[k] += 1; docs[k].add(f)
print('документів зі згадкою ЄСПЛ:', esp, 'з', len(T))
for k, v in cnt.most_common(120):
    print(v, k)
json.dump({k: sorted(v) for k, v in docs.items()}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cit_docs.json'), 'w'), ensure_ascii=False)
