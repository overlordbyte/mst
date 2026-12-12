#!/usr/bin/env python3
"""MST translator, student v0: trains the character-level Transformer on the output of the rule-based teacher.

Input: a sentence in any Turkic language and script, no language tag.  Output: the sentence in MST.
Training pairs are built here from the repository itself: sentences of tiers A, B, C, E of the Turkic Parallel Collection, each converted
word by word with the teacher's word table (translator/data/words), plus the word table itself as one-word examples.
FLORES-200 rows are held out for evaluation, and so are the words that occur only in them.

  python3 train.py --hours 2.5 --out /kaggle/working            (GPU; on Kaggle)
  python3 train.py --tiny --out /tmp/student_test                (CPU smoke test)
"""
import argparse, glob, json, math, os, random, sys, time, collections, itertools
import numpy as np, pyarrow.parquet as pq, regex, torch, torch.nn as nn
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'dictionary', 'scripts')); sys.path.insert(0, HERE)
from translit import translit
from model import Net, PAD, BOS, EOS, UNK, batch, translate, normalise
ap = argparse.ArgumentParser(); ap.add_argument('--hours', type=float, default=2.5); ap.add_argument('--out', default='out'); ap.add_argument('--tiny', action='store_true')
ap.add_argument('--d', type=int, default=384); ap.add_argument('--layers', type=int, default=6); ap.add_argument('--heads', type=int, default=6); ap.add_argument('--max_tokens', type=int, default=12000)
ap.add_argument('--max_len', type=int, default=256); ap.add_argument('--eval_rows', type=int, default=400); ap.add_argument('--max_steps', type=int, default=0); ap.add_argument('--peak_lr', type=float, default=7e-4)
ap.add_argument('--init', default=''); ap.add_argument('--identity', type=float, default=0.06)      # --init DIR: continue from that model (same characters); --identity: share of sentences added as MST -> MST
A = ap.parse_args(); os.makedirs(A.out, exist_ok=True)
if A.tiny: A.d, A.layers, A.heads, A.max_tokens, A.eval_rows = 96, 2, 4, 3000, 6
random.seed(1); torch.manual_seed(1); dev = 'cuda' if torch.cuda.is_available() else 'cpu'; ngpu = max(torch.cuda.device_count(), 1); A.max_tokens *= ngpu
MST_LETTERS = set('abcçdeəfgğhxıijkqlmnñoöprsştuūüvyzABCÇDEƏFGĞHXIİJKQLMNÑOÖPRSŞTUŪÜVYZ')

# ---------------------------------------------------------------- data: sentence -> MST sentence with the teacher's word table
TOK = {'Arab': regex.compile(r'[\p{L}\p{M}‌]+'), 'other': regex.compile(r"[\p{L}\p{M}ʻʼ'’‘]+")}
DOT = {'tur', 'azj', 'crh', 'gag', 'tat', 'ota'}
def low(w, col): return (w.replace('İ', 'i').replace('I', 'ı') if (col[:3] in DOT and col.endswith('Latn')) else w).lower()
def up(w): return w.replace('i', 'İ').replace('ı', 'I').upper()
WORDS = {os.path.basename(f)[:-8]: (lambda t: dict(zip(t['word'], t['mst'])))(pq.read_table(f, columns=['word', 'mst']).to_pydict()) for f in glob.glob(os.path.join(REPO, 'translator', 'data', 'words', '*.parquet'))}
hit = collections.Counter(); seen_words = collections.defaultdict(set); cur_words = []
def to_mst(text, col):
    tb = WORDS.get(col, {})
    def rep(m):
        w = m.group(); lw = low(w, col); o = tb.get(lw); hit[o is not None] += 1; cur_words.append(lw)
        if not o: o = translit(lw, col).replace(' ', '') or lw
        if w[:1] != lw[:1]: o = up(o) if (len(w) > 1 and w == w.upper() and w != w.lower()) else up(o[:1]) + o[1:]
        return o
    return TOK['Arab' if col.endswith('Arab') else 'other'].sub(rep, text)
files = sorted(f for f in glob.glob(os.path.join(REPO, 'datasets', 'turkic-parallel-collection', 'data', 'sentences', '*.parquet')) if os.path.basename(f)[0] in 'ABCE')
train, test = [], []; seen = set(); t0 = time.time()
for f in files:
    t = pq.read_table(f); cols = [c for c in t.column_names if c[3:4] == '_' and c.split('_')[1] in ('Latn', 'Cyrl', 'Arab') and c not in ('eng_Latn', 'rus_Cyrl')]
    src = t.column('source').to_pylist(); ids_ = t.column('id').to_pylist()
    if A.tiny: src, ids_ = src[:300], ids_[:300]
    for c in cols:
        for i, x in enumerate(t.column(c).to_pylist()[:len(ids_)]):
            if not x or len(x) < 2 or len(x) > A.max_len: continue
            cur_words.clear(); y = to_mst(x, c); ws = list(cur_words)
            if len(y) > A.max_len: continue
            if 'FLORES' in (src[i] or '') or (A.tiny and i < 8 and f == files[0]): test.append((ids_[i], c, x, y, ws))
            elif (c, x) not in seen: seen.add((c, x)); train.append((x, y)); seen_words[c].update(ws)
nsent = len(train); del seen
idn = [(y, y) for x, y in train if random.random() < A.identity]; train += idn                 # text that is already MST must come out unchanged
for c, tb in WORDS.items():                                   # the word table itself: one-word examples, some capitalised
    for k, (w, m) in enumerate(tb.items()):
        if A.tiny and k > 300: break
        if m and 2 <= len(w) <= 40 and w in seen_words[c]:        # words that occur only in the held-out sentences stay unseen
            train.append((w, m))
            if random.random() < 0.12: train.append((up(w[:1]) + w[1:] if c[:3] in DOT and c.endswith('Latn') else w.capitalize(), up(m[:1]) + m[1:]))
print(f'pairs: {nsent:,} sentences + {len(idn):,} MST copies + {len(train)-nsent-len(idn):,} words, held-out FLORES {len(test):,} | words found in the teacher table {hit[True]/max(sum(hit.values()),1):.3f} | {time.time()-t0:.0f}s', flush=True)
cnt = collections.Counter()
for x, y in train: cnt.update(x); cnt.update(y)
chars = json.load(open(os.path.join(A.init, 'config.json'), encoding='utf-8'))['chars'] if A.init else [c for c, n in cnt.most_common() if n >= (1 if A.tiny else 5)]; itos = ['', '', '', ''] + chars; stoi = {c: i for i, c in enumerate(itos) if i > UNK}; V = len(itos)
enc = lambda s: np.fromiter((stoi.get(ch, UNK) for ch in s), dtype=np.int16, count=len(s))
train = [(enc(x), enc(y)) for x, y in train]
cfg = dict(d=A.d, layers=A.layers, heads=A.heads, maxpos=A.max_len + 64, chars=chars, max_len=A.max_len); json.dump(cfg, open(os.path.join(A.out, 'config.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print(f'vocabulary {V} characters | encoded {time.time()-t0:.0f}s', flush=True)
def batches():
    idx = list(range(len(train))); random.shuffle(idx)
    for k in range(0, len(idx), 50000):
        ch = sorted(idx[k:k + 50000], key=lambda i: max(len(train[i][0]), len(train[i][1]))); bs = []; cur = []; mx = 0
        for i in ch:
            m = max(len(train[i][0]), len(train[i][1])) + 2
            if cur and max(mx, m) * (len(cur) + 1) > A.max_tokens: bs.append(cur); cur = []; mx = 0
            cur.append(i); mx = max(mx, m)
        if cur: bs.append(cur)
        random.shuffle(bs)
        for b in bs: yield batch([train[i][0] for i in b]), batch([train[i][1] for i in b], True)

# ---------------------------------------------------------------- training
base = Net(V, A.d, A.layers, A.heads, A.max_len + 64)
if A.init: base.load_state_dict({k: v.float() for k, v in torch.load(os.path.join(A.init, 'mst_student.pt'), map_location='cpu').items()}); print('continuing from', A.init, flush=True)
base = base.to(dev); model = nn.DataParallel(base) if ngpu > 1 else base
if ngpu > 1:                                                   # dry run on several GPUs; fall back to one if it fails
    try:
        x = torch.randint(4, V, (8 * ngpu, 40), device=dev)
        with torch.autocast(dev): l, n = model(x, x)
        (l.sum() / n.sum()).backward(); base.zero_grad(set_to_none=True)
    except Exception as e:
        print('several GPUs failed, using one:', repr(e)[:200], flush=True); model = base; A.max_tokens //= ngpu; ngpu = 1
print(f'device {dev} x{ngpu} | parameters {sum(p.numel() for p in base.parameters())/1e6:.1f}M', flush=True)
opt = torch.optim.AdamW(base.parameters(), lr=1.0, betas=(0.9, 0.98), weight_decay=0.01); warm = 200 if A.tiny else (1000 if A.init else 4000)
sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: A.peak_lr * min((s + 1) / warm, math.sqrt(warm / (s + 1))))
scaler = torch.amp.GradScaler(dev, enabled=(dev == 'cuda')); budget = (600 if A.tiny else A.hours * 3600); step = 0; t0 = time.time(); last_save = t0; log = []; stop = False; ep = 0
half = lambda: {k: (v.half() if v.is_floating_point() else v) for k, v in base.state_dict().items()}
while not stop:
    ep += 1; tl = tn = 0
    for src, tgt in batches():
        model.train(); src, tgt = src.to(dev), tgt.to(dev)
        with torch.autocast(dev, enabled=(dev == 'cuda')): loss, n = model(src, tgt)
        loss, n = loss.sum(), n.sum(); opt.zero_grad(set_to_none=True); scaler.scale(loss / n).backward(); scaler.unscale_(opt); nn.utils.clip_grad_norm_(base.parameters(), 1.0); scaler.step(opt); scaler.update(); sched.step()
        step += 1; tl += loss.item(); tn += n.item()
        if step % (20 if A.tiny else 500) == 0:
            log.append((step, round(tl / tn, 4), round((time.time() - t0) / 60, 1))); print(f'epoch {ep} step {step} loss/char {tl/tn:.4f} {(time.time()-t0)/60:.1f} min', flush=True); tl = tn = 0
        if time.time() - last_save > 1800: torch.save(half(), os.path.join(A.out, 'mst_student.pt')); last_save = time.time()
        if time.time() - t0 > budget or (A.max_steps and step >= A.max_steps) or (A.tiny and not A.max_steps and step >= 60): stop = True; break
torch.save(half(), os.path.join(A.out, 'mst_student.pt'))

# ---------------------------------------------------------------- evaluation on held-out FLORES-200
W = regex.compile(r"[^\W\d_]+(?:[ʻʼ'’‘][^\W\d_]+)*"); norm = lambda s: ' '.join(W.findall(s.replace('İ', 'i').replace('I', 'ı').lower()))
def ngr(s, n): return collections.Counter(s[i:i + n] for i in range(len(s) - n + 1))
def chrf(a, b, N=6, beta=2.0):
    a, b = a.replace(' ', ''), b.replace(' ', ''); f = []
    for n in range(1, N + 1):
        x, y = ngr(a, n), ngr(b, n); m = sum((x & y).values()); p = m / max(sum(x.values()), 1); r = m / max(sum(y.values()), 1); f.append((1 + beta ** 2) * p * r / (beta ** 2 * p + r) if p + r else 0.0)
    return 100 * sum(f) / N
rows = collections.defaultdict(dict)
unseen = collections.Counter()
for i, c, x, y, ws in test:
    rows[i][c] = (x, y)
    for w in ws: unseen[w not in seen_words[c]] += 1
keys = sorted(rows)[:A.eval_rows]; items = [(i, c) + rows[i][c] for i in keys for c in rows[i]]
hyp = translate(base, [x for _, _, x, _ in items], stoi, itos, dev, maxlen=A.max_len); out = collections.defaultdict(dict); ref = collections.defaultdict(dict)
for (i, c, x, y), h in zip(items, hyp): out[i][c] = norm(h); ref[i][c] = norm(y)
MAIN = ['tur_Latn', 'azj_Latn', 'uzn_Latn', 'kaz_Cyrl', 'kir_Cyrl', 'tat_Cyrl', 'bak_Cyrl', 'uig_Arab', 'tuk_Latn', 'crh_Latn']
def conv(d):
    sc = collections.defaultdict(list)
    for i in keys:
        for a, b in itertools.combinations([c for c in MAIN if c in d[i]], 2): sc[(a, b)].append((chrf(d[i][a], d[i][b]) + chrf(d[i][b], d[i][a])) / 2)
    return round(sum(sum(v) / len(v) for v in sc.values()) / max(len(sc), 1), 2)
letters = [ch for h in hyp for ch in h if ch.isalpha()]; per = collections.defaultdict(list)
for (i, c, x, y), h in zip(items, hyp): per[c].append(chrf(norm(h), norm(y)))
E = dict(init=A.init and os.path.basename(os.path.normpath(A.init)), train_sentences=nsent, train_examples=len(train), eval_sentences=len(items), steps=step, epochs=ep, minutes=round((time.time() - t0) / 60, 1), params_million=round(sum(p.numel() for p in base.parameters()) / 1e6, 1), vocabulary=V,
         T1_letters_in_alphabet=round(sum(ch in MST_LETTERS for ch in letters) / max(len(letters), 1), 5), agreement_with_teacher_chrF=round(sum(sum(v) for v in per.values()) / max(len(items), 1), 2),
         exact_match_with_teacher=round(sum(h == y for (_, _, _, y), h in zip(items, hyp)) / max(len(items), 1), 4), T3_convergence_student=conv(out), T3_convergence_teacher=conv(ref), heldout_words_unseen_in_training=round(unseen[True] / max(sum(unseen.values()), 1), 4),
         agreement_by_language={c: round(sum(v) / len(v), 1) for c, v in sorted(per.items())}, loss_log=log[-60:])
json.dump(E, open(os.path.join(A.out, 'eval.json'), 'w'), indent=1); print(json.dumps({k: v for k, v in E.items() if k not in ('loss_log', 'agreement_by_language')}), flush=True)
with open(os.path.join(A.out, 'samples.txt'), 'w', encoding='utf-8') as f:
    for (i, c, x, y), h in list(zip(items, hyp))[:150]: f.write(f'{c}\nSRC   {x}\nTEACH {y}\nMODEL {h}\n\n')
