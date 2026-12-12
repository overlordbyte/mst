#!/usr/bin/env python3
"""MST 2-bosqich · M3: o'qituvchining so'z jadvali. Datasetning repodagi qismi (A, B, C, E darajalar) uchun har bir so'z shakli -> MST (o'qituvchi natijasi).
Chiqish: teacher/words/<col>.parquet (word, mst, src). Model shu jadval bilan gaplarni MST ga o'girib o'rganadi."""
import os as _os
TT = _os.environ.get('TPC_ROOT', '.')   # ishchi katalog: public_out/, mst_out/ va teacher/ shu yerda; MST skriptlari: dictionary/scripts

import os, sys, glob, time, collections
import duckdb, pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'eval')); sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', 'dictionary', 'scripts'))
import analyse, teacher
S = TT + '/public_out/parquet/sentences'; FILES = [f for f in sorted(glob.glob(S + '/*.parquet')) if os.path.basename(f)[0] in 'ABCE']
O = TT + '/teacher/words'; os.makedirs(O, exist_ok=True); AN = TT + '/teacher/an'
con = duckdb.connect(); con.execute("PRAGMA threads=2; PRAGMA memory_limit='3000MB'")
files = '[' + ','.join(f"'{f}'" for f in FILES) + ']'
cols = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM read_parquet({files}, union_by_name=true)").fetchall()]
tcols = [c for c in cols if c[3:4] == '_' and c.split('_')[1] in ('Latn', 'Cyrl', 'Arab') and c not in ('eng_Latn', 'rus_Cyrl')]
DOT = {'tur', 'azj', 'crh', 'gag', 'tat', 'ota'}; A2C = {c: l for l, c in analyse.L}; t0 = time.time(); vocab = {}
for c in tcols:
    lang, script = c.split('_'); expr = f"lower(replace(replace({c}, 'İ', 'i'), 'I', 'ı'))" if (script == 'Latn' and lang in DOT) else f"lower({c})"
    cls = r"[\p{L}\p{M}\x{200C}]+" if script == 'Arab' else r"[\p{L}\p{M}\x{02BB}\x{02BC}'’‘]+"
    r = con.execute(f"""SELECT w, count(*) FROM (SELECT unnest(regexp_extract_all({expr}, '{cls.replace("'", "''")}')) AS w FROM read_parquet({files}, union_by_name=true) WHERE {c} IS NOT NULL) WHERE length(w) BETWEEN 1 AND 32 GROUP BY w""").fetchall()
    vocab[c] = dict(r)
print('so\'z shakllari:', sum(len(v) for v in vocab.values()), f'{time.time()-t0:.0f}s'); sys.stdout.flush()
for c in tcols:                                                  # tahlillarni to'ldirish
    old = pq.read_table(f'{AN}/{c}.parquet').to_pydict() if os.path.exists(f'{AN}/{c}.parquet') else {'word': [], 'freq': [], 'an': []}
    have = set(old['word']); new = [w for w in vocab[c] if w not in have]
    tr = analyse.analyser(A2C[c]) if (c in A2C and new) else None; an = []
    for w in new:
        r = []
        if tr is not None:
            try: r = tr.lookup(w)
            except Exception: r = []
        an.append('\t'.join(x[0] for x in r[:10]))
    pq.write_table(pa.table({'word': old['word'] + new, 'freq': [int(x) for x in old['freq']] + [int(vocab[c][w]) for w in new], 'an': old['an'] + an}), f'{AN}/{c}.parquet', compression='zstd')
print('tahlil tugadi', f'{time.time()-t0:.0f}s'); sys.stdout.flush()
UZ = dict(zip('абвгдеёжзийклмнопрстуфхцчшъьэюяўқғҳ', 'a b v g d e yo j z i y k l m n o p r s t u f x ts ch sh ʼ _ e yu ya oʻ q gʻ h'.split()))
def uz_lat(w):                                                   # o'zbek kirill -> lotin: ikkala yozuv bitta jadvaldan foydalanishi uchun
    return ''.join('ye' if (ch == 'е' and (i == 0 or w[i - 1] in 'аеёиоуэюяўъь')) else UZ.get(ch, ch) for i, ch in enumerate(w)).replace('_', '')
T = teacher.Teacher(tcols, {c: set(v) for c, v in vocab.items()}); tot = collections.Counter(); n = 0; res = {}
for c in sorted(tcols, key=lambda c: c == 'uzn_Cyrl'):
    ws = sorted(vocab[c]); T.stats = collections.Counter(); out = []; src = []; stem = []
    for w in ws:
        before = dict(T.stats); T.last_stem = None; m = T.convert(c, w); out.append(m)
        src.append(next((k.rstrip('2') for k in ('fw', 'transfer', 'lexicon', 'analysed', 'analysed2', 'fallback') if T.stats.get(k, 0) > before.get(k, 0)), 'fallback'))
        stem.append(T.last_stem if (src[-1] == 'analysed' and T.last_stem) else m)
    if c == 'uzn_Cyrl' and 'uzn_Latn' in res:                    # kirillcha so'z lotincha jadvalda bo'lsa, o'sha natija olinadi
        for i, w in enumerate(ws):
            h = res['uzn_Latn'].get(uz_lat(w))
            if h: out[i], src[i], stem[i] = h
    res[c] = dict(zip(ws, zip(out, src, stem)))
    pq.write_table(pa.table({'word': ws, 'mst': out, 'src': src, 'stem': stem}), f'{O}/{c}.parquet', compression='zstd'); n += len(ws)
    for s_, w in zip(src, ws): tot[s_] += vocab[c][w]
K = sum(tot.values()); print(f'jadval: {n:,} so\'z shakli | matndagi ulushlar:', {k: f'{v/K:.1%}' for k, v in tot.items()}, '| hajm MB:', round(sum(os.path.getsize(f) for f in glob.glob(O + '/*.parquet')) / 1e6, 1), f'{time.time()-t0:.0f}s')
