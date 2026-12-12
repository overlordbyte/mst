#!/usr/bin/env python3
"""MST · 4-qadam: datasetdagi har bir turkiy til-yozuv ustunidan so'z shakllari va chastotalarini ajratish (DuckDB)."""
import os as _os
TT = _os.environ.get('TPC_ROOT', _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))   # ishchi katalog: public_out/ va mst_out/ shu yerda

import duckdb, glob, os, sys, time, json
SRC = sorted(glob.glob(TT + '/public_out/parquet/sentences/*.parquet')); OUT = TT + '/mst_out/vocab'
con = duckdb.connect(); con.execute("PRAGMA threads=2; PRAGMA memory_limit='3200MB'; PRAGMA temp_directory='/tmp/mst_duck_tmp'; PRAGMA preserve_insertion_order=false")
files = '[' + ','.join(f"'{f}'" for f in SRC) + ']'
cols = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM read_parquet({files}, union_by_name=true)").fetchall()]
tcols = [c for c in cols if c[3:4] == '_' and c.split('_')[1] in ('Latn', 'Cyrl', 'Arab') and c not in ('eng_Latn', 'rus_Cyrl')]
DOTLESS = {'tur', 'azj', 'crh', 'gag', 'tat', 'ota'}
budget = float(sys.argv[1]) if len(sys.argv) > 1 else 540; t0 = time.time()
for c in tcols:
    o = f'{OUT}/{c}.parquet'
    if os.path.exists(o): continue
    if time.time() - t0 > budget: print('vaqt tugadi, qolganlari keyingi ishga tushirishda'); break
    lang, script = c.split('_')
    expr = f"lower(replace(replace({c}, 'İ', 'i'), 'I', 'ı'))" if (script == 'Latn' and lang in DOTLESS) else f"lower({c})"
    cls = r"[\p{L}\p{M}\x{200C}]+" if script == 'Arab' else r"[\p{L}\p{M}\x{02BB}\x{02BC}'’‘]+"
    t1 = time.time()
    con.execute(f"""COPY (SELECT w, count(*)::INTEGER AS c FROM (SELECT unnest(regexp_extract_all({expr}, '{cls.replace("'", "''")}')) AS w FROM read_parquet({files}, union_by_name=true) WHERE {c} IS NOT NULL)
                    WHERE length(w) BETWEEN 1 AND 32 GROUP BY w) TO '{o}.tmp' (FORMAT parquet, COMPRESSION zstd)""")
    os.replace(o + '.tmp', o)
    n, tok = con.execute(f"SELECT count(*), sum(c) FROM read_parquet('{o}')").fetchone()
    print(f'{c:9s} turlar={n:>9,} tokenlar={tok:>11,} {time.time()-t1:5.0f}s'); sys.stdout.flush()
print('tayyor ustunlar:', len(glob.glob(OUT + '/*.parquet')), '/', len(tcols))
