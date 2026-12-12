#!/usr/bin/env python3
"""z_words — so'z jadvallarini yakuniy ko'rinishga keltirish (out/parquet/words)."""
import sys, os, re, json
import pandas as pd, pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(__file__))
from common import *
WD, PQW = f'{WORK}/words', f'{OUT}/parquet/words'; os.makedirs(PQW, exist_ok=True)
rd = lambda n: pq.read_table(f'{WD}/{n}.parquet').to_pandas()
def islang(c): return bool(re.fullmatch(r'[a-z]{3}_(Latn|Cyrl|Arab|Orkh)', c))
def order(df, meta):
    lang = [c for c in df.columns if islang(c)]
    lang = [c for c in lang if df[c].notna().sum() > 0]
    o = [c for c in ALL_COLS if c in lang] + sorted([c for c in lang if c not in ALL_COLS], key=lambda c: -df[c].notna().sum())
    df = df[[c for c in meta if c in df.columns] + o]
    return df.astype(object).where(df.notna(), None)
def save(df, name):
    pq.write_table(pa.Table.from_pandas(df, preserve_index=False), f'{PQW}/{name}.parquet', compression='zstd')
    lang = [c for c in df.columns if islang(c)]
    print(f'{name}: {len(df)} qator, {len(lang)} til ustuni, {os.path.getsize(f"{PQW}/{name}.parquet")/1e6:.2f} MB'); return {'rows': len(df), 'lang_cols': len(lang)}
st = {}
cg = rd('wikt_cognates').sort_values('n_turkic', ascending=False)
st['cognates_wiktionary'] = save(order(cg, ['id', 'source', 'type', 'proto_turkic', 'concept_eng', 'pos', 'n_turkic']), 'cognates_wiktionary')
con = pd.concat([rd('northeuralex'), rd('gatitos'), rd('cldr'), rd('wikt_translations')], ignore_index=True)
st['concepts'] = save(order(con, ['id', 'source', 'type', 'concept_eng', 'gloss', 'pos', 'n_turkic']), 'concepts')
st['concepts']['by_source'] = con['source'].value_counts().to_dict()
sv = rd('savelyev_cognates'); sv = sv[sv.n_turkic >= 2].sort_values(['concept_eng', 'n_turkic'], ascending=[True, False])
pq.write_table(pa.Table.from_pandas(sv.astype(object).where(sv.notna(), None), preserve_index=False), f'{PQW}/cognates_savelyev_transcription.parquet', compression='zstd')
st['cognates_savelyev_transcription'] = {'rows': len(sv), 'lang_cols': 32}; print('cognates_savelyev_transcription:', len(sv))
wt = rd('wikititles').sort_values('n_turkic', ascending=False)
st['wiki_titles'] = save(order(wt, ['id', 'source', 'type', 'concept_eng', 'n_turkic']), 'wiki_titles')
st['wiki_titles']['n_turkic_hist'] = wt['n_turkic'].value_counts().sort_index().to_dict()
json.dump(st, open(f'{OUT}/stats_words.json', 'w'), ensure_ascii=False, indent=1, default=int)
