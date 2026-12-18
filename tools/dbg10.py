import json, os
from qtext_build import norm
exp = {}
for f in sorted(os.listdir('exp')):
    if f.startswith('page_'):
        for it in json.load(open('exp/' + f))['items']:
            exp.setdefault(it['key'], []).extend([w['norm'] for w in it['words']])
res = json.load(open('reports/first_word_2.json'))
bad = [r for r in res if r['verdict'] == 'defect']
kept = []
for r in bad:
    prevtail = exp.get(r['prev'], [])[-3:]
    if r['want'] in prevtail:
        continue
    kept.append((r['key'], r['page'], r['t'], r['want'], r['hits'][:2]))
print('flagged', len(bad), '-> after removing prev-ayah-word cases:', len(kept))
for k in kept[:10]:
    print(k)
