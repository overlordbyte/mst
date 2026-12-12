#!/usr/bin/env python3
"""z_assemble — barcha bloklarni yagona sxemaga keltirish, sifat nazorati, dublikatlarni olib tashlash,
darajalarga ajratish va Parquet + statistika yozish."""
import sys, os, json, time, shutil
import duckdb, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import *
t0 = time.time()
DB = f'{WORK}/assemble.db'
if os.path.exists(DB): os.remove(DB)
con = duckdb.connect(DB); con.execute(f"PRAGMA threads=2; PRAGMA memory_limit='3500MB'; PRAGMA temp_directory='{ROOT}/work/duck_tmp'; PRAGMA preserve_insertion_order=false")
NK = lambda c: f"trim(regexp_replace(lower({c}), '[^\\p{{L}}\\p{{N}}]+', ' ', 'g'))"
BAD = r"\x{FFFD}|[ÃÐÑ][\x{0080}-\x{00BF}]|â€"
def log(*a): print(f'[{time.time()-t0:6.0f}s]', *a, flush=True)

# --- registry ---
reg = json.load(open(REGISTRY)); rdf = pd.DataFrame([dict(source=k, **v) for k, v in reg.items()])
con.register('rdf', rdf); con.execute('CREATE TABLE reg AS SELECT * FROM rdf')

# --- mined / unverified juftliklarini keng formatga ---
def pairs_wide(group, has_score):
    cols = [r[0] for r in con.execute(f"SELECT DISTINCT c FROM (SELECT a_col c FROM read_parquet('{PAIRS}/{group}/*.parquet', union_by_name=true) UNION SELECT b_col FROM read_parquet('{PAIRS}/{group}/*.parquet', union_by_name=true))").fetchall()]
    cols = [c for c in ALL_COLS if c in cols]
    sc = 'max(score)' if has_score else 'NULL::FLOAT'
    sel = ', '.join(f"CASE WHEN a_col='{c}' THEN a_text WHEN b_col='{c}' THEN b_text END AS {c}" for c in cols)
    con.execute(f"""CREATE OR REPLACE TABLE w_{group} AS
      WITH p AS (SELECT src, a_col, a_text, {NK('a_text')} ak, b_col, b_text, {NK('b_text')} bk {', score' if has_score else ''} FROM read_parquet('{PAIRS}/{group}/*.parquet', union_by_name=true)),
           d AS (SELECT md5(a_col || '=' || ak || '|' || b_col || '=' || bk) h, any_value(a_col) a_col, any_value(b_col) b_col, min(src) src, {sc} score, any_value(a_text) a_text, any_value(b_text) b_text
                 FROM p WHERE ak <> '' AND bk <> '' AND a_col <> b_col GROUP BY 1)
      SELECT '{group}:' || substr(h, 1, 16) AS id, src AS source, score::FLOAT AS score, {sel} FROM d""")
    log(group, 'keng qatorlar:', con.execute(f'SELECT count(*) FROM w_{group}').fetchone()[0])
import glob
HAVE = {g: bool(glob.glob(f'{PAIRS}/{g}/*.parquet')) for g in ('mined', 'unverified')}
if HAVE['mined']: pairs_wide('mined', True)
if HAVE['unverified']: pairs_wide('unverified', False)

# --- barcha qatorlar ---
con.execute(f"CREATE VIEW raw_all AS SELECT * FROM read_parquet('{BLOCKS}/*.parquet', union_by_name=true)"
            + ''.join(f" UNION ALL BY NAME SELECT * FROM w_{g}" for g in ('mined', 'unverified') if HAVE[g]))
present = [r[0] for r in con.execute('DESCRIBE raw_all').fetchall()]
LC = [c for c in ALL_COLS if c in present]; TC = [c for c in LC if c in TURKIC_COLS]; PC = [c for c in LC if c in PIVOT_COLS]
iso = {}
for c in TC: iso.setdefault(iso3(c), []).append(c)
log('ustunlar:', len(LC), '| turkiy tillar (iso):', len(iso))
GRAPH = "(split_part(id, ':', 1) IN ('talks','subs','news','l10n','wikimedia','misc','mined','unverified') AND source NOT LIKE '%translatewiki%')"
SUSPECT = {'kaz_Latn', 'tat_Latn', 'uig_Latn', 'uig_Cyrl'}     # kirill/arab tilli manbalarda lotincha satr = odatda tarjima qilinmagan inglizcha
def cell(c):
    e = f"CASE WHEN {c} IS NULL OR length({c}) > 2000 OR regexp_matches({c}, '{BAD}') THEN NULL"
    if c in SUSPECT: e += f" WHEN {GRAPH} THEN NULL"
    if c in TURKIC_COLS and c.endswith('_Latn') and 'eng_Latn' in LC: e += f" WHEN lower({c}) = lower(eng_Latn) THEN NULL"
    if c in TURKIC_COLS and c.endswith('_Cyrl') and 'rus_Cyrl' in LC: e += f" WHEN lower({c}) = lower(rus_Cyrl) AND length({c}) > 12 THEN NULL"
    val = f"CASE WHEN split_part(id, ':', 1) = 'l10n' THEN nullif(trim(regexp_replace(regexp_replace({c}, '^&\\s?', ''), '&(\\p{{L}})', '\\1', 'g')), '') ELSE {c} END"
    if c == 'chv_Cyrl':   # chuvash matnlarida kirill o'rniga ishlatilgan lotin harflari (ă ĕ ç ÿ) -> kirill (ӑ ӗ ҫ ӳ)
        val = f"translate({val}, 'ăĕçÿĂĔÇŸ', 'ӑӗҫӳӐӖҪӲ')"
    return e + f" ELSE {val} END AS {c}"
qc = ', '.join(cell(c) for c in LC)
con.execute(f"CREATE TABLE t0 AS SELECT id, source, score, {qc} FROM raw_all")
log('t0 (hujayra QC):', con.execute('SELECT count(*) FROM t0').fetchone()[0])

nt = ' + '.join('(' + ' OR '.join(f'{c} IS NOT NULL' for c in cs) + ')::INT' for cs in iso.values())
npv = ' + '.join(f'({c} IS NOT NULL)::INT' for c in PC)
def dupexpr(script, minlen):
    cs = [c for c in LC if c.endswith('_' + script)]
    if len(cs) < 2: return 'false'
    lst = '[' + ', '.join(f'lower({c})' for c in cs) + ']'
    return f"(len(list_filter({lst}, lambda x: x IS NOT NULL AND length(x) > {minlen})) > len(list_distinct(list_filter({lst}, lambda x: x IS NOT NULL AND length(x) > {minlen}))))"
dup = ' OR '.join(dupexpr(s, 25) for s in ('Latn', 'Cyrl', 'Arab'))
dup3 = ' OR '.join(dupexpr(s, 3) for s in ('Latn', 'Cyrl', 'Arab'))
maxtok = 'greatest(' + ', '.join(f"coalesce(len(string_split({c}, ' ')), 0)" for c in TC) + ')'
endp = ' OR '.join(f"regexp_matches(coalesce({c}, ''), '[.!?…][\"»”)]?$')" for c in TC)
sigT = "md5(concat_ws('|', " + ', '.join(f"'{c}=' || {NK(c)}" for c in TC) + '))'
sigA = "md5(concat_ws('|', " + ', '.join(f"'{c}=' || {NK(c)}" for c in LC) + '))'
con.execute(f"""CREATE TABLE t1 AS
  WITH a AS (SELECT t0.*, {nt} AS n_turkic, {npv} AS n_pivot, ({dup}) AS dupflag, ({dup3}) AS dup3, {maxtok} AS maxtok, ({endp}) AS endp FROM t0),
       b AS (SELECT a.*, r.tier AS tier0, r.domain, r.split AS split0 FROM a LEFT JOIN reg r ON r.source = split_part(a.source, '+', 1))
  SELECT *, CASE WHEN n_turkic >= 2 THEN tier0 WHEN n_turkic = 1 AND n_pivot >= 1 THEN 'F_bitext_pivot' END AS tier,
            CASE WHEN n_turkic >= 2 THEN {sigT} ELSE {sigA} END AS sig FROM b""")
log('t1:', con.execute('SELECT tier, count(*), sum(dupflag::INT) FROM t1 GROUP BY 1 ORDER BY 1').fetchall())
miss = con.execute("SELECT DISTINCT split_part(source,'+',1) FROM t1 WHERE tier0 IS NULL").fetchall()
if miss: log('DIQQAT registry yo\'q:', miss)
con.execute("""CREATE TABLE t2 AS SELECT * EXCLUDE (rn, dup3) FROM (
    SELECT *, row_number() OVER (PARTITION BY sig ORDER BY CASE substr(tier,1,1) WHEN 'A' THEN 0 WHEN 'B' THEN 1 WHEN 'C' THEN 2 WHEN 'E' THEN 3 WHEN 'D' THEN 4 ELSE 5 END, n_turkic DESC, n_pivot DESC, id) rn
    FROM t1 WHERE tier IS NOT NULL AND (NOT dupflag OR tier LIKE 'A%') AND NOT (dup3 AND tier0 LIKE 'C%')) WHERE rn = 1""")
log('t2 (dedup + nusxa filtri):', con.execute('SELECT tier, count(*) FROM t2 GROUP BY 1 ORDER BY 1').fetchall())
con.execute('DROP TABLE t0'); con.execute('DROP TABLE t1')

# --- benchmark bilan kesishuv ---
bcols = [c for c in LC]
con.execute(f"""CREATE TABLE bench AS SELECT DISTINCT col, md5({NK('text')}) h FROM (
    UNPIVOT (SELECT {', '.join(bcols)} FROM t2 WHERE split0 = 'benchmark') ON {', '.join(bcols)} INTO NAME col VALUE text) WHERE length(text) > 20""")
con.execute(f"""CREATE TABLE ov AS SELECT DISTINCT u.id FROM (
    UNPIVOT (SELECT id, {', '.join(bcols)} FROM t2 WHERE split0 <> 'benchmark') ON {', '.join(bcols)} INTO NAME col VALUE text) u
    JOIN bench b ON b.col = u.col AND b.h = md5({NK('u.text')}) WHERE length(u.text) > 20""")
log('benchmark hujayralari:', con.execute('SELECT count(*) FROM bench').fetchone()[0], '| kesishgan qatorlar:', con.execute('SELECT count(*) FROM ov').fetchone()[0])
unit = "CASE WHEN maxtok >= 5 OR (endp AND maxtok >= 2) THEN 'sentence' WHEN maxtok <= 1 THEN 'word' ELSE 'phrase' END"
con.execute(f"""CREATE TABLE S AS SELECT t2.id, tier, source, domain, {unit} AS unit,
      CASE WHEN split0 = 'benchmark' THEN 'benchmark' WHEN ov.id IS NOT NULL THEN 'benchmark_overlap' ELSE 'train' END AS split,
      n_turkic::TINYINT AS n_turkic, n_pivot::TINYINT AS n_pivot, score, {', '.join(LC)}
    FROM t2 LEFT JOIN ov ON ov.id = t2.id""")
con.execute('DROP TABLE t2')
# bo'sh ustunlarni tashlash
cnt = con.execute('SELECT ' + ', '.join(f'count({c})' for c in LC) + ' FROM S').fetchone()
keep = [c for c, n in zip(LC, cnt) if n > 0]; drop = [c for c in LC if c not in keep]
if drop:
    for c in drop: con.execute(f'ALTER TABLE S DROP COLUMN {c}')
log('yakuniy ustunlar:', len(keep), '| tashlangan bo\'sh:', drop)

# --- yozish ---
PQ = f'{OUT}/parquet/sentences'; shutil.rmtree(PQ, ignore_errors=True); os.makedirs(PQ)
tiers = [r[0] for r in con.execute('SELECT DISTINCT tier FROM S ORDER BY 1').fetchall()]
for t in tiers:
    con.execute(f"COPY (SELECT * FROM S WHERE tier = '{t}' ORDER BY source, id) TO '{PQ}/{t}.parquet' (FORMAT PARQUET, COMPRESSION ZSTD, ROW_GROUP_SIZE 100000)")
    log('yozildi', t, con.execute(f"SELECT count(*) FROM S WHERE tier='{t}'").fetchone()[0], f"{os.path.getsize(f'{PQ}/{t}.parquet')/1e6:.1f} MB")

# --- statistika ---
st = {'columns': keep, 'turkic_columns': [c for c in keep if c in TURKIC_COLS]}
st['by_tier'] = con.execute("SELECT tier, count(*) n, sum((unit='sentence')::INT) sent, sum((unit='phrase')::INT) phr, sum((unit='word')::INT) wrd, sum((split='benchmark')::INT) bench, sum((split='benchmark_overlap')::INT) ovl FROM S GROUP BY 1 ORDER BY 1").df().to_dict('records')
st['by_tier_source'] = con.execute("SELECT tier, source, count(*) n, min(n_turkic) min_t, max(n_turkic) max_t FROM S GROUP BY 1,2 ORDER BY 1, n DESC").df().to_dict('records')
st['n_turkic_hist'] = con.execute("SELECT tier, n_turkic, count(*) n FROM S GROUP BY 1,2 ORDER BY 1,2").df().to_dict('records')
st['cells_by_tier_col'] = con.execute('SELECT tier, ' + ', '.join(f'count({c}) AS {c}' for c in keep) + ' FROM S GROUP BY 1 ORDER BY 1').df().to_dict('records')
json.dump(st, open(f'{OUT}/stats_sentences.json', 'w'), ensure_ascii=False, indent=1)
# iso-darajadagi mavjudlik maskasi (N-way egri chizig'i uchun)
tk = [c for c in keep if c in TURKIC_COLS]; iso = {}
for c in tk: iso.setdefault(iso3(c), []).append(c)
isos = list(iso)
mexpr = ' + '.join(f"(({' OR '.join(c + ' IS NOT NULL' for c in cs)})::BIGINT << {i})" for i, cs in enumerate(iso.values()))
mk = con.execute(f"SELECT tier, (split = 'benchmark') bench, {mexpr} AS m, count(*) n FROM S WHERE n_turkic >= 2 GROUP BY 1,2,3").df()
mk.to_parquet(f'{WORK}/masks.parquet'); json.dump(isos, open(f'{WORK}/mask_isos.json', 'w'))
log('TAYYOR. Jami qatorlar:', con.execute('SELECT count(*) FROM S').fetchone()[0])
con.close()
