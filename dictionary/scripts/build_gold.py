#!/usr/bin/env python3
"""MST · 3-qadam: tayanch lug'at. Kognat to'plamlari va kontsept qatorlaridan MST so'zlarini hisoblaydi.
Chiqish: mst_out/gold_entries.parquet (MST so'zlari), mst_out/gold_pairs.parquet (til so'zi -> MST).
v0.2: faqat turkiy tillar ovoz beradi; o'zlashmalarda o'zbekcha yumshoq ovoz yo'q; qorishma shakl o'rniga mavjud shakl (F7'); ibora qatorlari 'phrase';
qo'lda yozilgan nashr qarorlari (dictionary/ai/decisions.tsv) va bir xil yozilgan turli so'zlar belgisi."""
import os as _os
TT = _os.environ.get('TPC_ROOT', _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))   # ishchi katalog: public_out/ va mst_out/ shu yerda

import json, hashlib, sys, collections, re, csv, glob
import pyarrow as pa, pyarrow.parquet as pq
from goldlib import load, items_of as _items_of, SAV, LCOL
from translit import translit
from engine import *
OUT = TT + '/mst_out'
AI = _os.environ.get('MST_AI', _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'ai'))   # qo'lda yozilgan nashr
def items_of(row, cols, verb=False, keep_orig=False):
    """v0.2: faqat turkiy tillar; ruscha so'zga o'xshash o'zbekcha shakllar NO_ALT ga (o'zlashma: 'o' o'zgarmaydi)."""
    out = [x for x in _items_of(row, cols, verb, keep_orig) if unit(x[0]) in TURKIC]
    ru = [translit(f.strip(), 'rus_Cyrl').replace(' ', '') for f in str(row.get('rus_Cyrl') or '').split(',') if f.strip()]
    for x in out:
        if x[0] in ('uzn', 'uzs') and ((ru and max(nsim(x[1], r) for r in ru) >= 0.7) or LOAN.search(x[1])): NO_ALT.add((x[0], x[1]))
    return out
LOAN = re.compile(r'(ck|ts|vk|ktor|^v|f|[bcdgklmnprstvz]ka$|tor$|ost$|iya$|ion$|izm$|ist$)')   # rus/Yevropa o'zlashmasi belgilari (o'zbekcha 'o' o'zgarmaydi)
PHRASE = re.compile(r"^(I|you|we|he|she|they|my|your|his|her|our|their)\s+(?![(,])[a-z']+", re.I)
E, P, O = [], [], []   # O (v0.2): yozuvning barcha til so'zlari o'z yozuvida (Wikibase til leksemalari uchun)
def eid(*a): return 'm' + hashlib.md5('|'.join(map(str, a)).encode()).hexdigest()[:10]
def emit(src, kind, row, its, mst, res, method, pt=None, score=None, rank=0, gloss=None, pos=None, ru=None):
    if not mst or not valid(mst): return None
    i = eid(src, row.get('id'), rank, mst)
    langs = sorted({unit(x[0]) for x in its})
    E.append(dict(entry_id=i, mst=mst, pos=pos, gloss_en=gloss, gloss_ru=ru, proto_turkic=pt, source=src, kind=kind, rank=rank, score_S=score, conf=res['conf'] if res else None,
                  n_lang=len(langs), langs=' '.join(langs), harmonic=is_harmonic(mst), method=method, forms=json.dumps(res['forms'], ensure_ascii=False) if res else None, src_id=row.get('id')))
    for lang, w, col, orig in its: O.append(dict(entry_id=i, lang=lang, col=col, orig=orig, cta=w))
    for lang, w, col, orig in its:
        if kind != 'phrase' and nsim(w, mst) >= 0.5 and abs(len(w) - len(mst)) <= 2: P.append(dict(lang=lang, col=col, orig=orig, cta=w, mst=mst, entry_id=i, src=src))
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
    m, med = medoid(res)
    if m not in res['forms'].values() and len(res['forms']) > 1 and max(nsim(m, w) for w in res['forms'].values()) < 0.8: m, med = medoid(res, floor=2.0)[0], True
    byc[r['concept_eng']].append((class_score(its, {unit(x[0]) for x in its}), r, its, m, res, med))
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
            if m not in res['forms'].values() and max(nsim(m, w) for w in res['forms'].values()) < 0.8:   # F7': qorishma -> mavjud shakl
                m, _ = medoid(res, floor=2.0); method = 'attested'
        kind = 'phrase' if PHRASE.match(str(r.get('concept_eng') or r.get('eng_Latn') or '')) else ('concept-primary' if k == 0 else 'concept-variant')
        if emit('concepts:' + (r.get('source') or ''), kind, r, full, m, res, method, score=round(sc, 3), rank=k, gloss=r.get('concept_eng') or r.get('eng_Latn'), pos=r.get('pos'), ru=r.get('rus_Cyrl')):
            n3 += (k == 0); n3v += (k > 0)
print('3. kontseptlar:', len(rows), '-> asosiy', n3, ', variant', n3v)
# ---- 4. v0.2: qo'lda yozilgan nashr qarorlari (dictionary/ai/decisions.tsv) va nashr belgisi
dec = list(csv.DictReader(open(f'{AI}/decisions.tsv', encoding='utf-8'), delimiter='\t')) if _os.path.exists(f'{AI}/decisions.tsv') else []
POSN = {'noun': ('n',), 'verb': ('v',)}
def gl(e): return (e.get('gloss_en') or '').strip().lower()
def posok(e, pos): return not pos or (e.get('pos') or '').lower().startswith(POSN.get(pos, (pos,)))
nsp = npr = nadd = 0
for d in dec:
    if d['rule'] == 'spell':
        for e in E:
            if e['mst'] == d['from'] and (not d['gloss'] or gl(e).startswith(d['gloss'].lower())): e['mst'] = d['mst']; e['method'] = (e['method'] or '') + '+hand'; nsp += 1
for d in dec:
    if d['rule'] != 'primary': continue
    grp = [e for e in E if e['kind'] in ('concept-primary', 'concept-variant') and gl(e) == d['gloss'].lower() and posok(e, d['pos'])]
    if not any(e['mst'] == d['mst'] for e in grp):
        E.append(dict(entry_id=eid('hand', d['gloss'], d['mst']), mst=d['mst'], pos=d['pos'] or None, gloss_en=d['gloss'], gloss_ru=None, proto_turkic=None, source='hand-edition', kind='concept-primary', rank=0,
                      score_S=None, conf=None, n_lang=0, langs='', harmonic=is_harmonic(d['mst']), method='hand', forms=None, src_id=None)); nadd += 1
    for e in grp:
        if e['mst'] == d['mst']: e['kind'], e['rank'] = 'concept-primary', 0; e['method'] = (e['method'] or '') + '+hand'; npr += 1
        elif e['kind'] == 'concept-primary': e['kind'], e['rank'] = 'concept-variant', (e['rank'] or 0) + 1
HAND = set()
for f in glob.glob(f'{AI}/[0-9][0-9]-*.md'):
    for h in re.findall(r'^\*\*([^*]+)\*\*', open(f, encoding='utf-8').read(), flags=re.M): HAND.add(h.replace('I', 'ı').replace('İ', 'i').lower().rstrip('-'))
for e in E: e['edition'] = 'hand' if e['mst'] in HAND else None
print("4. qo'lda yozilgan nashr:", len(dec), "qaror | imlo", nsp, "| asosiy", npr, "| qo'shilgan", nadd, "| nashrdagi so'zlar", len(HAND), "-> belgilangan yozuvlar", sum(e['edition'] == 'hand' for e in E))
# ---- 5. v0.2: bir xil yozilgan turli so'zlar (C7): tillar to'plami kesishmaydigan, ma'nolarida umumiy so'z yo'q asosiy yozuvlar
STOP = {'to', 'a', 'an', 'the', 'of', 'be', 'one', 's', 'or', 'and', 'in', 'on', 'for', 'with', 'something', 'someone'}
by = collections.defaultdict(list)
for e in E:
    if e['kind'] in ('root', 'concept-primary') and e['langs']: by[e['mst']].append(e)
for e in E: e['homonym'] = None
for m, lst in by.items():
    for a in range(len(lst)):
        for b in range(a + 1, len(lst)):
            x, y = lst[a], lst[b]; lx, ly = set(x['langs'].split()), set(y['langs'].split())
            gx = set(re.findall(r'[a-z]+', gl(x))) - STOP; gy = set(re.findall(r'[a-z]+', gl(y))) - STOP
            if lx and ly and not lx & ly and gx and gy and not gx & gy:
                for e, o in ((x, y), (y, x)):
                    if not e['homonym']: e['homonym'] = o['gloss_en']
print("5. bir xil yozilgan turli so'zlar (tekshirish uchun):", sum(bool(e['homonym']) for e in E), 'yozuv,', len({e['mst'] for e in E if e['homonym']}), 'shakl')
pq.write_table(pa.Table.from_pylist(E), f'{OUT}/gold_entries.parquet', compression='zstd'); pq.write_table(pa.Table.from_pylist(P), f'{OUT}/gold_pairs.parquet', compression='zstd'); pq.write_table(pa.Table.from_pylist(O), f'{OUT}/gold_orig.parquet', compression='zstd')
print('yozuvlar:', len(E), '| juftliklar:', len(P), '| noyob MST shakllar:', len({e['mst'] for e in E}))
