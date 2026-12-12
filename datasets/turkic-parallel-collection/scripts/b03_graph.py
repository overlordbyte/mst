#!/usr/bin/env python3
"""b03 — juftlik korpuslaridan ko'p tilli qatorlar yasash.
Tugun = (ustun, normalizatsiya qilingan gap). Qirra = hizalangan juftlik (og'irligi = uchrashlar soni).
1) o'zaro ko'pchilik filtri (har ikki tomondan ulush >= 0.5);
2) cheklangan union-find: ikki komponent faqat umumiy til ustuni bo'lmasa birlashtiriladi
   (ya'ni bitta qatorda har til uchun faqat bitta gap).  Natija: work/blocks/graph_<guruh>.parquet"""
import sys, os, time
import numpy as np, duckdb, pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(__file__))
from common import *

def run(group, min_share=0.5):
    t0 = time.time()
    con = duckdb.connect(f'{WORK}/duck_{group}.db'); con.execute(f"PRAGMA threads=2; PRAGMA memory_limit='3GB'; PRAGMA temp_directory='{ROOT}/work/duck_tmp'")
    NK = lambda c: f"trim(regexp_replace(lower({c}), '[^\\p{{L}}\\p{{N}}]+', ' ', 'g'))"
    con.execute(f"""CREATE OR REPLACE TABLE p AS SELECT src, a_col, a_text, {NK('a_text')} ak, b_col, b_text, {NK('b_text')} bk
                    FROM read_parquet('{PAIRS}/{group}/*.parquet', union_by_name=true)""")
    con.execute("DELETE FROM p WHERE ak='' OR bk='' OR ak IS NULL OR bk IS NULL")
    npairs = con.execute('SELECT count(*) FROM p').fetchone()[0]
    con.execute("""CREATE OR REPLACE TABLE nodes AS
        SELECT (row_number() OVER (ORDER BY col, key) - 1)::INTEGER AS id, col, key, text FROM (
          SELECT col, key, arg_max(text, cnt) AS text FROM (
            SELECT col, key, text, count(*) cnt FROM (SELECT a_col col, ak key, a_text text FROM p UNION ALL SELECT b_col, bk, b_text FROM p) GROUP BY ALL)
          GROUP BY col, key)""")
    con.execute("""CREATE OR REPLACE TABLE e0 AS
        SELECT least(na.id, nb.id) u, greatest(na.id, nb.id) v, count(*)::INTEGER w, string_agg(DISTINCT p.src, '+' ORDER BY p.src) srcs
        FROM p JOIN nodes na ON na.col=p.a_col AND na.key=p.ak JOIN nodes nb ON nb.col=p.b_col AND nb.key=p.bk
        WHERE na.id <> nb.id GROUP BY ALL""")
    con.execute(f"""CREATE OR REPLACE TABLE e AS
        WITH x AS (SELECT e0.*, nu.col cu, nv.col cv FROM e0 JOIN nodes nu ON nu.id=e0.u JOIN nodes nv ON nv.id=e0.v WHERE nu.col <> nv.col),
             y AS (SELECT *, sum(w) OVER (PARTITION BY u, cv) su, sum(w) OVER (PARTITION BY v, cu) sv FROM x)
        SELECT u, v, w, srcs, (cu IN ('eng_Latn','rus_Cyrl') OR cv IN ('eng_Latn','rus_Cyrl')) piv FROM y
        WHERE w >= {min_share}*su AND w >= {min_share}*sv ORDER BY w DESC, piv DESC, u, v""")
    nn = con.execute('SELECT count(*) FROM nodes').fetchone()[0]
    cols = [r[0] for r in con.execute('SELECT col FROM nodes ORDER BY id').fetchall()]
    mask = [COL_BIT[c] for c in cols]; del cols
    ed = con.execute('SELECT u, v FROM e').fetchnumpy(); U = ed['u'].tolist(); V = ed['v'].tolist(); ne = len(U)
    parent = list(range(nn)); acc = bytearray(ne)
    for i in range(ne):
        a = U[i]; b = V[i]
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        while parent[b] != b:
            parent[b] = parent[parent[b]]; b = parent[b]
        if a == b: acc[i] = 1; continue
        if mask[a] & mask[b]: continue          # umumiy til ustuni bor -> ziddiyat, birlashtirilmaydi
        if a < b: parent[b] = a; mask[a] |= mask[b]
        else: parent[a] = b; mask[b] |= mask[a]
        acc[i] = 1
    root = np.empty(nn, dtype=np.int32)
    for i in range(nn):
        a = i
        while parent[a] != a: a = parent[a]
        root[i] = a
    con.register('rt', pa.table({'id': pa.array(np.arange(nn, dtype=np.int32)), 'root': pa.array(root)}))
    con.register('ac', pa.table({'u': pa.array(np.asarray(U, dtype=np.int32)), 'v': pa.array(np.asarray(V, dtype=np.int32)), 'acc': pa.array(np.frombuffer(acc, dtype=np.uint8))}))
    present = [r[0] for r in con.execute('SELECT DISTINCT col FROM nodes').fetchall()]
    present = [c for c in ALL_COLS if c in present]
    sel = ', '.join(f"max(CASE WHEN n.col='{c}' THEN n.text END) AS {c}" for c in present)
    con.execute(f"""CREATE OR REPLACE TABLE rows AS
        WITH s AS (SELECT rt.root, string_agg(DISTINCT x.s, '+' ORDER BY x.s) source FROM
                     (SELECT ac.u, unnest(string_split(e.srcs, '+')) s FROM ac JOIN e ON e.u=ac.u AND e.v=ac.v WHERE ac.acc=1) x JOIN rt ON rt.id=x.u GROUP BY rt.root),
             r AS (SELECT rt.root, count(*) nn, md5(string_agg(n.col || '=' || n.key, '|' ORDER BY n.col)) h, {sel}
                   FROM nodes n JOIN rt ON rt.id=n.id GROUP BY rt.root HAVING count(*) >= 2)
        SELECT '{group}:' || substr(r.h, 1, 16) AS id, s.source, {', '.join('r.' + c for c in present)} FROM r JOIN s ON s.root=r.root""")
    con.execute(f"COPY rows TO '{BLOCKS}/graph_{group}.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)")
    tk = [c for c in present if c in TURKIC_COLS]
    ntexpr = ' + '.join(f"({c} IS NOT NULL)::INT" for c in tk)
    # til (iso3) bo'yicha sanash uchun
    by_iso = {}
    for c in tk: by_iso.setdefault(iso3(c), []).append(c)
    nlexpr = ' + '.join('(' + ' OR '.join(f'{c} IS NOT NULL' for c in cs) + ')::INT' for cs in by_iso.values())
    dist = con.execute(f"SELECT {nlexpr} nl, count(*) FROM rows GROUP BY 1 ORDER BY 1").fetchall()
    print(f'[graph] {group}: juftliklar={npairs} tugunlar={nn} qirralar(filtrdan keyin)={ne} qabul qilingan={sum(acc)} | qatorlar={sum(c for _, c in dist)} | turkiy tillar soni bo\'yicha: {dist} | {time.time()-t0:.0f}s', flush=True)
    con.close(); os.remove(f'{WORK}/duck_{group}.db')

if __name__ == '__main__':
    for g in sys.argv[1:]: run(g)
