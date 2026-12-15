#!/usr/bin/env python3
"""MST · sayt (GitHub Pages) va repo uchun ma'lumotlar: til bo'yicha qidiruv Parquet fayllari (so'z bo'yicha saralangan, 5000 qatorli guruhlar),
ularning indeksi, sahifa JSON fayllari, yuklab olinadigan fayllar va standart hujjatining HTML ko'rinishi."""
import os as _os
TT = _os.environ.get('TPC_ROOT', _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))   # ishchi katalog: public_out/ va mst_out/ shu yerda

import json, os, shutil, glob, sys
import duckdb, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
OUT = TT + '/mst_out'; REL = f'{OUT}/release'; PG = TT + '/mst_page'; REPO = sys.argv[1] if len(sys.argv) > 1 else _os.environ.get('MST_REPO', '.')
VER = os.environ.get('MST_VER', '0.2'); V = f'{REPO}/dictionary/v{VER}'; ST = f'{REPO}/standard/v{VER}'; RG = 5000; TOPN = 5000
for d in (f'{V}/lookup', f'{V}/data/top', ST): os.makedirs(d, exist_ok=True)
NAMES = {'tur_Latn': 'Turkish', 'azj_Latn': 'Azerbaijani', 'azj_Cyrl': 'Azerbaijani (Cyrillic)', 'azb_Arab': 'South Azerbaijani (Arabic script)', 'tuk_Latn': 'Turkmen', 'tuk_Cyrl': 'Turkmen (Cyrillic)', 'gag_Latn': 'Gagauz', 'uzn_Latn': 'Uzbek', 'uzn_Cyrl': 'Uzbek (Cyrillic)',
         'uzs_Arab': 'Southern Uzbek (Arabic script)', 'uig_Arab': 'Uyghur (Arabic script)', 'uig_Latn': 'Uyghur (Latin)', 'uig_Cyrl': 'Uyghur (Cyrillic)', 'kaz_Cyrl': 'Kazakh', 'kaz_Latn': 'Kazakh (Latin)', 'kaz_Arab': 'Kazakh (Arabic script)', 'kir_Cyrl': 'Kyrgyz',
         'kaa_Latn': 'Karakalpak', 'kaa_Cyrl': 'Karakalpak (Cyrillic)', 'tat_Cyrl': 'Tatar', 'tat_Latn': 'Tatar (Latin)', 'bak_Cyrl': 'Bashkir', 'crh_Latn': 'Crimean Tatar', 'crh_Cyrl': 'Crimean Tatar (Cyrillic)', 'krc_Cyrl': 'Karachay-Balkar', 'kum_Cyrl': 'Kumyk',
         'nog_Cyrl': 'Nogai', 'sah_Cyrl': 'Sakha (Yakut)', 'tyv_Cyrl': 'Tuvan', 'kjh_Cyrl': 'Khakas', 'alt_Cyrl': 'Southern Altai', 'chv_Cyrl': 'Chuvash', 'ota_Latn': 'Ottoman Turkish (Latin)', 'ota_Arab': 'Ottoman Turkish (Arabic script)', 'slr_Latn': 'Salar',
         'sty_Cyrl': 'Siberian Tatar', 'cjs_Cyrl': 'Shor', 'dlg_Cyrl': 'Dolgan', 'qxq_Arab': 'Qashqai', 'chg_Arab': 'Chagatai', 'otk_Latn': 'Old Turkic'}
con = duckdb.connect(); con.execute("PRAGMA threads=2; PRAGMA memory_limit='3000MB'"); L = f"read_parquet('{OUT}/mst_lookup.parquet')"
cols = con.execute(f"SELECT col, count(*) n, sum(freq) t FROM {L} GROUP BY col ORDER BY t DESC").fetchall(); idx = []; tot = 0
for col, nn, tt in cols:
    t = con.execute(f"SELECT word, mst, conf_class, mst_primary, gloss_en, cta, src, freq, p_model, n_support FROM {L} WHERE col = ?", [col]).to_arrow_table()
    words = t.column('word').to_pylist(); order = sorted(range(len(words)), key=lambda i: words[i].encode('utf-16-be'))    # JavaScript satr taqqoslashi bilan bir xil tartib
    t = t.take(pa.array(order)); f = f'{V}/lookup/{col}.parquet'
    pq.write_table(t, f, compression='snappy', row_group_size=RG, write_statistics=False, use_dictionary=['conf_class', 'src'], data_page_size=1 << 20)
    ws = t.column('word').to_pylist(); top = sorted(range(len(ws)), key=lambda i: -t.column('freq')[i].as_py())[:TOPN] if len(ws) > TOPN else range(len(ws))
    d = t.to_pydict(); json.dump([[d['word'][i], d['mst'][i], d['conf_class'][i], d['mst_primary'][i] or '', (d['gloss_en'][i] or '')[:40]] for i in top], open(f'{V}/data/top/{col}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    idx.append(dict(col=col, name=NAMES.get(col, col), rows=len(ws), tokens=int(tt), bytes=os.path.getsize(f), first=[ws[i] for i in range(0, len(ws), RG)])); tot += os.path.getsize(f)
    print(f'{col:9s} {len(ws):>9,} rows {os.path.getsize(f)/1e6:6.1f} MB'); sys.stdout.flush()
json.dump({'row_group': RG, 'langs': idx}, open(f'{V}/lookup/index.json', 'w'), ensure_ascii=False, separators=(',', ':'))
for f in ('lex.json', 'suffixes.json', 'sounds.json'): shutil.copyfile(f'{PG}/data/{f}', f'{V}/data/{f}')
S = json.load(open(f'{REL}/MST_stats.json')); json.dump(S, open(f'{V}/data/stats.json', 'w'), ensure_ascii=False)
for f in ('MST_lexicon.parquet', 'MST_lexicon_core.csv', 'MST_evidence.parquet', f'MST_Dictionary_v{VER}.xlsx', f'MST_tagger_v{VER}.pt', 'MST_stats.json'):
    if os.path.exists(f'{REL}/{f}'): shutil.copyfile(f'{REL}/{f}', f'{V}/{f}')   # v0.2 v0.1 modelini qayta ishlatadi: MST_tagger_v0.1.pt
for f in (f'MST_standard_v{VER}.md', f'MST_grammar_v{VER}.json', 'MST_suffixes.csv', 'MST_function_words.csv', 'MST_sound_laws.csv', 'MST_correspondences.csv', 'MST_languages_weights.csv', 'README.uz.md'):
    if os.path.exists(f'{REL}/{f}'): shutil.copyfile(f'{REL}/{f}', f'{ST}/{f}')
for f in glob.glob(_os.path.dirname(_os.path.abspath(__file__)) + '/*'):
    if f.endswith(('.py', '.md')) and os.path.abspath(f) != os.path.abspath(f'{REPO}/dictionary/scripts/{os.path.basename(f)}'): shutil.copyfile(f, f'{REPO}/dictionary/scripts/{os.path.basename(f)}')
HQ = _os.environ.get('HYPARQUET_SRC', 'node_modules/hyparquet/src')
for f in glob.glob(HQ + '/*.js'):
    if os.path.basename(f) != 'node.js': shutil.copyfile(f, f'{REPO}/assets/vendor/hyparquet/{os.path.basename(f)}')
if os.path.exists(HQ + '/../LICENSE'): shutil.copyfile(HQ + '/../LICENSE', f'{REPO}/assets/vendor/hyparquet/LICENSE')
print('lookup jami MB:', round(tot / 1e6, 1), '| guruhlar:', sum(len(x['first']) for x in idx))
