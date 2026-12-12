#!/usr/bin/env python3
"""w02 — Wikidata sitelinks'dan turkiy Vikipediyalar maqola sarlavhalarining N-way jadvali."""
import sys, os, re
import duckdb, pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SITE = {'enwiki':'eng_Latn','ruwiki':'rus_Cyrl','trwiki':'tur_Latn','azwiki':'azj_Latn','azbwiki':'azb_Arab','uzwiki':'uzn_Latn','kkwiki':'kaz_Cyrl','kywiki':'kir_Cyrl','tkwiki':'tuk_Latn',
        'ttwiki':'tat_Cyrl','bawiki':'bak_Cyrl','ugwiki':'uig_Arab','crhwiki':'crh_Latn','cvwiki':'chv_Cyrl','sahwiki':'sah_Cyrl','kaawiki':'kaa_Latn','tyvwiki':'tyv_Cyrl','gagwiki':'gag_Latn',
        'krcwiki':'krc_Cyrl','kumwiki':'kum_Cyrl','nogwiki':'nog_Cyrl','altwiki':'alt_Cyrl','kjhwiki':'kjh_Cyrl'}
con = duckdb.connect(f'{WORK}/duck_wd.db'); con.execute(f"PRAGMA threads=2; PRAGMA memory_limit='3GB'; PRAGMA temp_directory='{ROOT}/work/duck_tmp'")
SQL_SL = r"""CREATE OR REPLACE TABLE sl AS
  SELECT s.a::BIGINT item, s.b site,
         replace(replace(replace(replace(s.c, '\''', ''''), '\"', '"'), '\\', chr(92)), '_', ' ') title
  FROM (SELECT regexp_extract(column0, '^\(\d+,(\d+),''([a-z_]+)'',''(.*)''\)[,;]?$', ['a','b','c']) s
        FROM read_csv('__F__', delim='\x01', header=false, quote='', escape='', columns={'column0':'VARCHAR'}, max_line_size=10000000)) q
  WHERE s.a <> ''"""
con.execute(SQL_SL.replace('__F__', f'{WORK}/wikidata/sitelinks.txt'))
print('sitelinks:', con.execute('SELECT count(*), count(DISTINCT item) FROM sl').fetchone(), flush=True)
print(con.execute('SELECT site, count(*) c FROM sl GROUP BY 1 ORDER BY c DESC').fetchall())
# nom fazolari (Kategoriya:, Andoza: ...) va tarjima qilinmaydigan sahifalarni tashlash; oxiridagi qavsli aniqlovchini olib tashlash
con.execute("""CREATE OR REPLACE TABLE s2 AS SELECT item, site, trim(regexp_replace(title, '\\s*\\([^()]*\\)$', '')) t, title FROM sl""")
con.execute("""CREATE OR REPLACE TABLE bad AS SELECT DISTINCT item FROM s2 WHERE regexp_matches(title, '^[\\p{L}\\p{M}]+( [\\p{L}\\p{M}]+)?:\\S')""")
tk = [s for s in SITE if s not in ('enwiki', 'ruwiki')]
con.execute(f"""CREATE OR REPLACE TABLE keep AS SELECT item FROM s2 WHERE site IN ({','.join("'" + s + "'" for s in tk)}) AND item NOT IN (SELECT item FROM bad) GROUP BY item HAVING count(DISTINCT site) >= 2""")
sel = ', '.join(f"max(CASE WHEN site='{s}' THEN t END) AS {c}" for s, c in SITE.items())
tb = con.execute(f"SELECT 'wikidata:Q' || s2.item AS id, {sel} FROM s2 JOIN keep USING (item) GROUP BY s2.item").to_arrow_table()
print('>=2 turkiy sarlavhali elementlar:', tb.num_rows, flush=True)
# skript tekshiruvi: ustun skriptiga mos kelmagan sarlavhalar (masalan kirill vikida lotincha nom) bo'shatiladi
cols = {}
for s, c in SITE.items():
    a = clean_base(tb[c])
    if c == 'chv_Cyrl':
        for x, y in zip('ăĕçÿĂĔÇŸ', 'ӑӗҫӳӐӖҪӲ'): a = pc.replace_substring(a, x, y)
    sc = detect_script(a, 0.7); want = c.split('_')[1]
    arr = np.array(a.to_pylist(), dtype=object); arr[sc != want] = None
    cols[c] = arr
import pandas as pd
df = pd.DataFrame(cols); df.insert(0, 'id', tb['id'].to_pylist())
if 'chv_Cyrl' in df: df['chv_Cyrl'] = df['chv_Cyrl'].map(lambda t: t.translate(str.maketrans('ăĕçÿĂĔÇŸ', 'ӑӗҫӳӐӖҪӲ')) if isinstance(t, str) else t)
T = [c for c in df.columns if c in TURKIC_COLS]
iso = {}
for c in T: iso.setdefault(c.split('_')[0], []).append(c)
df['n_turkic'] = sum(df[cs].notna().any(axis=1).astype(int) for cs in iso.values())
df = df[df.n_turkic >= 2]
# barcha turkiy kataklar aynan bir xil bo'lsa (masalan lotincha ism) — ma'lumot bermaydi
low = df[T].apply(lambda col: col.str.lower())
nun = low.nunique(axis=1, dropna=True)
df = df[nun >= 2].copy()
df.insert(1, 'source', 'Wikidata-sitelinks'); df.insert(2, 'type', 'wiki_title'); df.insert(3, 'concept_eng', df['eng_Latn'])
df = df[['id', 'source', 'type', 'concept_eng', 'n_turkic'] + [c for c in ALL_COLS if c in df.columns]]
df = df.astype(object).where(df.notna(), None)
pq.write_table(pa.Table.from_pandas(df, preserve_index=False), f'{WORK}/words/wikititles.parquet', compression='zstd')
print(f'[words] wikititles: {len(df)} qator; n_turkic: {df.n_turkic.value_counts().sort_index().to_dict()}')
con.close(); os.remove(f'{WORK}/duck_wd.db')
