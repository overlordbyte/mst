#!/usr/bin/env python3
"""z_stats — yakuniy statistika: manbalar jadvali, til qamrovi, "tillar soni vs to'liq qatorlar" egri chizig'i."""
import sys, os, json, glob
import pandas as pd, numpy as np, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(__file__))
from common import *
st = json.load(open(f'{OUT}/stats_sentences.json')); reg = json.load(open(REGISTRY))
isos = json.load(open(f'{WORK}/mask_isos.json')); mk = pd.read_parquet(f'{WORK}/masks.parquet')
NAME = {c: (en, uz, br) for c, en, uz, br in LANG_META}
iso_name = {}
for c, en, uz, br in LANG_META: iso_name.setdefault(c.split('_')[0], (en.split(' (')[0], uz.split(' (')[0], br))

def greedy(df, label, beam=60):
    """Beam search: har k uchun to'liq qatorlar soni eng ko'p bo'ladigan k ta til to'plami."""
    m = df['m'].to_numpy(dtype=np.int64); n = df['n'].to_numpy(dtype=np.int64)
    def cnt(mask): return int(n[(m & mask) == mask].sum())
    states = {0: None}; rows = []
    for k in range(1, len(isos) + 1):
        cand = {}
        for st_ in states:
            for i in range(len(isos)):
                if st_ >> i & 1: continue
                nm = st_ | (1 << i)
                if nm not in cand: cand[nm] = cnt(nm)
        cand = {a: b for a, b in cand.items() if b > 0}
        if not cand: break
        top = sorted(cand.items(), key=lambda kv: -kv[1])[:beam]
        states = dict(top); bm, bn = top[0]
        langs = [isos[i] for i in range(len(isos)) if bm >> i & 1]
        rows.append({'scope': label, 'k_langs': k, 'complete_rows': bn, 'langs': ' '.join(langs)})
    return rows
curve = []
H = mk[mk.tier.str[0].isin(list('AB'))]
curve += greedy(mk[(mk.tier.str[0] == 'A')].groupby('m', as_index=False)['n'].sum(), 'A (oltin N-way)')
curve += greedy(H.groupby('m', as_index=False)['n'].sum(), 'A+B (inson tarjimasi)')
curve += greedy(mk[mk.tier.str[0].isin(list('ABC'))].groupby('m', as_index=False)['n'].sum(), 'A+B+C (+lokalizatsiya)')
curve += greedy(mk[mk.tier.str[0].isin(list('ABCE'))].groupby('m', as_index=False)['n'].sum(), 'A+B+C+E (+shovqinli)')
curve += greedy(mk.groupby('m', as_index=False)['n'].sum(), 'hammasi (+mined)')
cv = pd.DataFrame(curve); cv.to_csv(f'{OUT}/nway_curve.csv', index=False)
# juftlik bo'yicha birga uchrash (inson tarjimasi darajalari A+B+C)
Hc = mk[mk.tier.str[0].isin(list('ABC'))].groupby('m', as_index=False)['n'].sum()
m = Hc['m'].to_numpy(dtype=np.int64); n = Hc['n'].to_numpy(dtype=np.int64)
co = pd.DataFrame(0, index=isos, columns=isos, dtype=np.int64)
for i, a in enumerate(isos):
    for j, b in enumerate(isos):
        need = (1 << i) | (1 << j); co.loc[a, b] = int(n[(m & need) == need].sum())
co.to_csv(f'{OUT}/pair_cooccurrence_human.csv')
# til qamrovi
cells = pd.DataFrame(st['cells_by_tier_col']).set_index('tier').T
cells = cells.loc[[c for c in cells.index if c in ALL_COLS]]
cells.insert(0, 'language', [NAME[c][0] if c in NAME else {'eng_Latn': 'English (pivot)', 'rus_Cyrl': 'Russian (pivot)'}[c] for c in cells.index])
cells.insert(1, 'til', [NAME[c][1] if c in NAME else {'eng_Latn': 'Ingliz (tayanch)', 'rus_Cyrl': 'Rus (tayanch)'}[c] for c in cells.index])
cells.insert(2, 'branch', [NAME[c][2] if c in NAME else 'pivot' for c in cells.index])
cells['total'] = cells[[c for c in cells.columns if c[:2] in ('A_', 'B_', 'C_', 'D_', 'E_', 'F_')]].sum(axis=1)
cells.index.name = 'column'; cells.to_csv(f'{OUT}/languages.csv')
# manbalar
bs = pd.DataFrame(st['by_tier_source'])
agg = {}
for _, r in bs.iterrows():
    for s in r['source'].split('+'):
        a = agg.setdefault(s, {'rows_total': 0, 'tiers': set()}); a['rows_total'] += int(r['n']); a['tiers'].add(r['tier'][0])
src = pd.DataFrame([dict(source=k, base_tier=v.get('tier'), rows_in_collection=agg.get(k, {}).get('rows_total', 0), tiers_present=''.join(sorted(agg.get(k, {}).get('tiers', []))),
                         domain=v.get('domain'), origin=v.get('origin'), alignment=v.get('align'), license=v.get('license'), split=v.get('split'), url=v.get('url'), note=v.get('note')) for k, v in reg.items()])
src = src[src.rows_in_collection > 0].sort_values(['base_tier', 'rows_in_collection'], ascending=[True, False]); src.to_csv(f'{OUT}/sources.csv', index=False)
bt = pd.DataFrame(st['by_tier']); bt.to_csv(f'{OUT}/tiers.csv', index=False)
print(bt.to_string(index=False)); print(); print(cv.to_string(index=False)); print(); print(cells.to_string()); print(); print(src[['source','base_tier','rows_in_collection','license']].to_string(index=False))
