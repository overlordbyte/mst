#!/usr/bin/env python3
"""Mines stem-level word replacements from the multi-way rows of the collection and writes translator/data/transfer_mined.json,
which teacher.py applies to MST stems (load_mined). Needs only repository files: the sentences of tiers A, B, C, E and the teacher
word table with its `stem` column (build_words.py). FLORES rows are skipped: they are the evaluation set.

Method. A row is the same sentence in three or more Turkic languages. Every word is replaced by its MST stem. The sentence of the language
with most speakers is the pivot; every other sentence is aligned to it by the longest common subsequence of similar stems (anchors).
A position of the pivot becomes a column: the pivot's stem, the stems anchored to it, and, where exactly one word on each side stands
between two anchors, that other word (a different word for the same thing). In each column with at least three languages the stems are
grouped into cognate sets and the set with the largest double-majority weight among the languages present (share of languages + share of
speakers) wins, if it has at least two languages and at least half of the weight. A stem s is mapped to t when s usually loses to t."""
import os, sys, json, glob, collections, time, regex, pyarrow.parquet as pq
from rapidfuzz.distance import Levenshtein
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..')); sys.path.insert(0, os.path.join(REPO, 'dictionary', 'scripts'))
from engine import unit, spk
SIM, MIN_N, MIN_SHARE = 0.62, int(os.environ.get('MIN_N', '4')), float(os.environ.get('MIN_SHARE', '0.5'))
TOK = {'Arab': regex.compile(r'[\p{L}\p{M}‌]+'), 'other': regex.compile(r"[\p{L}\p{M}ʻʼ'’‘]+")}; DOT = {'tur', 'azj', 'crh', 'gag', 'tat', 'ota'}
low = lambda w, c: (w.replace('İ', 'i').replace('I', 'ı') if (c[:3] in DOT and c.endswith('Latn')) else w).lower()
W = {}
for f in glob.glob(os.path.join(REPO, 'translator', 'data', 'words', '*.parquet')):
    t = pq.read_table(f, columns=['word', 'mst', 'src', 'stem']).to_pydict(); W[os.path.basename(f)[:-8]] = {w: (m, (st if (s == 'analysed' and st and ' ' not in st) else None)) for w, m, s, st in zip(t['word'], t['mst'], t['src'], t['stem'])}      # a stem counts only when it comes from a morphological analysis
cache = {}
def sim(a, b):
    k = (a, b) if a <= b else (b, a); v = cache.get(k)
    if v is None:
        if len(cache) > 1500000: cache.clear()
        v = cache[k] = Levenshtein.normalized_similarity(a, b) >= SIM
    return v
def anchors(a, b):                                   # longest common subsequence of similar words
    n, m = len(a), len(b); L = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        Li, Li1, ai = L[i], L[i + 1], a[i]
        for j in range(m - 1, -1, -1): Li[j] = Li1[j + 1] + 1 if sim(ai, b[j]) else max(Li1[j], Li[j + 1])
    res = [(-1, -1)]; i = j = 0
    while i < n and j < m:
        if sim(a[i], b[j]) and L[i][j] == L[i + 1][j + 1] + 1: res.append((i, j)); i += 1; j += 1
        elif L[i + 1][j] >= L[i][j + 1]: i += 1
        else: j += 1
    return res + [(n, m)]
vote = collections.defaultdict(collections.Counter); selfc = collections.Counter(); selfl = collections.Counter(); lost = collections.Counter(); rows = cols_n = 0; t0 = time.time()
for f in sorted(glob.glob(os.path.join(REPO, 'datasets', 'turkic-parallel-collection', 'data', 'sentences', '*.parquet'))):
    if os.path.basename(f)[0] not in 'ABCE': continue
    t = pq.read_table(f); cols = [c for c in t.column_names if c in W]; src = t.column('source').to_pylist(); data = {c: t.column(c).to_pylist() for c in cols}; nrow = t.num_rows; del t
    for r in range(nrow):
        if 'FLORES' in (src[r] or ''): continue
        sent = {}
        for c in cols:
            x = data[c][r]; l = unit(c[:3])
            if not x or l in sent: continue
            tb = W[c]; toks = [tb.get(low(w, c)) for w in TOK['Arab' if c.endswith('Arab') else 'other'].findall(x)]
            if not toks or len(toks) > 40 or any(z is None for z in toks): continue
            sent[l] = toks
        if len(sent) < 3: continue
        rows += 1; piv = max(sent, key=spk); A = sent[piv]; a = [m_ for m_, _ in A]; col = [{piv: st} if st else {} for _, st in A]
        for l, B in sent.items():
            if l == piv: continue
            an = anchors(a, [m_ for m_, _ in B])
            if len(an) < 3: continue                 # no real anchor between the two sentences
            for (i1, j1), (i2, j2) in zip(an, an[1:]):
                if 0 <= i1 and B[j1][1]: col[i1][l] = B[j1][1]
                if i2 - i1 == 2 and j2 - j1 == 2 and B[j1 + 1][1]: col[i1 + 1][l] = B[j1 + 1][1]
        for cdict in col:
            if len(cdict) < 3: continue
            cols_n += 1; cl = []                     # cognate sets: [representative stem, languages, stems]
            for l, st in cdict.items():
                for g in cl:
                    if sim(g[0], st): g[1].append(l); g[2].append(st); break
                else: cl.append([st, [l], [st]])
            ssum = sum(spk(l) for l in cdict); wt = lambda g: len(g[1]) / len(cdict) + sum(spk(l) for l in g[1]) / ssum
            win = max(cl, key=wt)
            if len(win[1]) < 2 or wt(win) < 1.0: continue
            rep = collections.Counter(win[2]).most_common(1)[0][0]
            for g in cl:
                for l, st in zip(g[1], g[2]):
                    if g is win: selfc[st] += 1; selfl[(l, st)] += 1
                    else: vote[(l, st)][rep] += 1; lost[st] += 1
print(f'rows with three or more languages {rows:,} | columns voted {cols_n:,} | stems that lost at least once {len(vote):,} | {time.time()-t0:.0f}s', flush=True)
ok = regex.compile(r'[abcçdeəfgğhxıijkqlmnñoöprsştuūüvyz]{3,}'); table = {}
# Meaning check with the English glosses of the lexicon: both stems glossed -> the glosses must share a word; otherwise only strong evidence passes.
STOP = set('to the a an of be or and in on at for with by from is it one not any'.split()); G = collections.defaultdict(set)
_g = pq.read_table(os.path.join(REPO, 'translator', 'data', 'gold', 'gold_entries.parquet'), columns=['mst', 'gloss_en']).to_pydict()
for m_, gl in zip(_g['mst'], _g['gloss_en']):
    if m_ and gl: G[m_] |= {w for w in regex.findall(r'[a-z]+', gl.lower()) if w not in STOP}
NG_N, NG_SHARE = int(os.environ.get('NG_N', '6')), float(os.environ.get('NG_SHARE', '0.6'))
def meaning_ok(a, b, n, share): return bool(G[a] & G[b]) if (G.get(a) and G.get(b)) else (n >= NG_N and share >= NG_SHARE)
sys.path.insert(0, HERE); import grammar
BLOCK = set(grammar.FW.values()) | {'olan'}      # MST function words are never replaced; `olan` is a participle that the analyser lists as a word of its own
for (l, s_), vs in vote.items():                     # one decision per language: the same stem can mean different things in two languages
    if not ok.fullmatch(s_) or s_ in BLOCK: continue
    t_, n = vs.most_common(1)[0]; tot = sum(vs.values()) + selfl[(l, s_)]
    if n >= MIN_N and n / tot >= MIN_SHARE and ok.fullmatch(t_) and selfc[t_] >= 2 * lost[t_] and s_[:3] != t_[:3] and meaning_ok(s_, t_, n, n / tot):
        table[f'{l}:{s_}'] = dict(to=t_, n=n, share=round(n / tot, 2), wins_of_target=selfc[t_], gloss=sorted(G[s_] & G[t_])[:3] if (G.get(s_) and G.get(t_)) else None)
targets = {v['to'] for v in table.values()}
for k in list(table):                                # no chains: a stem that is itself a target somewhere is not replaced
    if k.split(':')[1] in targets: del table[k]
out = dict(method='see mine_transfer.py', params=dict(SIM=SIM, MIN_N=MIN_N, MIN_SHARE=MIN_SHARE), rows=rows, columns=cols_n, table=dict(sorted(table.items(), key=lambda kv: -kv[1]['n'])))
json.dump(out, open(os.path.join(REPO, 'translator', 'data', 'transfer_mined.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('transfer entries:', len(table)); print(' | '.join(f"{k}→{v['to']} ({v['n']})" for k, v in out['table'].items()))
