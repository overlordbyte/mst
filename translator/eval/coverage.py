#!/usr/bin/env python3
"""MST 2-bosqich · tayyorgarlik: Apertium morfologik tahlilchilarining datasetdagi so'zlarni qamrashi (pyhfst bilan, sof Python)."""
import os as _os
TT = _os.environ.get('TPC_ROOT', '.')   # ishchi katalog: public_out/ va mst_out/ shu yerda; MST skriptlari: dictionary/scripts

import os, glob, json, time, sys, collections
import pyarrow.parquet as pq, turkicnlp, pyhfst
V = TT + '/mst_out/vocab'; ROOT = os.path.expanduser('~/.turkicnlp/models'); TOP = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
L = [('tur', 'tur_Latn'), ('uzb', 'uzn_Latn'), ('kaz', 'kaz_Cyrl'), ('aze', 'azj_Latn'), ('tat', 'tat_Cyrl'), ('kir', 'kir_Cyrl'), ('uig', 'uig_Arab'), ('bak', 'bak_Cyrl'), ('tuk', 'tuk_Latn'), ('crh', 'crh_Latn'),
     ('kaa', 'kaa_Latn'), ('chv', 'chv_Cyrl'), ('sah', 'sah_Cyrl'), ('tyv', 'tyv_Cyrl'), ('kjh', 'kjh_Cyrl'), ('alt', 'alt_Cyrl'), ('gag', 'gag_Latn'), ('kum', 'kum_Cyrl'), ('nog', 'nog_Cyrl'), ('krc', 'krc_Cyrl')]
res = {}; t0 = time.time()
for lang, col in L:
    if time.time() - t0 > 500: print('vaqt tugadi'); break
    try: turkicnlp.download(lang, processors=['morph'])
    except Exception as e: pass
    fs = [f for f in glob.glob(f'{ROOT}/{lang}/**/*automorf*.hfst', recursive=True) if 'guess' not in f]
    fs = sorted(fs, key=lambda f: ('@' in os.path.basename(f), len(f)))
    if not fs: print(f'{lang:4s} tahlilchi topilmadi'); res[lang] = None; continue
    try: tr = pyhfst.HfstInputStream(fs[0]).read()
    except Exception as e: print(f'{lang:4s} o\'qilmadi: {repr(e)[:80]}'); res[lang] = None; continue
    t = pq.read_table(f'{V}/{col}.parquet').to_pandas().sort_values('c', ascending=False).head(TOP)
    ok = tok = n_ok = 0; tags = collections.Counter(); t1 = time.time()
    for w, c in zip(t.w, t.c):
        try: r = tr.lookup(w)
        except Exception: r = []
        tok += c
        if r:
            ok += c; n_ok += 1; a = r[0][0]
            for tg in a.replace('+', '<+>').split('<')[1:]: tags[tg.rstrip('>')] += c
    res[lang] = dict(col=col, file=os.path.basename(fs[0]), top=len(t), types_analysed=round(n_ok / len(t), 3), tokens_analysed=round(ok / tok, 3), speed=round(len(t) / (time.time() - t1)), top_tags=[k for k, _ in tags.most_common(40)])
    print(f"{lang:4s} {col:9s} {os.path.basename(fs[0]):28s} so'z shakllari {n_ok/len(t):5.1%} | matn {ok/tok:5.1%} | {res[lang]['speed']} so'z/s"); sys.stdout.flush()
json.dump(res, open('analyser_coverage.json', 'w'), ensure_ascii=False, indent=1)
