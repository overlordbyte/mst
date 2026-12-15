#!/usr/bin/env python3
"""MST · qidiruv sahifasi uchun ma'lumot fayllari (har til uchun eng ko'p uchraydigan so'z shakllari, lug'at, qoidalar)."""
import os as _os
TT = _os.environ.get('TPC_ROOT', _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))   # ishchi katalog: public_out/ va mst_out/ shu yerda

import json, os, duckdb, pandas as pd, pyarrow.parquet as pq
OUT = TT + '/mst_out'; REL = f'{OUT}/release'; PG = TT + '/mst_page'; os.makedirs(f'{PG}/data/w', exist_ok=True)
TOP = 30000
NAMES = {'tur_Latn': 'Turkcha', 'azj_Latn': 'Ozarbayjoncha', 'azj_Cyrl': 'Ozarbayjoncha (kirill)', 'azb_Arab': 'Janubiy ozarbayjoncha (arab)', 'tuk_Latn': 'Turkmancha', 'gag_Latn': "Gagauzcha", 'uzn_Latn': "O'zbekcha", 'uzn_Cyrl': "O'zbekcha (kirill)",
         'uzs_Arab': "Janubiy o'zbekcha (arab)", 'uig_Arab': "Uyg'urcha (arab)", 'uig_Latn': "Uyg'urcha (lotin)", 'uig_Cyrl': "Uyg'urcha (kirill)", 'kaz_Cyrl': 'Qozoqcha', 'kaz_Latn': 'Qozoqcha (lotin)', 'kir_Cyrl': "Qirg'izcha", 'kaa_Latn': 'Qoraqalpoqcha',
         'tat_Cyrl': 'Tatarcha', 'tat_Latn': 'Tatarcha (lotin)', 'bak_Cyrl': 'Boshqirdcha', 'crh_Latn': 'Qrimtatarcha', 'krc_Cyrl': 'Qorachoy-bolqorcha', 'kum_Cyrl': "Qo'miqcha", 'nog_Cyrl': "No'g'aycha", 'sah_Cyrl': 'Saxacha (yoqutcha)', 'tyv_Cyrl': 'Tuvacha',
         'kjh_Cyrl': 'Xakascha', 'alt_Cyrl': 'Oltoycha', 'chv_Cyrl': 'Chuvashcha', 'ota_Latn': 'Usmonli turkcha (lotin)', 'ota_Arab': 'Usmonli turkcha (arab)', 'slr_Latn': 'Salarcha', 'sty_Cyrl': 'Sibir tatarcha', 'cjs_Cyrl': 'Shorcha', 'dlg_Cyrl': 'Dolgancha',
         'tuk_Cyrl': 'Turkmancha (kirill)', 'kaa_Cyrl': 'Qoraqalpoqcha (kirill)', 'crh_Cyrl': 'Qrimtatarcha (kirill)', 'kaz_Arab': 'Qozoqcha (arab)', 'qxq_Arab': 'Qashqaycha', 'chg_Arab': "Chig'atoycha", 'otk_Latn': 'Qadimgi turkiy'}
con = duckdb.connect(); L = f"read_parquet('{OUT}/mst_lookup.parquet')"
cols = con.execute(f"SELECT col, count(*) n, sum(freq) t FROM {L} GROUP BY col ORDER BY t DESC").fetchall(); langs = []
for col, nn, tt in cols:
    rows = con.execute(f"SELECT word, mst, conf_class, mst_primary, gloss_en FROM {L} WHERE col = ? ORDER BY freq DESC, word LIMIT {TOP}", [col]).fetchall()
    json.dump([[w, m, c] + ([pr or '', (g or '')[:40]] if (pr or g) else []) for w, m, c, pr, g in rows], open(f'{PG}/data/w/{col}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    langs.append(dict(col=col, name=NAMES.get(col, col), forms=int(nn), tokens=int(tt), shown=len(rows)))
lex = pq.read_table(f'{REL}/MST_lexicon.parquet').to_pandas()
core = lex[(lex.kind == 'root') | ((lex.kind == 'concept-primary') & (((lex.n_lang >= 2) & (lex.method != 'single')) | (lex.edition == 'hand')))].sort_values(['n_lang', 'conf'], ascending=False)
core = core.assign(_g=core.gloss_en.fillna('').str.lower(), _r=(core.kind == 'root')).sort_values(['_r', 'n_lang', 'conf'], ascending=False).drop_duplicates(['mst', '_g']).sort_values(['n_lang', 'conf'], ascending=False)
ML = ['tur', 'azj', 'tuk', 'uzn', 'uig', 'kaz', 'kir', 'tat', 'bak', 'crh', 'kaa', 'sah', 'chv']
out = []
for r in core.itertuples():
    f = json.loads(r.forms) if isinstance(r.forms, str) else {}
    out.append([r.mst, r.gloss_en if isinstance(r.gloss_en, str) else '', r.proto_turkic if isinstance(r.proto_turkic, str) else '', r.conf, int(r.n_lang), 1 if r.kind == 'root' else 0, [f.get(l, '') for l in ML]])
json.dump({'langs': ML, 'rows': out}, open(f'{PG}/data/lex.json', 'w'), ensure_ascii=False, separators=(',', ':'))
S = json.load(open(f'{REL}/MST_stats.json')); S['langs'] = langs; S['top'] = TOP
json.dump(S, open(f'{PG}/data/stats.json', 'w'), ensure_ascii=False)
_sf = pd.read_csv(f'{REL}/MST_suffixes.csv').fillna('')   # v0.2: grammatika jadvali
json.dump([dict(name=r['name'], function=r['function'], mst_back=r['mst_back'].lstrip('-'), mst_front=r['mst_front'].lstrip('-'), conf=r['conf'], forms={l: r[l] for l in ['tur', 'azj', 'tuk', 'uzn', 'uig', 'kaz', 'kir', 'tat', 'bak', 'crh', 'kaa'] if r.get(l)}) for r in _sf.to_dict('records')], open(f'{PG}/data/suffixes.json', 'w'), ensure_ascii=False)
sl = pd.read_csv(f'{REL}/MST_sound_laws.csv').fillna(''); cr = pd.read_csv(f'{REL}/MST_correspondences.csv').fillna('')
json.dump({'laws': sl.to_dict('records'), 'corr': cr.to_dict('records')}, open(f'{PG}/data/sounds.json', 'w'), ensure_ascii=False)
sz = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(PG) for f in fs)
print('tillar:', len(langs), '| lug\'at qatorlari:', len(out), '| sahifa hajmi MB:', round(sz / 1e6, 1))
