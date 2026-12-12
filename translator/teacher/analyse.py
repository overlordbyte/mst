#!/usr/bin/env python3
"""MST 2-bosqich · M2: datasetdagi so'z shakllarini Apertium tahlilchilari bilan tahlil qilish (pyhfst). Natija: teacher/an/<col>.parquet (word, freq, an)."""
import os as _os
TT = _os.environ.get('TPC_ROOT', '.')   # ishchi katalog: public_out/, mst_out/ va teacher/ shu yerda; MST skriptlari: dictionary/scripts

import os, glob, sys, time, re, io, contextlib
import pyarrow as pa, pyarrow.parquet as pq, pyhfst
V = TT + '/mst_out/vocab'; ROOT = os.path.expanduser('~/.turkicnlp/models'); O = TT + '/teacher/an'; os.makedirs(O, exist_ok=True)
TOP = int(sys.argv[1]) if len(sys.argv) > 1 else 50000
L = [('tur', 'tur_Latn'), ('uzb', 'uzn_Latn'), ('kaz', 'kaz_Cyrl'), ('aze', 'azj_Latn'), ('tat', 'tat_Cyrl'), ('kir', 'kir_Cyrl'), ('uig', 'uig_Arab'), ('bak', 'bak_Cyrl'), ('tuk', 'tuk_Latn'), ('crh', 'crh_Latn'),
     ('kaa', 'kaa_Latn'), ('chv', 'chv_Cyrl'), ('sah', 'sah_Cyrl'), ('tyv', 'tyv_Cyrl'), ('kum', 'kum_Cyrl'), ('krc', 'krc_Cyrl'), ('gag', 'gag_Latn'), ('nog', 'nog_Cyrl'), ('kjh', 'kjh_Cyrl'), ('alt', 'alt_Cyrl')]
def analyser(lang):
    fs = [f for f in glob.glob(f'{ROOT}/{lang}/**/*automorf*.hfst', recursive=True) if 'guess' not in f]
    if not fs:
        import turkicnlp
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            try: turkicnlp.download(lang, processors=['morph'])
            except Exception: pass
        fs = [f for f in glob.glob(f'{ROOT}/{lang}/**/*automorf*.hfst', recursive=True) if 'guess' not in f]
    fs = sorted(fs, key=lambda f: ('@' in os.path.basename(f), len(f)))
    return pyhfst.HfstInputStream(fs[0]).read() if fs else None
if __name__ == '__main__':
    extra = {}
    try:
        sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'eval')); import convergence as C
        for r in C.load_rows():
            for c in C.COLS:
                if r.get(c): extra.setdefault(c, set()).update(C.low(w, c) for w in C.TOK.findall(r[c]))
    except Exception as e: print('FLORES so\'zlari qo\'shilmadi:', repr(e)[:100])
    t0 = time.time()
    for lang, col in L:
        if os.path.exists(f'{O}/{col}.parquet') and '--force' not in sys.argv: continue
        tr = analyser(lang)
        if tr is None: print(lang, 'tahlilchi yo\'q'); continue
        t = pq.read_table(f'{V}/{col}.parquet').to_pandas().sort_values('c', ascending=False); fr = dict(zip(t.w, t.c))
        top = set(t.w[:TOP]); ws = list(t.w[:TOP]) + [w for w in extra.get(col, ()) if w not in top]
        an = []
        for w in ws:
            try: r = tr.lookup(w)
            except Exception: r = []
            if not r and w[:1].islower():
                try: r = tr.lookup(w[:1].upper() + w[1:])
                except Exception: r = []
            an.append('\t'.join(x[0] for x in r[:10]))
        pq.write_table(pa.table({'word': ws, 'freq': [int(fr.get(w, 0)) for w in ws], 'an': an}), f'{O}/{col}.parquet', compression='zstd')
        print(f'{col} {len(ws)} so\'z, tahlil qilingan {sum(1 for a in an if a)/len(ws):.0%}, {time.time()-t0:.0f}s'); sys.stdout.flush()
