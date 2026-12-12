#!/usr/bin/env python3
"""MST 2-bosqich · o'lchov: YAQINLASHUV. Bitta gapning turli tillardagi variantlari MST ga o'girilganda bir-biriga qanchalik yaqin chiqadi?
chrF (belgi n-grammalari, n=1..6, beta=2) har bir til jufti uchun hisoblanadi va o'rtachasi olinadi. Solishtirish: (a) faqat transliteratsiya, (b) MST o'giruvchi.
  python3 convergence.py            -> v0.1 qidiruv jadvali bilan (boshlang'ich daraja)"""
import os as _os
TT = _os.environ.get('TPC_ROOT', '.')   # ishchi katalog: public_out/ va mst_out/ shu yerda; MST skriptlari: dictionary/scripts

import re, sys, json, collections, itertools
import pyarrow.parquet as pq
sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', 'dictionary', 'scripts'))
from translit import translit
A = TT + '/public_out/parquet/sentences/A_gold_nway.parquet'; LK = TT + '/mst_out/lookup_ref'
COLS = ['tur_Latn', 'azj_Latn', 'uzn_Latn', 'kaz_Cyrl', 'kir_Cyrl', 'tat_Cyrl', 'bak_Cyrl', 'uig_Arab', 'tuk_Latn', 'crh_Latn']
TOK = re.compile(r"[^\W\d_]+(?:[ʻʼ'’‘][^\W\d_]+)*")
DOT = {'tur', 'azj', 'crh'}
def low(s, col): return (s.replace('İ', 'i').replace('I', 'ı') if col[:3] in DOT else s).lower()
def ngr(s, n): return collections.Counter(s[i:i + n] for i in range(len(s) - n + 1))
def chrf(a, b, N=6, beta=2.0):
    a, b = a.replace(' ', ''), b.replace(' ', ''); f = []
    for n in range(1, N + 1):
        x, y = ngr(a, n), ngr(b, n); m = sum((x & y).values()); p = m / max(sum(x.values()), 1); r = m / max(sum(y.values()), 1)
        f.append((1 + beta ** 2) * p * r / (beta ** 2 * p + r) if p + r else 0.0)
    return 100 * sum(f) / N
def measure(convert, rows):
    """convert(col, [so'zlar]) -> [MST so'zlar]; rows: [{col: gap}]"""
    sc = collections.defaultdict(list)
    for r in rows:
        out = {c: ' '.join(convert(c, [low(w, c) for w in TOK.findall(r[c])])) for c in COLS if r.get(c)}
        for a, b in itertools.combinations(sorted(out), 2): sc[(a, b)].append((chrf(out[a], out[b]) + chrf(out[b], out[a])) / 2)
    pair = {f'{a[:3]}-{b[:3]}': round(sum(v) / len(v), 1) for (a, b), v in sc.items()}
    return round(sum(pair.values()) / len(pair), 2), pair
def load_rows(n=None):
    t = pq.read_table(A, columns=['id', 'source'] + COLS).to_pylist()
    rows = [r for r in t if 'FLORES' in (r['source'] or '') and sum(1 for c in COLS if r.get(c)) >= 8]
    return rows[:n] if n else rows
if __name__ == '__main__':
    rows = load_rows(); need = collections.defaultdict(set)
    for r in rows:
        for c in COLS:
            if r.get(c): need[c].update(low(w, c) for w in TOK.findall(r[c]))
    lk = {}
    for c in COLS:
        t = pq.read_table(f'{LK}/{c}.parquet', columns=['word', 'mst']).to_pandas(); t = t[t.word.isin(need[c])]; lk[c] = dict(zip(t.word, t.mst))
    base, pb = measure(lambda c, ws: [translit(w, c).replace(' ', '') for w in ws], rows)
    mst, pm = measure(lambda c, ws: [lk[c].get(w) or translit(w, c).replace(' ', '') for w in ws], rows)
    print(f'gaplar: {len(rows)} | tillar: {len(COLS)} | juftlar: {len(pb)}')
    print(f'YAQINLASHUV (o\'rtacha chrF): faqat transliteratsiya {base} -> MST v0.1 {mst}')
    best = sorted(pm.items(), key=lambda kv: -kv[1]); print('eng yaqin juftlar:', best[:5], '| eng uzoq:', best[-5:])
    json.dump({'sentences': len(rows), 'translit_only': base, 'mst_v0.1': mst, 'pairs_translit': pb, 'pairs_mst': pm}, open('convergence_v0.1.json', 'w'), indent=1)
