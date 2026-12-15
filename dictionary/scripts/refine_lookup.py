#!/usr/bin/env python3
"""MST · 7c-qadam: qidiruv jadvalini qoidalar bilan aniqlashtirish.
  1) lug'atdagi aniq mos kelish (o'zak yozuvlari yoki so'z va MST shakli o'xshashligi >= 0.7)                       -> A
  2) lug'atdagi o'zak + model bergan qo'shimcha (bo'linish: qoldiq shu tilda eng ko'p so'zda uchraydigan variant);
     qo'shimcha qismi R5/R6 bo'yicha o'zakka uyg'unlashtiriladi, lab uyg'unligi yozilmaydi                           -> B (src = stem)
  3) model                                                                                                          -> C (>= 3 til bir xil shaklga keladi yoki natija lug'atdagi so'z), D
  Arab yozuvli abjad manbalar har doim E."""
import os as _os
TT = _os.environ.get('TPC_ROOT', _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))   # ishchi katalog: public_out/ va mst_out/ shu yerda

import glob, os, sys, time, json, collections, re
import pyarrow as pa, pyarrow.parquet as pq, duckdb
from translit import ABJAD, VOW, BACK
from engine import unit, nsim, HARD2SOFT, SOFT2HARD
import tagger
OUT = TT + '/mst_out'; RAW = f'{OUT}/lookup_raw'; O = f'{OUT}/lookup_ref'; os.makedirs(O, exist_ok=True)
e = pq.read_table(f'{OUT}/gold_entries.parquet').to_pandas(); p = pq.read_table(f'{OUT}/gold_pairs.parquet').to_pandas()
e['ok'] = ((e.method != 'single') & (e.n_lang >= 3)) | (e.kind == 'root')
e['prio'] = e.kind.map({'root': 3, 'concept-primary': 2, 'concept-variant': 1}).fillna(0) * 100 + e.n_lang
ek = e[e.ok].set_index('entry_id'); isroot = set(e[e.kind == 'root'].entry_id)
prim = {}
for r in e[e['rank'] == 0].itertuples(): prim.setdefault(r.src_id, (r.mst, r.gloss_en))
einfo = {r.Index: (prim.get(r.src_id, (r.mst, r.gloss_en))[0] if r.kind != 'root' else r.mst, r.gloss_en) for r in ek.itertuples()}
gold = {}
def put(k, mst, eid, pr):
    if k not in gold or pr > gold[k][2]: gold[k] = (mst, eid, pr)
for r in e[e.kind == 'root'].itertuples():                      # o'zaklar: ovoz bergan shakllarning o'zi
    for l, w in (json.loads(r.forms) if isinstance(r.forms, str) else {}).items():
        if nsim(w, r.mst) >= 0.5 and abs(len(w) - len(r.mst)) <= 2: put((l, w), r.mst, r.entry_id, r.prio)   # v0.2: hosila shakl o'zakka tushmasin (qozoqcha erteñ -> er emas)
for r in p[p.col != 'sav'].itertuples():                        # kontseptlar: so'z va MST shakli yaqin bo'lsa
    if r.entry_id in isroot or r.entry_id not in ek.index or nsim(r.cta, r.mst) < 0.72: continue
    put((unit(r.lang), r.cta), r.mst, r.entry_id, ek.at[r.entry_id, 'prio'])
single = {}                                                     # bir tilda uchraydigan so'zlar: MST shaklini model beradi, ma'no va asosiy so'z lug'atdan
es = e[~e.ok].set_index('entry_id')
for r in p[p.col != 'sav'].itertuples():
    if r.entry_id in es.index and r.cta == r.mst:
        sid = es.at[r.entry_id, 'src_id']; single.setdefault((unit(r.lang), r.cta), prim.get(sid, (None, es.at[r.entry_id, 'gloss_en'])))
head = set(ek.mst)
b = pq.read_table(f'{OUT}/boot_pairs.parquet').to_pandas(); boot = {}    # parallel gaplardan olingan juftliklar faqat modelni o'qitishda ishlatiladi (qidiruvda shovqin beradi)
print(f'lug\'at kalitlari: {len(gold):,} | korpus: {len(boot):,}'); sys.stdout.flush()
SUFV = {'a': ('a', 'e'), 'ə': ('a', 'e'), 'e': ('a', 'e'), 'ı': ('ı', 'i'), 'i': ('ı', 'i'), 'o': ('a', 'e'), 'ö': ('a', 'e'), 'u': ('u', 'ü'), 'ü': ('u', 'ü'), 'q': ('q', 'k'), 'k': ('q', 'k'), 'ğ': ('ğ', 'g'), 'g': ('ğ', 'g')}
def suffix_harm(stem, suf):
    lv = next((c for c in reversed(stem) if c in VOW), None)
    if lv is None: return suf
    i = 0 if lv in BACK else 1
    return ''.join(SUFV[c][i] if c in SUFV else c for c in suf)
model, L, LAB = tagger.load_model(); t0 = time.time(); cnt = collections.Counter()
files = sorted(glob.glob(RAW + '/*.parquet'), key=os.path.getsize)
def splits(lang, c):
    return [(ln, gold[(lang, c[:ln])]) for ln in range(3, min(len(c), 19)) if (lang, c[:ln]) in gold and len(c) - ln <= 10]
remc = collections.defaultdict(collections.Counter)             # til -> qoldiq -> so'z shakllari soni
for f in files:
    t = pq.read_table(f, columns=['lang', 'cta']).to_pydict()
    if not t['cta']: continue
    lang = t['lang'][0]; rc = remc[lang]
    for c in set(t['cta']):
        if (lang, c) in gold: continue
        for ln, _ in splits(lang, c): rc[c[ln:]] += 1
print('qoldiqlar sanaldi', f'{time.time()-t0:.0f}s'); sys.stdout.flush()
for f in files:
    col = os.path.basename(f)[:-8]; t = pq.read_table(f).to_pydict(); lang = t['lang'][0] if t['lang'] else unit(col.split('_')[0]); n = len(t['word']); rc = remc[lang]
    need = sorted({c for c, s_ in zip(t['cta'], t['src']) if s_ != 'model'})
    mo = dict(zip(need, (x[0] for x in tagger.predict(model, L, LAB, need, lang)))) if need else {}
    plan = []                                                   # har bir qator uchun qaror
    for i in range(n):
        c = t['cta'][i]; k = (lang, c); g = gold.get(k)
        if g: plan.append(('lexicon', g, 0)); continue
        st = None; bs = None
        for ln, g2 in splits(lang, c):
            rem = c[ln:]
            if rc[rem] < 10: continue
            key = (rc[rem] * (0.25 if len(rem) == 1 else 1.0), g2[2], ln)
            if bs is None or key > bs: st = (ln, g2); bs = key
        if st: plan.append(('stem', st[1], st[0]))
        elif k in boot: plan.append(('corpus', boot[k], 0))
        else: plan.append(('model', None, 0))
    needl = sorted({t['cta'][i] for i in range(n) if plan[i][0] == 'stem'})
    lab = dict(zip(needl, (x[2].split('\x1f') for x in tagger.predict(model, L, LAB, needl, lang, labels=True)))) if needl else {}
    mst, src, eid, extra = [], [], [], []
    for i in range(n):
        c = t['cta'][i]; kind, g, ln = plan[i]; ex = None
        if kind == 'lexicon': mst.append(g[0]); eid.append(g[1])
        elif kind == 'stem':
            suf = ''.join(lab[c][ln:]); suf = re.sub(r'^[tdnz]([ae])r', r'l\1r', suf); suf = re.sub(r'^((?:l[ae]r)?)t([ae]n?)$', r'\1d\2', suf)   # ko'plik va o'rin/chiqish kelishigi: bitta shakl
            mst.append(g[0] + suffix_harm(g[0], suf)); eid.append(g[1])
        elif kind == 'corpus': mst.append(g); eid.append(None)
        else:
            m_model = t['mst'][i] if t['src'][i] == 'model' else mo.get(c, c); mst.append(m_model or c); eid.append(None); ex = single.get((lang, c))
        src.append(kind); extra.append(ex); cnt[kind] += 1
    info = [einfo.get(x, (None, None)) if x else (extra[j] or (None, None)) for j, x in enumerate(eid)]
    pq.write_table(pa.table({'col': [col] * n, 'lang': [lang] * n, 'word': t['word'], 'cta': t['cta'], 'freq': t['freq'], 'mst': mst, 'src': src, 'p_model': t['p_model'], 'entry_id': eid,
                             'mst_primary': [a for a, _ in info], 'gloss_en': [b_ for _, b_ in info]}), f'{O}/{col}.parquet', compression='zstd')
print('manba bo\'yicha:', dict(cnt), f'{time.time()-t0:.0f}s'); sys.stdout.flush()
con = duckdb.connect(); con.execute("PRAGMA threads=2; PRAGMA memory_limit='3200MB'; PRAGMA temp_directory='/tmp/mst_duck_tmp'")
con.register('heads', pa.table({'mst': sorted(head)})); ab = ','.join(f"'{c}'" for c in sorted(ABJAD))
con.execute(f"CREATE TABLE sup AS SELECT mst, count(DISTINCT lang) AS n_support FROM read_parquet('{O}/*.parquet') WHERE col NOT IN ({ab}) AND length(mst) >= 3 GROUP BY mst")
con.execute(f"""COPY (SELECT r.col, r.word, r.cta, r.freq, r.mst, r.src, r.mst_primary, r.gloss_en, r.p_model, coalesce(s.n_support, 1) AS n_support, r.entry_id,
    CASE WHEN r.col IN ({ab}) THEN 'E' WHEN r.src = 'lexicon' THEN 'A' WHEN r.src IN ('stem', 'corpus') THEN 'B' WHEN (coalesce(s.n_support, 1) >= 3 OR h.mst IS NOT NULL) AND r.p_model >= 0.5 THEN 'C' ELSE 'D' END AS conf_class
    FROM read_parquet('{O}/*.parquet') r LEFT JOIN sup s USING (mst) LEFT JOIN heads h ON h.mst = r.mst ORDER BY r.col, r.freq DESC)
    TO '{OUT}/mst_lookup.parquet' (FORMAT parquet, COMPRESSION zstd, ROW_GROUP_SIZE 500000)""")
st = con.execute(f"SELECT col, conf_class, count(*) n, sum(freq) tok FROM read_parquet('{OUT}/mst_lookup.parquet') GROUP BY ALL ORDER BY col, conf_class").fetchall()
json.dump([dict(col=a, conf_class=b_, types=int(c), tokens=int(d)) for a, b_, c, d in st], open(f'{OUT}/lookup_stats.json', 'w'), indent=0)
tot = collections.Counter(); tok = collections.Counter()
for a, b_, c, d in st: tot[b_] += c; tok[b_] += d
T, K = sum(tot.values()), sum(tok.values()); print('jami so\'z shakllari:', f'{T:,}', '| tokenlar:', f'{K:,}')
for k in 'ABCDE': print(f'  {k}: shakllar {tot[k]:>9,} ({tot[k]/T:5.1%}) | matndagi ulushi {tok[k]/K:5.1%}')
bad = con.execute(f"SELECT count(*) FROM read_parquet('{OUT}/mst_lookup.parquet') WHERE mst IS NULL OR NOT regexp_full_match(mst, '[abcçdeəfgğhxıijkqlmnñoöprsştuūüvyz]+')").fetchone()[0]
print('UTA dan tashqari harfli yoki bo\'sh MST shakllari:', bad, '| fayl MB:', round(os.path.getsize(f'{OUT}/mst_lookup.parquet') / 1e6, 1))
