#!/usr/bin/env python3
"""MST · 6-qadam: korpusdan kengaytirish. Ko'p tilli parallel gaplarda (A daraja) turli tillardagi qarindosh so'z shakllarini topib,
ularga ham qo'sh ko'pchilik ovozini qo'llaydi. Natija: so'z shakli (qo'shimchalari bilan) -> MST juftliklari (model uchun qo'shimcha o'qitish ma'lumoti)."""
import os as _os
TT = _os.environ.get('TPC_ROOT', _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))   # ishchi katalog: public_out/ va mst_out/ shu yerda

import re, sys, time, collections, random
import pyarrow as pa, pyarrow.parquet as pq
from translit import translit, ABJAD, lower_tr, DOTLESS
from engine import consensus, nsim, unit, valid, VOW
import tagger
OUT = TT + '/mst_out'; MINL = int(sys.argv[1]) if len(sys.argv) > 1 else 6; BUDGET = float(sys.argv[2]) if len(sys.argv) > 2 else 420
t = pq.read_table(TT + '/public_out/parquet/sentences/A_gold_nway.parquet')
cols = [c for c in t.column_names if c[3:4] == '_' and c.split('_')[1] in ('Latn', 'Cyrl', 'Arab') and c not in ('eng_Latn', 'rus_Cyrl') and c not in ABJAD]
rows = [r for r in t.select(['id', 'n_turkic'] + cols).to_pylist() if (r['n_turkic'] or 0) >= MINL]
print('qatorlar:', len(rows), '| ustunlar:', len(cols)); sys.stdout.flush()
TOK = re.compile(r"[^\W\d_]+(?:[ʻʼ'’‘][^\W\d_]+)*")
cache = {}
def toks(text, col):
    lang = col.split('_')[0]; out = []
    for w in TOK.findall(text):
        k = (col, w)
        if k not in cache: cache[k] = translit(w, col).replace(' ', '').replace('-', '')
        c = cache[k]
        if 2 <= len(c) <= 28: out.append((unit(lang), c))
    return out
R = [[x for c in cols if r[c] for x in toks(r[c], c)] for r in rows]
uniq = collections.defaultdict(set)
for r in R:
    for l, c in r: uniq[l].add(c)
model, L, LAB = tagger.load_model(); pred = {}
for l, ws in uniq.items():
    ws = sorted(ws)
    for w, (m, p) in zip(ws, tagger.predict(model, L, LAB, ws, l)): pred[(l, w)] = m
print('noyob so\'z shakllari:', sum(len(v) for v in uniq.values())); sys.stdout.flush()
CLS = {**{c: 'P' for c in 'pbvf'}, **{c: 'T' for c in 'td'}, **{c: 'K' for c in 'kqgğxh'}, **{c: 'S' for c in 'sz'}, **{c: 'C' for c in 'şçcj'}, 'y': 'Y', 'n': 'N', 'ñ': 'N', 'm': 'M', 'l': 'L', 'r': 'R'}
def key(m):
    if not m: return None
    k = ('V' if m[0] in VOW else '') + ''.join(CLS.get(c, '') for c in m if c not in VOW)[:3]
    return k if len(k) >= 2 else None
acc = collections.defaultdict(collections.Counter); nset = 0; t0 = time.time(); meta = {}
for ri, r in enumerate(R):
    if time.time() - t0 > BUDGET: print('vaqt chegarasi, qator', ri); break
    g = collections.defaultdict(list)
    for l, c in set(r):
        k = key(pred.get((l, c)))
        if k: g[k].append((l, c))
    for k, its in g.items():
        if len({l for l, _ in its}) < 4: continue
        res = consensus(its)
        if not res or res['conf'] < 0.68 or len(res['mst']) < 3 or not valid(res['mst']): continue
        good = {l: w for l, w in res['forms'].items() if nsim(w, res['mst']) >= 0.72 and abs(len(w) - len(res['mst'])) <= 1}
        if len(good) < 4: continue
        nset += 1
        for l, w in good.items(): acc[(l, w)][res['mst']] += 1; meta[(l, w, res['mst'])] = max(meta.get((l, w, res['mst']), (0, 0)), (len(good), res['conf']))
out = []
for (l, w), cnt in acc.items():
    m, n = cnt.most_common(1)[0]; nl, cf = meta[(l, w, m)]
    out.append(dict(lang=l, cta=w, mst=m, n=n, n_lang=nl, conf=cf, set_id=hash((m, nl)) % 10**9))
pq.write_table(pa.Table.from_pylist(out), f'{OUT}/boot_pairs.parquet', compression='zstd')
random.seed(3); sel = [o for o in out if o['n_lang'] >= 4]; random.shuffle(sel)
pq.write_table(pa.Table.from_pylist(sel[:110000]), f'{OUT}/boot_train.parquet', compression='zstd')
print(f'to\'plamlar: {nset:,} | juftliklar: {len(out):,} | o\'qitishga: {min(len(sel),110000):,} | {time.time()-t0:.0f}s')
ex = [o for o in out if o['lang'] in ('kaz', 'tur', 'uzn', 'tat', 'kir', 'bak') and len(o['cta']) >= 7 and o['cta'] != o['mst']][200:245]
print(' '.join(f"{o['lang']}:{o['cta']}>{o['mst']}" for o in ex))
