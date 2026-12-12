#!/usr/bin/env python3
"""MST · 5-qadam: MST normallashtiruvchi neyron model (belgi darajasidagi BiGRU teglovchi).

Kirish:  til kodi + so'zning UTA transliteratsiyasi.   Chiqish: har bir kirish harfi uchun MST bo'lagi (0–3 harf) -> MST shakli.
O'qitish ma'lumoti: tayanch lug'at juftliklari (til so'zi -> ovoz berish bilan hisoblangan MST shakli) va korpusdan olingan to'plamlar.
  python3 tagger.py train [qo'shimcha_juftliklar.parquet]     python3 tagger.py apply
"""
import os as _os
TT = _os.environ.get('TPC_ROOT', _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))   # ishchi katalog: public_out/ va mst_out/ shu yerda

import sys, json, hashlib, collections, time, glob, os
import torch, torch.nn as nn
import pyarrow as pa, pyarrow.parquet as pq
from engine import nw, CTA, unit
OUT = TT + '/mst_out'; torch.set_num_threads(2); torch.manual_seed(7)
CH = {c: i + 1 for i, c in enumerate(CTA)}

def labels_for(src, tgt):
    _, path = nw(src, tgt); lab = [''] * len(src); lead = ''; last = None
    for si, tj in path:
        if si is None:
            if last is None: lead += tgt[tj]
            else: lab[last] += tgt[tj]
        else:
            lab[si] = (tgt[tj] if tj is not None else ''); last = si
    if lead and lab: lab[0] = lead + lab[0]
    return lab

class Tagger(nn.Module):
    def __init__(s, n_lang, n_lab, d=64, h=160):
        super().__init__(); s.ce = nn.Embedding(len(CH) + 1, d, padding_idx=0); s.le = nn.Embedding(n_lang, 32)
        s.rnn = nn.GRU(d + 32, h, num_layers=2, bidirectional=True, batch_first=True, dropout=0.2); s.out = nn.Linear(2 * h, n_lab)
    def forward(s, x, l):
        e = torch.cat([s.ce(x), s.le(l)[:, None, :].expand(-1, x.shape[1], -1)], -1)
        return s.out(s.rnn(e)[0])

def encode(words, langs, L):
    n = max(len(w) for w in words); x = torch.zeros(len(words), n, dtype=torch.long)
    for i, w in enumerate(words):
        x[i, :len(w)] = torch.tensor([CH[c] for c in w])
    return x, torch.tensor([L.get(l, 0) for l in langs])

def load_pairs(extra=None):
    e = pq.read_table(f'{OUT}/gold_entries.parquet', columns=['entry_id', 'method', 'n_lang', 'kind']).to_pandas().set_index('entry_id')
    p = pq.read_table(f'{OUT}/gold_pairs.parquet').to_pandas()
    p = p.join(e, on='entry_id'); p = p[(p.method != 'single') & (p.n_lang >= 3) & (p.col != 'sav')]
    rows = [(unit(r.lang), r.cta, r.mst, r.entry_id, r.kind == 'root', 1.0) for r in p.itertuples()]
    if extra:
        x = pq.read_table(extra).to_pandas()
        rows += [(unit(r.lang), r.cta, r.mst, 'x' + str(r.set_id), False, 0.6) for r in x.itertuples()]
    return rows

def train(extra=None, epochs=11):
    rows = load_pairs(extra)
    best = collections.defaultdict(collections.Counter)
    for l, c, m, eid, root, wt in rows: best[(l, c)][(m, eid, root)] += wt + (1 if root else 0)
    data = []
    for (l, c), cnt in best.items():
        (m, eid, root), _ = cnt.most_common(1)[0]
        if not c or any(ch not in CH for ch in c) or len(c) > 28: continue
        lab = labels_for(c, m)
        if max(len(x) for x in lab) > 3: continue
        data.append((l, c, m, lab, eid, root))
    lc = collections.Counter(x for d in data for x in d[3]); LAB = ['<pad>'] + [k for k, v in lc.items() if v >= 3]; LI = {k: i for i, k in enumerate(LAB)}
    data = [d for d in data if all(x in LI for x in d[3])]
    langs = sorted({d[0] for d in data}); L = {l: i + 1 for i, l in enumerate(langs)}
    test = [d for d in data if d[5] and int(hashlib.md5(d[4].encode()).hexdigest(), 16) % 10 == 0]; tr = [d for d in data if not (d[5] and int(hashlib.md5(d[4].encode()).hexdigest(), 16) % 10 == 0)]
    test_keys = {(d[0], d[1]) for d in test}; tr = [d for d in tr if (d[0], d[1]) not in test_keys]
    print(f'juftliklar: o\'qitish {len(tr):,}, sinov {len(test):,} (o\'qitishda ko\'rilmagan prototurkiy o\'zaklar) | teglar {len(LAB)} | tillar {len(langs)}'); sys.stdout.flush()
    model = Tagger(len(L) + 1, len(LAB)); opt = torch.optim.AdamW(model.parameters(), lr=2e-3, weight_decay=1e-4); lossf = nn.CrossEntropyLoss(ignore_index=0)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=3e-3, total_steps=epochs * (len(tr) // 384 + 1))
    def batches(ds, bs=384, shuffle=True):
        idx = torch.randperm(len(ds)).tolist() if shuffle else list(range(len(ds)))
        for i in range(0, len(ds), bs):
            b = [ds[j] for j in idx[i:i + bs]]; x, l = encode([d[1] for d in b], [d[0] for d in b], L)
            y = torch.zeros_like(x)
            for k, d in enumerate(b): y[k, :len(d[3])] = torch.tensor([LI[t] for t in d[3]])
            yield x, l, y, b
    def evaluate(ds):
        model.eval(); ok = collections.Counter(); tot = collections.Counter(); ident = 0
        with torch.no_grad():
            for x, l, y, b in batches(ds, 1024, False):
                pr = model(x, l).argmax(-1)
                for k, d in enumerate(b):
                    out = ''.join(LAB[t] for t in pr[k, :len(d[1])].tolist()); tot[d[0]] += 1; ok[d[0]] += (out == d[2]); ident += (d[1] == d[2])
        return ok, tot, ident
    t0 = time.time()
    for ep in range(epochs):
        model.train(); tl = 0; nb = 0
        for x, l, y, _ in batches(tr):
            opt.zero_grad(); lo = lossf(model(x, l).reshape(-1, len(LAB)), y.reshape(-1)); lo.backward(); nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); sched.step(); tl += lo.item(); nb += 1
        if ep % 3 == 2 or ep == epochs - 1:
            ok, tot, ident = evaluate(test); print(f'  davr {ep+1:2d} yo\'qotish {tl/nb:.3f} | sinov aniqligi {sum(ok.values())/sum(tot.values()):.3f} (o\'zgartirmasdan: {ident/sum(tot.values()):.3f}) | {time.time()-t0:.0f}s'); sys.stdout.flush()
    ok, tot, ident = evaluate(test)
    per = {l: (round(ok[l] / tot[l], 3), tot[l]) for l in sorted(tot, key=lambda l: -tot[l]) if tot[l] >= 15}
    print('  til bo\'yicha sinov aniqligi:', ' '.join(f'{l}={a}({n})' for l, (a, n) in per.items()))
    torch.save({'state': model.state_dict(), 'L': L, 'LAB': LAB}, f'{OUT}/tagger.pt')
    json.dump({'test_acc': sum(ok.values()) / sum(tot.values()), 'identity_acc': ident / sum(tot.values()), 'n_train': len(tr), 'n_test': len(test), 'per_lang': per, 'labels': len(LAB)}, open(f'{OUT}/tagger_eval.json', 'w'), ensure_ascii=False, indent=1)

def load_model():
    ck = torch.load(f'{OUT}/tagger.pt'); m = Tagger(len(ck['L']) + 1, len(ck['LAB'])); m.load_state_dict(ck['state']); m.eval(); return m, ck['L'], ck['LAB']

def predict(model, L, LAB, words, lang, bs=4096, labels=False):
    """-> [(mst, ishonch)], ishonch = harflar ehtimolligining eng kichigi."""
    order = sorted(range(len(words)), key=lambda i: len(words[i])); res = [None] * len(words); li = L.get(unit(lang), 0)
    with torch.no_grad():
        for i in range(0, len(order), bs):
            idx = order[i:i + bs]; ws = [words[j] for j in idx]; x, _ = encode(ws, [], L) if False else (None, None)
            n = len(ws[-1]); x = torch.zeros(len(ws), n, dtype=torch.long)
            for k, w in enumerate(ws): x[k, :len(w)] = torch.tensor([CH[c] for c in w])
            pr = torch.softmax(model(x, torch.full((len(ws),), li)), -1); p, a = pr.max(-1)
            a = a.tolist(); p = p.tolist()
            for k, j in enumerate(idx):
                m = len(ws[k]); lb = [LAB[t] for t in a[k][:m]]; res[j] = (''.join(lb), round(min(p[k][:m]), 3), '\x1f'.join(lb)) if labels else (''.join(lb), round(min(p[k][:m]), 3))
    return res

if __name__ == '__main__':
    if sys.argv[1] == 'train': train(sys.argv[2] if len(sys.argv) > 2 else None)
