#!/usr/bin/env python3
"""MST · 2-qatlam: hizalash va "qo'sh ko'pchilik" ovoz berish (Ortatürk/Öztürk sxemasining davomi).

Formula (har bir pozitsiya va har bir o'zak tanlovi uchun):
    S(v) = L(v) + P(v),   L(v) = v ni qo'llagan tillar ulushi,   P(v) = shu tillar so'zlashuvchilari ulushi
(ulushlar shu so'z uchun ma'lumoti bor tillar bo'yicha hisoblanadi; tarixiy tillar 0 so'zlashuvchi bilan faqat L ga kiradi).
Öztürk dasturidan farqlari: hizalash avtomatik; imlosi fonemani to'liq ajratmaydigan tillar (o'zbek, uyg'ur) ovozini taqsimlab beradi.
"""
import re, json, math
from translit import translit, VOW, BACK, FRONT, CTA, ABJAD

# So'zlashuvchilar soni, mln (manba: Öztürk dasturi, AmbientLighter/Ortaturk, languages.json). Jadvalda yo'q tillar 0 (faqat til sifatida ovoz beradi).
# Ona tilida so'zlashuvchilar, million. v0.2: Ethnologue raqamlari (2019), Wikipedia 'List of Turkic languages' jadvali orqali; qarang standard/v0.2, F1.
SPK = {'tur': 83, 'uzn': 32, 'azj': 30, 'kaz': 19, 'uig': 13, 'tuk': 7, 'tat': 5.5, 'kir': 5, 'bak': 1.5, 'chv': 1.2, 'kmz': 1.0, 'qxq': 1.0, 'kaa': 0.65, 'crh': 0.6,
       'kum': 0.45, 'krc': 0.4, 'sah': 0.4, 'tyv': 0.3, 'uum': 0.2, 'gag': 0.15, 'sty': 0.1, 'nog': 0.1, 'slr': 0.07, 'alt': 0.06, 'kjh': 0.05, 'klj': 0.02,
       'ybe': 0.005, 'cjs': 0.003, 'dlg': 0.001, 'jct': 0.0002, 'kim': 0.0001, 'kdr': 0.0001, 'clw': 0.00005}
# v0.1 dagi Öztürk dasturi qiymatlari (taqqoslash uchun saqlanadi)
SPK_V01 = {'tur': 60, 'azj': 29, 'uzn': 28, 'kaz': 14, 'uig': 10, 'tuk': 6, 'tat': 5.3, 'kir': 5, 'bak': 1.4, 'chv': 1.3, 'kaa': 0.55, 'sah': 0.5, 'kum': 0.45, 'crh': 0.4, 'nog': 0.4, 'kmz': 0.4, 'krc': 0.39,
       'tyv': 0.28, 'gag': 0.23, 'kjh': 0.07, 'alt': 0.065, 'uum': 0.06, 'slr': 0.04, 'sty': 0.009611, 'cjs': 0.008, 'clw': 0.00656, 'dlg': 0.003425, 'klj': 0.002, 'kim': 0.0003, 'ybe': 0.0002, 'kdr': 0.0001, 'jct': 0.00001}
HIST = {'otk', 'xqa', 'chg', 'zkh', 'xbo', 'oui', 'qwm', 'ota', 'oat', 'xpc', 'zkz'}
UNIT = {'azb': 'azj', 'uzs': 'uzn'}
unit = lambda lang: UNIT.get(lang, lang)
spk = lambda lang: SPK.get(lang, 0.0)

# Imlosi fonemani to'liq ajratmaydigan tillar: ovoz taqsimlanadi
ALT = {'uzn': {'o': {'a': .75, 'o': .25}, 'ö': {'o': .5, 'ö': .5}, 'u': {'u': .5, 'ü': .5}, 'i': {'i': .5, 'ı': .5}, 'a': {'a': .5, 'e': .25, 'ə': .25}},
       'uig': {'i': {'i': .6, 'ı': .4}, 'ə': {'ə': .5, 'e': .5}}}

# v0.2: o'zlashma so'zlar (ruscha so'zga o'xshash o'zbekcha shakllar) yumshoq ovozsiz qatnashadi — (til, shakl) juftlari build_gold.py da to'ldiriladi
NO_ALT = set()
TURKIC = set(SPK) | HIST | set(UNIT) | {'atv', 'otk', 'ili', 'bgx'}

# ------------------------------------------------------------------ tovush o'xshashligi
_VF = {'a': (1, 0, 0), 'ə': (0, 0, 0), 'e': (0, 0, 1), 'ı': (1, 0, 2), 'i': (0, 0, 2), 'o': (1, 1, 1), 'ö': (0, 1, 1), 'u': (1, 1, 2), 'ü': (0, 1, 2), 'ū': (1, 1, 2)}
_CG = [('pbvfm', .6), ('td', .7), ('kgqğxh', .6), ('sşçcjz', .5), ('ycjç', .5), ('nñm', .6), ('lr', .4), ('zr', .4), ('şl', .4), ('dyztr', .4), ('ğvyg', .45), ('sh', .4), ('çsş', .55), ('kq', .9), ('gğ', .9), ('xh', .8), ('nñ', .8)]
SIM = {}
for a in CTA:
    for b in CTA:
        if a == b: s = 1.0
        elif a in VOW and b in VOW:
            fa, fb = _VF[a], _VF[b]; s = .7 - .15 * ((fa[0] != fb[0]) + (fa[1] != fb[1]) + abs(fa[2] - fb[2]))
        elif (a in VOW) != (b in VOW): s = -.4 if (a in 'vyğ' and b in 'uiıü') or (b in 'vyğ' and a in 'uiıü') else -1.0
        else:
            s = -.5
            for g, v in _CG:
                if a in g and b in g: s = max(s, v)
        SIM[a + b] = s
GAP = -.45

def nw(a, b):
    """Global hizalash. Qaytaradi: (ball, [(i|None, j|None), ...])."""
    n, m = len(a), len(b)
    D = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1): D[i][0] = i * GAP
    for j in range(1, m + 1): D[0][j] = j * GAP
    for i in range(1, n + 1):
        ai = a[i - 1]; Di = D[i]; Dp = D[i - 1]
        for j in range(1, m + 1):
            x = Dp[j - 1] + SIM.get(ai + b[j - 1], -1.0); y = Dp[j] + GAP; z = Di[j - 1] + GAP
            Di[j] = x if x >= y and x >= z else (y if y >= z else z)
    i, j = n, m; path = []
    while i > 0 or j > 0:
        if i > 0 and j > 0 and abs(D[i][j] - (D[i - 1][j - 1] + SIM.get(a[i - 1] + b[j - 1], -1.0))) < 1e-9: path.append((i - 1, j - 1)); i -= 1; j -= 1
        elif i > 0 and abs(D[i][j] - (D[i - 1][j] + GAP)) < 1e-9: path.append((i - 1, None)); i -= 1
        else: path.append((None, j - 1)); j -= 1
    return D[n][m], path[::-1]

def nsim(a, b):
    if not a or not b: return -1.0
    return nw(a, b)[0] / max(len(a), len(b))

# ------------------------------------------------------------------ fe'l noaniq shakli -> o'zak
_INF = [({'tur', 'gag', 'crh', 'tuk', 'ota', 'kum', 'uig', 'azj', 'uzn', 'chg', 'kaa', 'krc'}, r'(maq|mek|mək|moq|mak)$'), ({'kaz', 'kaa', 'nog', 'bak'}, r'(uv|üv|ıv|iv|ev|v)$'), ({'kir'}, r'(uu|üü|oo|öö)$'), ({'tat', 'sty'}, r'(ırğa|ergə|arğa|ərgə|rğa|rgə|v|u|ü)$'), ({'tyv', 'alt', 'kjh', 'cjs'}, r'(ar|er|ır|ir|ur|ür)$')]
def strip_inf(w, lang):
    if len(w) < 4: return w
    for langs, rx in _INF:
        if lang in langs:
            x = re.sub(rx, '', w)
            if len(x) >= 2 and x != w:
                if lang == 'kir' and w[-2:] in ('oo', 'öö'): x += w[-1]
                return x
    return w

# ------------------------------------------------------------------ ovoz berish
def _tally(votes, tot_l, tot_p):
    best = None; res = {}
    for seg, (l, p) in votes.items():
        s = (l / tot_l if tot_l else 0) + (p / tot_p if tot_p else 0); res[seg] = s
        if best is None or s > res[best] + 1e-12: best = seg
    return best, res

HARD_SET = set('aouıqğ'); SOFT_SET = set('əeöüikg'); HARMV = set('aəeıioöuü'); HARM_DELTA = 0.3
HIST_SHARE = 0.28   # Öztürk dasturida 50 tildan 14 tasi tarixiy til: til ovozlarining 28 foizi tarixiy qatlamga tegishli

def consensus(items, pivot=None, rounds=2, pt=None):
    """items: [(lang, uta_shakl), ...] (bir til bir nechta shakl bilan kelishi mumkin); pt: prototurkiy shakl (UTA).
    Tarixiy qatlam: pt berilsa, u L ga HIST_SHARE ulush bilan ovoz beradi (shu to'plamdagi haqiqiy tarixiy tillar hisobdan chiqariladi).
    Qaytaradi: dict(mst, conf, n_lang, forms={til: shakl}, detail=[(harf, S, raqiblar)])."""
    by = {}
    for lang, w in items:
        if w: by.setdefault(unit(lang), []).append(w)
    if not by: return None
    n_real = len(by); n_hist = sum(1 for l in by if l in HIST)
    lw = {l: 1.0 for l in by}
    if pt:
        h = HIST_SHARE / (1 - HIST_SHARE) * (n_real - n_hist) - n_hist
        if h > 0: by['_pt'] = [pt]; lw['_pt'] = h
    if pivot is None:
        lead = max((l for l in by if l != '_pt'), key=lambda l: (spk(l), len(by[l][0]))); pivot = by[lead][0]
    res = None
    for _ in range(rounds):
        chosen = {l: max(ws, key=lambda w: nsim(pivot, w)) if len(ws) > 1 else ws[0] for l, ws in by.items()}
        n = len(pivot); main = [dict() for _ in range(n)]; ins = [dict() for _ in range(n + 1)]
        tot_l = sum(lw.values()); tot_p = sum(spk(l) for l in chosen)
        def add(d, seg, l, wgt=1.0):
            v = d.setdefault(seg, [0.0, 0.0]); v[0] += wgt * lw[l]; v[1] += wgt * spk(l)
        for l, w in chosen.items():
            _, path = nw(pivot, w); alt = {} if (l, w) in NO_ALT else ALT.get(l, {}); pend = ''
            for pi, wj in path:
                if pi is None: pend += w[wj]; continue
                add(ins[pi], pend, l); pend = ''
                if wj is None: add(main[pi], '-', l)
                else:
                    c = w[wj]
                    if c in alt:
                        for c2, q in alt[c].items(): add(main[pi], c2, l, q)
                    else: add(main[pi], c, l)
            add(ins[n], pend, l)
        colsx = []
        for i in range(n + 1):
            b, sc = _tally(ins[i], tot_l, tot_p)
            if b: colsx.append(['ins', b, sc])
            if i < n:
                b, sc = _tally(main[i], tot_l, tot_p); colsx.append(['main', b, sc])
        # Öztürk qoidasi: so'zning qatori (orqa/old) barcha nomzodlar ballari yig'indisi bilan aniqlanadi;
        # g'olib unli boshqa qatordan bo'lsa va o'z qatoridagi nomzod HARM_DELTA dan kam farq qilsa, o'sha olinadi
        hard = sum(v for k, _, sc in colsx if k == 'main' for c, v in sc.items() if c in HARD_SET)
        soft = sum(v for k, _, sc in colsx if k == 'main' for c, v in sc.items() if c in SOFT_SET)
        grp = HARD_SET if hard > soft else SOFT_SET
        out = []; detail = []
        for k, b, sc in colsx:
            if k == 'main' and b in HARMV and b not in grp:
                alt2 = [(v, c) for c, v in sc.items() if c in grp and c in HARMV and v >= sc[b] - HARM_DELTA]
                if alt2: b = max(alt2)[1]
            if b != '-': out.append(b)
            detail.append((b, sc[b], {c: round(v, 2) for c, v in sc.items() if c != b}))
        mst = ''.join(out)
        res = dict(mst=mst, conf=round(sum(d[1] for d in detail) / (2 * len(detail)), 3) if detail else 0, n_lang=n_real, forms={l: w for l, w in chosen.items() if l != '_pt'}, detail=detail)
        if mst == pivot or not mst: break
        pivot = mst
    return res

def medoid(res, floor=0.5):
    """Pozitsiyalar bo'yicha ko'pchilik zaif bo'lsa (conf < floor) va natija hech bir tilda uchramasa, eng ko'p qo'llab-quvvatlangan mavjud shakl olinadi."""
    f = res['forms']
    if res['conf'] >= floor or res['mst'] in f.values() or len(f) < 2: return res['mst'], False
    tot_p = sum(spk(l) for l in f) or 1; n = len(f)
    wt = {l: 1 / n + spk(l) / tot_p for l in f}
    cands = set(f.values())
    best = max(cands, key=lambda c: sum(wt[l] * nsim(c, w) for l, w in f.items()))
    return best, True

def regularize(mst, pt):
    """MST tovush qonunlari (prototurkiy shakli ma'lum o'zaklar uchun): so'z boshida t-, k-/q-, b-; *č -> ç; *š -> ş; *ŋ -> ñ; unlidan keyingi *d -> y."""
    if not pt or not mst: return mst
    _, path = nw(pt, mst); out = list(mst)
    for pi, mj in path:
        if pi is None or mj is None: continue
        p, m = pt[pi], mst[mj]
        if pi == 0 and mj == 0:
            if p == 't' and m == 'd': out[mj] = 't'
            elif p in 'kq' and m in 'gğ': out[mj] = 'k'
            elif p == 'b' and m in 'vp': out[mj] = 'b'
        if p == 'ç' and m in 'cşsj': out[mj] = 'ç'
        elif p == 'ş' and m in 'sl': out[mj] = 'ş'
        elif p == 'ñ' and m == 'n': out[mj] = 'ñ'
        elif p == 'd' and pi > 0 and pt[pi - 1] in VOW and m in 'dzt': out[mj] = 'y'
    return ''.join(out)

# ------------------------------------------------------------------ o'zak (kognat sinf) bo'yicha guruhlash
def cluster(items, thr=0.42):
    """items: [(lang, cta_word)] -> [[(lang, w), ...], ...]; vazndor tildan boshlab ochko'z guruhlash."""
    order = sorted(items, key=lambda x: -spk(unit(x[0])))
    cl = []
    for lang, w in order:
        best, bs = None, thr
        for c in cl:
            s = max(nsim(r, w) for r in c['reps'])
            if s > bs: best, bs = c, s
        if best is None: cl.append({'reps': [w], 'items': [(lang, w)]})
        else:
            best['items'].append((lang, w))
            if len(best['reps']) < 3 and all(nsim(r, w) < .8 for r in best['reps']): best['reps'].append(w)
    return [c['items'] for c in cl]

def class_score(items, all_langs):
    ls = {unit(x[0]) for x in items}; tot_p = sum(spk(l) for l in all_langs) or 1
    return len(ls) / len(all_langs) + sum(spk(l) for l in ls) / tot_p

# ------------------------------------------------------------------ MST imlo qoidalari
HARD2SOFT = {'a': 'e', 'ı': 'i', 'o': 'ö', 'u': 'ü', 'q': 'k', 'ğ': 'g'}; SOFT2HARD = {'e': 'a', 'ə': 'a', 'i': 'ı', 'ö': 'o', 'ü': 'u', 'k': 'q', 'g': 'ğ'}
def is_harmonic(w):
    vs = [c for c in w if c in VOW]
    return not vs or all(c in BACK for c in vs) or all(c in FRONT for c in vs)
def harmonize(w, detail=None):
    """Singarmonizm (o'z turkiy o'zaklar uchun): ko'pchilik qatoriga keltirish; q/ğ orqa, k/g old qator bilan."""
    vs = [c for c in w if c in VOW]
    if not vs: return w
    hard = sum(1 for c in vs if c in BACK); soft = len(vs) - hard
    if hard and soft:
        m = SOFT2HARD if (hard > soft or (hard == soft and vs[0] in BACK)) else HARD2SOFT
        w = ''.join(m.get(c, c) if c in VOW else c for c in w)
    back = any(c in BACK for c in w)
    return w.translate(str.maketrans('kg', 'qğ')) if back else w.translate(str.maketrans('qğ', 'kg'))

MST_RE = re.compile(f'^[{CTA}]+$')
def valid(w): return bool(MST_RE.match(w))
