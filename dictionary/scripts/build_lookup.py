#!/usr/bin/env python3
"""MST · 7b-qadam: qidiruv jadvali. Datasetdagi har bir so'z shakli uchun MST shakli, manbasi va ishonch darajasi.

Ustuvorlik:  1) tayanch lug'at (ovoz berish bilan hisoblangan, >= 3 til yoki prototurkiy o'zak)   2) korpus to'plami (>= 4 tilli parallel gaplarda ovoz berilgan)
             3) neyron model.
Ishonch darajasi:  A lug'at | B korpus yoki model natijasi MST lug'atidagi so'zga teng | C model, >= 3 til bir xil MST shaklga keladi | D faqat model | E abjad yozuv (taxminiy)
"""
import os as _os
TT = _os.environ.get('TPC_ROOT', _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))   # ishchi katalog: public_out/ va mst_out/ shu yerda

import glob, os, sys, time, json, collections
import pyarrow as pa, pyarrow.parquet as pq
import duckdb
from translit import ABJAD
from engine import unit
import tagger
OUT = TT + '/mst_out'; V = f'{OUT}/vocab_cta'; O = f'{OUT}/lookup_raw'; os.makedirs(O, exist_ok=True)
budget = float(sys.argv[1]) if len(sys.argv) > 1 else 520; t0 = time.time()
e = pq.read_table(f'{OUT}/gold_entries.parquet').to_pandas(); p = pq.read_table(f'{OUT}/gold_pairs.parquet').to_pandas()
e['ok'] = ((e.method != 'single') & (e.n_lang >= 3)) | (e.kind == 'root')
e['prio'] = e.kind.map({'root': 3, 'concept-primary': 2, 'concept-variant': 1}).fillna(0) * 100 + e.n_lang
ek = e[e.ok].set_index('entry_id')
gold = {}
for r in p[p.col != 'sav'].itertuples():
    if r.entry_id not in ek.index: continue
    k = (unit(r.lang), r.cta); pr = ek.at[r.entry_id, 'prio']
    if k not in gold or pr > gold[k][2]: gold[k] = (r.mst, r.entry_id, pr)
head = set(ek.mst)
b = pq.read_table(f'{OUT}/boot_pairs.parquet').to_pandas(); boot = {(r.lang, r.cta): r.mst for r in b[b.n_lang >= 4].itertuples()}
print(f'lug\'at kalitlari: {len(gold):,} | korpus kalitlari: {len(boot):,} | MST bosh so\'zlar: {len(head):,}'); sys.stdout.flush()
model, L, LAB = tagger.load_model()
for f in sorted(glob.glob(V + '/*.parquet'), key=os.path.getsize):
    col = os.path.basename(f)[:-8]; o = f'{O}/{col}.parquet'
    if os.path.exists(o): continue
    if time.time() - t0 > budget: print('vaqt tugadi; qayta ishga tushiring'); break
    t = pq.read_table(f); words = t.column('word').to_pylist(); cta = t.column('cta').to_pylist(); freq = t.column('freq').to_pylist()
    lang = unit(col.split('_')[0]); uq = sorted(set(cta)); pred = dict(zip(uq, tagger.predict(model, L, LAB, uq, lang)))
    mst, src, pm, eid = [], [], [], []
    for c in cta:
        m, pp = pred[c]; k = (lang, c)
        if k in gold: mst.append(gold[k][0]); src.append('lexicon'); eid.append(gold[k][1])
        elif k in boot: mst.append(boot[k]); src.append('corpus'); eid.append(None)
        else: mst.append(m); src.append('model'); eid.append(None)
        pm.append(pp)
    pq.write_table(pa.table({'col': [col] * len(words), 'lang': [lang] * len(words), 'word': words, 'cta': cta, 'freq': freq, 'mst': mst, 'src': src, 'p_model': pm, 'entry_id': eid}), o + '.tmp', compression='zstd'); os.replace(o + '.tmp', o)
    print(f'{col:9s} {len(words):>9,}  {time.time()-t0:4.0f}s'); sys.stdout.flush()
done = len(glob.glob(O + '/*.parquet')); total = len(glob.glob(V + '/*.parquet')); print('tayyor:', done, '/', total)
if done == total:
    con = duckdb.connect(); con.execute("PRAGMA threads=2; PRAGMA memory_limit='3200MB'; PRAGMA temp_directory='/tmp/mst_duck_tmp'")
    con.register('heads', pa.table({'mst': sorted(head)}))
    ab = ','.join(f"'{c}'" for c in sorted(ABJAD))
    con.execute(f"""CREATE TABLE sup AS SELECT mst, count(DISTINCT lang) AS n_support FROM read_parquet('{O}/*.parquet') WHERE col NOT IN ({ab}) AND length(mst) >= 3 GROUP BY mst""")
    con.execute(f"""COPY (SELECT r.col, r.word, r.cta, r.freq, r.mst, r.src, r.p_model, coalesce(s.n_support, 1) AS n_support, r.entry_id,
        CASE WHEN r.col IN ({ab}) THEN 'E' WHEN r.src = 'lexicon' THEN 'A' WHEN r.src = 'corpus' OR h.mst IS NOT NULL THEN 'B' WHEN coalesce(s.n_support, 1) >= 3 AND r.p_model >= 0.5 THEN 'C' ELSE 'D' END AS conf_class
        FROM read_parquet('{O}/*.parquet') r LEFT JOIN sup s USING (mst) LEFT JOIN heads h ON h.mst = r.mst ORDER BY r.col, r.freq DESC)
        TO '{OUT}/mst_lookup.parquet' (FORMAT parquet, COMPRESSION zstd, ROW_GROUP_SIZE 500000)""")
    st = con.execute(f"SELECT col, conf_class, count(*) n, sum(freq) tok FROM read_parquet('{OUT}/mst_lookup.parquet') GROUP BY ALL ORDER BY col, conf_class").fetchall()
    json.dump([dict(col=a, conf_class=b_, types=int(c), tokens=int(d)) for a, b_, c, d in st], open(f'{OUT}/lookup_stats.json', 'w'), indent=0)
    tot = collections.Counter(); tok = collections.Counter()
    for a, b_, c, d in st: tot[b_] += c; tok[b_] += d
    T, K = sum(tot.values()), sum(tok.values())
    print('jami so\'z shakllari:', f'{T:,}', '| tokenlar:', f'{K:,}')
    for k in 'ABCDE': print(f'  {k}: shakllar {tot[k]:>9,} ({tot[k]/T:5.1%}) | matndagi ulushi {tok[k]/K:5.1%}')
    print('fayl hajmi MB:', round(os.path.getsize(f'{OUT}/mst_lookup.parquet') / 1e6, 1))
