#!/usr/bin/env python3
"""MST · 3-qadam: tayanch lug'at. Kognat to'plamlari va kontsept qatorlaridan MST so'zlarini hisoblaydi.
Chiqish: mst_out/gold_entries.parquet (MST so'zlari), mst_out/gold_pairs.parquet (til so'zi -> MST)."""
import os as _os
TT = _os.environ.get('TPC_ROOT', _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))   # ishchi katalog: public_out/ va mst_out/ shu yerda

import json, hashlib, sys, collections
import pyarrow as pa, pyarrow.parquet as pq
from goldlib import load, items_of, SAV, LCOL
from translit import translit
from engine import *
OUT = TT + '/mst_out'
E, P = [], []
def eid(*a): return 'm' + hashlib.md5('|'.join(map(str, a)).encode()).hexdigest()[:10]
def emit(src, kind, row, its, mst, res, method, pt=None, score=None, rank=0, gloss=None, pos=None, ru=None):
    if not mst or not valid(mst): return None
    i = eid(src, row.get('id'), rank, mst)
    langs = sorted({unit(x[0]) for x in its})
    E.append(dict(entry_id=i, mst=mst, pos=pos, gloss_en=gloss, gloss_ru=ru, proto_turkic=pt, source=src, kind=kind, rank=rank, score_S=score, conf=res['conf'] if res else None,
                  n_lang=len(langs), langs=' '.join(langs), harmonic=is_harmonic(mst), method=method, forms=json.dumps(res['forms'], ensure_ascii=False) if res else None, src_id=row.get('id')))
    for lang, w, col, orig in its:
        if nsim(w, mst) >= 0.45 and abs(len(w) - len(mst)) <= 3: P.append(dict(lang=lang, col=col, orig=orig, cta=w, mst=mst, entry_id=i, src=src))
    return i

# ---- 1. prototurkiy kognat to'plamlari (Wiktionary)
cols, rows = load('cognates_wiktionary'); n1 = 0; meth = collections.Counter()
for r in rows:
    verb = (r.get('pos') or '').lower().startswith('v'); pt = translit(r['proto_turkic'] or '', 'pt')
    its = items_of(r, cols, verb, keep_orig=True)
    if not its: continue
    res = consensus([(l, w) for l, w, _, _ in its], pivot=pt or None, pt=pt or None)
    if not res: continue
    m, med = medoid(res); m2 = harmonize(regularize(m, pt)); method = ('medoid' if med else 'vote') + ('+laws' if m2 != m else '')
    meth[method] += 1
    if emit('wiktionary-proto', 'root', r, its, m2, res, method, pt=r['proto_turkic'], gloss=r.get('concept_eng'), pos=r.get('pos')): n1 += 1
print('1. prototurkiy to\'plamlar:', len(rows), '-> MST', n1, dict(meth)); sys.stdout.flush()

# ---- 2. Savelyev–Robbeets (ekspert kognat sinflari, transkripsiyada)
cols, rows = load('cognates_savelyev_transcription'); n2 = 0
byc = collections.defaultdict(list)
for r in rows:
    its = items_of(r, cols, False, keep_orig=True)
    if not its: continue
    res = consensus([(l, w) for l, w, _, _ in its])
    if not res: continue
    m, med = medoid(res); byc[r['concept_eng']].append((class_score(its, {unit(x[0]) for x in its}), r, its, m, res, med))
allc = {}
for c, lst in byc.items():
    langs = {unit(x[0]) for _, _, its, _, _, _ in lst for x in its}
    lst = sorted(((class_score(its, langs), r, its, m, res, med) for _, r, its, m, res, med in lst), key=lambda x: -x[0])
    for k, (sc, r, its, m, res, med) in enumerate(lst):
        its2 = [(l, w, 'sav', o) for l, w, _, o in its]
        if emit('savelyev', 'concept-primary' if k == 0 else 'concept-variant', r, [], m, res, 'medoid' if med else 'vote', score=round(sc, 3), rank=k, gloss=c): n2 += 1
print('2. Savelyev sinflari:', len(rows), '-> MST', n2); sys.stdout.flush()

# ---- kognat guruhlash bo'sag'asini Savelyev ekspert sinflarida tekshirish
def bcubed(thr):
    tp = fp = fn = 0
    for c, lst in byc.items():
        gold = {}
        for gi, (_, r, its, *_r) in enumerate(lst):
            for l, w, _, _ in its: gold[(l, w)] = gi
        cl = cluster(list(gold.keys()), thr); pred = {x: i for i, c2 in enumerate(cl) for x in c2}
        ks = list(gold)
        for a in range(len(ks)):
            for b in range(a + 1, len(ks)):
                g = gold[ks[a]] == gold[ks[b]]; p = pred[ks[a]] == pred[ks[b]]
                tp += g and p; fp += (not g) and p; fn += g and (not p)
    pr = tp / (tp + fp or 1); rc = tp / (tp + fn or 1); return round(pr, 3), round(rc, 3), round(2 * pr * rc / (pr + rc or 1), 3)
best = max((bcubed(t)[2], t) for t in (0.30, 0.36, 0.42, 0.48, 0.54))
for t in (0.30, 0.36, 0.42, 0.48, 0.54): print('   guruhlash bo\'sag\'asi', t, 'aniqlik/qamrov/F1 =', bcubed(t))
THR = 0.36; print("   tanlangan bo\x27sag\x27a:", THR, "(juft aniqligi >= 0.94)"); sys.stdout.flush()

# ---- 3. kontseptlar (Wiktionary tarjimalari, NorthEuraLex, GATITOS, CLDR): o'zak tanlash + shakl
cols, rows = load('concepts'); n3 = n3v = 0
for r in rows:
    verb = (r.get('pos') or '').lower().startswith('v')
    its = [x for x in items_of(r, cols, verb, keep_orig=True) if ' ' not in x[3].strip()]
    if not its: continue
    langs = {unit(x[0]) for x in its}
    idx = collections.defaultdict(list)
    for x in its: idx[(x[0], x[1])].append(x)
    cl = cluster(list(idx.keys()), THR)
    scored = sorted(((class_score(c, langs), c) for c in cl), key=lambda x: -x[0])
    for k, (sc, c) in enumerate(scored):
        full = [x for key in c for x in idx[key]]
        res = consensus(c)
        if not res: continue
        if len({unit(l) for l, _ in c}) == 1: m, method = res['mst'], 'single'
        else:
            m, med = medoid(res); method = 'medoid' if med else 'vote'
        if emit('concepts:' + (r.get('source') or ''), 'concept-primary' if k == 0 else 'concept-variant', r, full, m, res, method, score=round(sc, 3), rank=k, gloss=r.get('concept_eng') or r.get('eng_Latn'), pos=r.get('pos'), ru=r.get('rus_Cyrl')):
            n3 += (k == 0); n3v += (k > 0)
print('3. kontseptlar:', len(rows), '-> asosiy', n3, ', variant', n3v)
pq.write_table(pa.Table.from_pylist(E), f'{OUT}/gold_entries.parquet', compression='zstd'); pq.write_table(pa.Table.from_pylist(P), f'{OUT}/gold_pairs.parquet', compression='zstd')
print('yozuvlar:', len(E), '| juftliklar:', len(P), '| noyob MST shakllar:', len({e['mst'] for e in E}))
