#!/usr/bin/env python3
"""MST · 7a-qadam: datasetdagi barcha so'z shakllarini UTA ga o'tkazish (har ustun uchun)."""
import os as _os
TT = _os.environ.get('TPC_ROOT', _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))   # ishchi katalog: public_out/ va mst_out/ shu yerda

import glob, os, sys, time
import pyarrow as pa, pyarrow.parquet as pq
from translit import translit
V = TT + '/mst_out/vocab'; O = TT + '/mst_out/vocab_cta'; os.makedirs(O, exist_ok=True)
t0 = time.time(); budget = float(sys.argv[1]) if len(sys.argv) > 1 else 520
for f in sorted(glob.glob(V + '/*.parquet'), key=os.path.getsize):
    col = os.path.basename(f)[:-8]; o = f'{O}/{col}.parquet'
    if os.path.exists(o): continue
    if time.time() - t0 > budget: print('vaqt tugadi'); break
    t = pq.read_table(f); ws = t.column('w').to_pylist(); cs = t.column('c').to_pylist()
    cta = [translit(w, col).replace(' ', '').replace('-', '') for w in ws]
    keep = [i for i, c in enumerate(cta) if 1 <= len(c) <= 28]
    pq.write_table(pa.table({'word': [ws[i] for i in keep], 'cta': [cta[i] for i in keep], 'freq': [cs[i] for i in keep]}), o + '.tmp', compression='zstd'); os.replace(o + '.tmp', o)
    print(f'{col:9s} {len(keep):>9,} / {len(ws):>9,}  {time.time()-t0:4.0f}s'); sys.stdout.flush()
print('tayyor:', len(glob.glob(O + '/*.parquet')))
