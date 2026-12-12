#!/usr/bin/env python3
"""MST 2-bosqich · M2: O'QITUVCHI v0 — qoidaga asoslangan o'giruvchi.
so'z -> (1) yordamchi so'z jadvali  (2) lug'atdagi aniq so'z  (3) morfologik tahlil: lug'atdagi o'zak + MST qo'shimchalari  (4) v0.1 qidiruv jadvali."""
import os as _os
TT = _os.environ.get('TPC_ROOT', '.')   # ishchi katalog: public_out/, mst_out/ va teacher/ shu yerda; MST skriptlari: dictionary/scripts

import re, sys, json, math, collections
import pyarrow.parquet as pq
sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', 'dictionary', 'scripts')); sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'eval'))
from translit import translit, VOW
from engine import unit, nsim
from grammar import FW, SUF, attach, MST_WITH, FW_TABLE
OUT = TT + '/mst_out'; AN_DIR = TT + '/teacher/an'
OGHUZ = {'tur', 'azj', 'tuk', 'gag'}; KIP = {'kaz', 'kir', 'tat', 'bak', 'kaa', 'nog', 'kum', 'krc', 'crh'}
IGN = set('cl n np adj adv num prn pers dem itg ind qnt ref recip det post postadv cnjcoo cnjsub cnjadv ij v tv iv vaux top ant cog al m f mf org abbr nom subst attr sg err_orth mistake ltr sp cop frm'.split())
CLOSED = set('prn post postadv cnjcoo cnjsub cnjadv det adv num'.split())
def load_mined():
    """(til, o'zak) -> umumturkiy o'zak: translator/data/transfer_mined.json (mine_transfer.py yozadi). Tajriba: sukut bo'yicha O'CHIQ, MINED=1 bilan yoqiladi (T3 31.70, o'chiq holda 31.65; jadvalda xatolar bor, docs/DECISIONS.md 23-band)."""
    f = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'data', 'transfer_mined.json')
    return {k: v['to'] for k, v in json.load(open(f, encoding='utf-8'))['table'].items()} if _os.path.exists(f) else {}
class Unmapped(Exception): pass
WHOLE = float(_os.environ.get('WHOLE', '0'))      # so'zning o'zi lemma bo'lgan o'qilishga ustunlik: 1.5 bilan sinaldi, T3 31.61 (0 bilan 31.65), shuning uchun o'chiq
def cta(w, col): return translit(w, col).replace(' ', '').replace('-', '')

def load_gold():
    e = pq.read_table(f'{OUT}/gold_entries.parquet').to_pandas(); p = pq.read_table(f'{OUT}/gold_pairs.parquet').to_pandas()
    e['ok'] = ((e.method != 'single') & (e.n_lang >= 3)) | (e.kind == 'root'); e['prio'] = e.kind.map({'root': 3, 'concept-primary': 2, 'concept-variant': 1}).fillna(0) * 100 + e.n_lang
    ek = e[e.ok].set_index('entry_id'); isroot = set(e[e.kind == 'root'].entry_id); g = {}
    def put(k, m, pr):
        if k not in g or pr > g[k][1]: g[k] = (m, pr)
    for r in e[e.kind == 'root'].itertuples():
        for l, w in (json.loads(r.forms) if isinstance(r.forms, str) else {}).items(): put((l, w), r.mst, r.prio)
    for r in p[p.col != 'sav'].itertuples():
        if r.entry_id in isroot or r.entry_id not in ek.index or nsim(r.cta, r.mst) < 0.72: continue
        put((unit(r.lang), r.cta), r.mst, ek.at[r.entry_id, 'prio'])
    return {k: v[0] for k, v in g.items()}

def load_transfer(min_lang=4, min_score=1.0):
    """Leksik ko'chirish: so'z faqat bitta asosiy MST so'ziga ega kontsept(lar)da variant bo'lsa, o'zagi o'sha asosiy so'zga almashtiriladi.
    Shartlar: so'z hech bir kontseptda asosiy sinfga kirmaydi; u kamida ikkita kontsept qatorida uchraydi va ularning barchasida asosiy so'z bir xil; asosiy so'z >= min_lang til va S >= min_score bilan yutgan."""
    e = pq.read_table(f'{OUT}/gold_entries.parquet').to_pandas(); p = pq.read_table(f'{OUT}/gold_pairs.parquet').to_pandas()
    c = e[e.source.str.startswith('concepts') & e.gloss_en.map(lambda g: isinstance(g, str) and len(g) > 1)]
    prim = {r.src_id: r.mst for r in c[(c['rank'] == 0) & (c.method != 'single') & (c.n_lang >= min_lang) & (c.score_S >= min_score)].itertuples()}
    info = c.set_index('entry_id')[['src_id', 'rank']]; mem = collections.defaultdict(set)
    for r in p[p.entry_id.isin(info.index)].itertuples():
        mem[(unit(r.lang), r.cta)].add((info.at[r.entry_id, 'src_id'], int(info.at[r.entry_id, 'rank'])))
    out = {}
    for k, v in mem.items():
        if len(k[1]) < 3 or len(v) < 2 or any(rk == 0 for _, rk in v) or any(sid not in prim for sid, _ in v): continue      # kamida ikkita mustaqil kontsept qatori bir xil asosiy so'zni ko'rsatishi kerak
        ps = {prim[sid] for sid, _ in v}
        if len(ps) == 1 and len(next(iter(ps))) >= 3: out[k] = next(iter(ps))
    return out

class Teacher:
    def __init__(s, cols, words=None, transfer=True, neural=True):
        s.gold = load_gold(); s.an = {}; s.freq = {}; s.lk = {}; s.stats = collections.Counter(); s.tr = load_transfer() if transfer else {}; s.tr2 = load_mined() if (transfer and _os.environ.get('MINED', '0') == '1') else {}; s.last_stem = None; s.nn = {}; missing = collections.defaultdict(set)
        for c in cols:
            t = pq.read_table(f'{AN_DIR}/{c}.parquet').to_pandas(); s.an[c] = dict(zip(t.word, t.an)); s.freq[c] = dict(zip(t.word, t.freq))
            need = set(words[c]) if words else set(t.word); lem = set()
            for a in t.an:
                for x in a.split('\t'):
                    if '<' in x: lem.add(x[:x.index('<')].lower())
            k = pq.read_table(f'{OUT}/lookup_ref/{c}.parquet', columns=['word', 'mst']).to_pandas(); k = k[k.word.isin(need | lem)]; s.lk[c] = dict(zip(k.word, k.mst))
            for x in lem:
                if x not in s.lk[c]:
                    lc = cta(x, c)
                    if lc and (unit(c[:3]), lc) not in s.gold: missing[c].add(lc)
        if neural and missing:                                   # lug'atda ham, datasetda ham yo'q o'zaklar: neyron model
            import tagger; model, L, LAB = tagger.load_model()
            for c, ws in missing.items():
                ws = sorted(w for w in ws if all(ch in tagger.CH for ch in w) and len(w) <= 28)
                for w, (m, pp) in zip(ws, tagger.predict(model, L, LAB, ws, unit(c[:3]))): s.nn[(unit(c[:3]), w)] = m
    # ---- tahlilni tanlash
    def pick(s, col, an, word=None):
        lang = unit(col[:3]); best = []; alls = an.split('\t'); has_px3 = lang in OGHUZ and any('<px3sp>' in a for a in alls)
        for a in alls:
            if '<' not in a: continue
            main, *cl = a.split('+')
            if '<' not in main: continue
            lemma = main[:main.index('<')]; tags = re.findall(r'<([^>]+)>', main); lc = cta(lemma, col)
            sc = math.log10(s.freq[col].get(lemma.lower(), 0) + 1) + (1.5 if (lang, lc) in s.gold or (lang, lc) in FW else 0) + (0.6 if tags and tags[0] in CLOSED else 0) - 0.08 * len(tags) - 0.7 * len(cl) - (0.3 if 'p3' in tags and 'pl' in tags else 0)
            sc += (3.0 if ('gna_perf' in tags or 'prc_perf' in tags) else 0) + (0.2 if has_px3 and 'px3sp' in tags else 0) + (WHOLE if (word and lemma.lower() == word and tags and tags[0] in ('n', 'adj', 'adv', 'np')) else 0)      # ravishdosh o'qilishi; o'g'uzcha -(s)I: egalik tushumdan ustun
            best.append((sc, lemma, tags, cl))
        best.sort(key=lambda x: -x[0]); return best[:4]
    # ---- shaxs qo'shimchalari
    @staticmethod
    def pers(tags, i):
        p = next((t for t in tags[i:] if t in ('p1', 'p2', 'p3')), 'p3'); rest = tags[tags.index(p) + 1:] if p in tags else []
        return p, ('pl' if 'pl' in rest else 'sg'), ('frm' in rest)
    SET1 = {('p1', 'sg'): 'mIn', ('p2', 'sg'): 'sIn', ('p3', 'sg'): '', ('p1', 'pl'): 'mIz', ('p2', 'pl'): 'sIz', ('p3', 'pl'): ''}
    SET2 = {('p1', 'sg'): 'm', ('p2', 'sg'): 'ñ', ('p3', 'sg'): '', ('p1', 'pl'): 'Q', ('p2', 'pl'): 'ñIz', ('p3', 'pl'): ''}
    def cat(s, lang, t):
        if t == 'ifi': return 'PST'
        if t == 'past': return 'PRF'
        if t == 'aor': return 'AOR' if lang in OGHUZ else 'PRS'
        if t in ('pres', 'prog'): return 'PRS'
        if t == 'fut': return 'FUT' if lang in OGHUZ else ('AOR' if lang in KIP else None)
        if t in ('cond', 'gna_cond', 'prc_cond'): return 'COND'
        if t in ('imp', 'opt'): return t.upper()
        return None
    def gen(s, col, lemma, tags, cl, word_cta):
        lang = unit(col[:3]); lc = cta(lemma, col)
        if cl and not any(t in ('p1', 'p2', 'p3') for t in tags) and any(s.cat(lang, t) for t in tags):       # shaxs bog'lama klitikasida: fe'lga ko'chirish
            ct = re.findall(r'<([^>]+)>', cl[0])
            if 'cop' in ct and ('aor' in ct or 'pres' in ct):
                p, n, _ = s.pers(ct, 0)
                if p != 'p3': tags = list(tags) + [p, n]; cl = cl[1:]
        if 'cop' in tags and len(lc) <= 2:                      # bog'lama: edi / eken / emes
            if 'neg' in tags: return FW.get(('kaz', 'emes'))
            if 'evid' in tags: return 'eken'
            if 'ifi' in tags:
                p, n, _ = s.pers(tags, 0); return attach('idi', s.SET2[(p, n)])
            raise Unmapped('cop')
        stem = FW.get((lang, lc)) or s.tr.get((lang, lc)) or s.gold.get((lang, lc)) or s.lk[col].get(lemma.lower()) or s.nn.get((lang, lc))
        if not stem: raise Unmapped('stem')
        stem = s.tr2.get(lang + ':' + stem, stem); s.last_stem = stem                 # ikkinchi bosqich: parallel matndan topilgan o'zak almashtirishlari (mine_transfer.py)
        w = stem; prev = None; i = 0; seen_person = False
        while i < len(tags):
            t = tags[i]; i += 1
            if t in IGN:
                if t == 'attr' and prev == 'loc': w = attach(w, 'GI')
                continue
            if t in ('p1', 'p2', 'p3'): seen_person = True; continue
            if t == 'pl':
                if not seen_person: w = attach(w, 'lAr'); prev = 'pl'
                continue
            c = s.cat(lang, t)
            if c:
                p, n, frm = s.pers(tags, i); seen_person = True
                if frm and p == 'p2': n = 'pl'
                if c == 'PST': w = attach(attach(w, 'DI'), s.SET2[(p, n)])
                elif c == 'PRF': w = attach(attach(w, 'GAn'), s.SET1[(p, n)])
                elif c == 'PRS': w = attach(w, 'AdI') if p == 'p3' else attach(attach(w, 'A'), s.SET1[(p, n)])
                elif c == 'AOR': w = attach(attach(w, 'Ar'), s.SET1[(p, n)])
                elif c == 'FUT': w = attach(attach(w, 'AcAQ'), s.SET1[(p, n)])
                elif c == 'COND': w = attach(attach(w, 'sA'), s.SET2[(p, n)])
                elif c in ('IMP', 'OPT'):
                    suf = {('p2', 'sg'): '', ('p2', 'pl'): 'Iñ', ('p3', 'sg'): 'sIn', ('p3', 'pl'): 'sIn', ('p1', 'sg'): 'AyIm', ('p1', 'pl'): 'AyIQ'}[(p, n)]
                    if c == 'OPT' and p == 'p2': raise Unmapped('opt2')
                    w = attach(w, suf)
                if p == 'p3' and n == 'pl' and re.search(r'l[aeə]r$', word_cta): w = attach(w, 'lAr')
                prev = t; continue
            if t in ('px1sg', 'px2sg', 'px3sp', 'px1pl', 'px2pl', 'px3pl'): w = attach(w, {'px1sg': 'Im', 'px2sg': 'Iñ', 'px3sp': 'I', 'px1pl': 'ImIz', 'px2pl': 'IñIz', 'px3pl': 'lArI'}[t])
            elif t == 'gen': w = attach(w, 'nIñ')
            elif t == 'acc': w = attach(w, 'nI')
            elif t == 'dat': w = attach(w, 'nA' if prev in ('px3sp', 'px3pl') else ('A' if prev in ('px1sg', 'px2sg') else 'GA'))
            elif t == 'loc': w = attach(w, 'nDA' if prev in ('px3sp', 'px3pl') else 'DA')
            elif t == 'abl': w = attach(w, 'nDAn' if prev in ('px3sp', 'px3pl') else 'DAn')
            elif t == 'ins': w = w + ' ' + MST_WITH
            elif t == 'sim': w = attach(w, 'DAy')
            elif t == 'equ': w = attach(w, 'çA')
            elif t == 'abe': w = attach(w, 'sIz')
            elif t == 'ord': w = attach(w, 'IncI')
            elif t == 'comp': w = attach(w, 'rAQ')
            elif t in ('prc1', 'prc_past', 'ger_pabs'): w = attach(w, 'GAn')
            elif t == 'evid':
                p, n, frm = s.pers(tags, i); seen_person = True; w = attach(attach(w, 'GAn'), s.SET1[(p, n)])
            elif t == 'ger_abst':
                if lang not in ('uzn', 'uig'): raise Unmapped(t)
                w = attach(w, 'mA')
            elif t == 'abil':
                if prev == 'neg': raise Unmapped('neg+abil')
                w = attach(w, 'A') + ' al'
            elif t == 'gpr_fut2':
                if lang not in ('tat', 'bak'): raise Unmapped(t)
                w = attach(w, 'AcAQ')
            elif t == 'fut_plan': w = attach(w, 'mAQçI')
            elif t == 'ger_perf': w = attach(w, 'GAnlIQ')
            elif t == 'gpr_ppot': w = attach(w, 'ArlIQ')
            elif t == 'neg': w = attach(w, 'mA')
            elif t == 'pass': w = w + ('n' if w[-1] in VOW and 'l' in w[-3:] else 'l') if w[-1] in VOW else attach(w, 'In' if w[-1] == 'l' else 'Il')
            elif t == 'coop': w = attach(w, 'Iş')
            elif t == 'refl': w = attach(w, 'In')
            elif t == 'caus': w = w + 't' if (w[-1] in VOW or (w[-1] in 'rl' and sum(ch in VOW for ch in w) >= 2)) else attach(w, 'DIr')
            elif t in ('gna_perf', 'prc_perf'): w = attach(w, 'Ip')
            elif t in ('gna_impf', 'prc_impf'):
                if lang in OGHUZ: raise Unmapped(t)
                w = attach(w, 'A')
            elif t == 'ger': w = attach(w, 'mA')
            elif t in ('ger_inf', 'inf'): w = attach(w, 'mAQ')
            elif t in ('ger_past', 'gpr_past', 'gpr_rsub'): w = attach(w, 'GAn')
            elif t == 'ger_impf':
                if lang not in OGHUZ: raise Unmapped(t)
                w = attach(w, 'GAn')
            elif t in ('gpr_fut', 'ger_fut'): w = attach(w, 'AcAQ' if lang in OGHUZ else 'Ar')
            elif t == 'gpr_pot': w = attach(w, 'IcI')
            elif t == 'gm': w = attach(w, 'DIr')
            else: raise Unmapped(t)
            prev = t
        for c in cl:                                               # klitikalar: bog'lama shaxs qo'shimchasi
            ct = re.findall(r'<([^>]+)>', c)
            if 'cop' in ct and ('aor' in ct or 'pres' in ct):
                p, n, _ = s.pers(ct, 0); w = attach(w, s.SET1[(p, n)])
                if 'gm' in ct or (p == 'p3' and re.search(r'[dt][ıiuü]r$', word_cta)): w = attach(w, 'DIr')
            elif 'cop' in ct and 'ifi' in ct:
                p, n, _ = s.pers(ct, 0); w = w + ' ' + attach('idi', s.SET2[(p, n)])
            elif 'post' in ct and re.match(r'l[ıiuü]', cta(c[:c.index('<')], col) or ''): w = attach(w, 'lI')
            elif 'qst' in ct: w = w + ' mı'
            else: raise Unmapped('clitic')
        return w
    def convert(s, col, word):
        lang = unit(col[:3]); c = cta(word, col)
        if (lang, c) in FW: s.stats['fw'] += 1; return FW[(lang, c)]
        if (lang, c) in s.tr: s.stats['transfer'] += 1; return s.tr[(lang, c)]
        if (lang, c) in s.gold: s.stats['lexicon'] += 1; return s.tr2.get(lang + ':' + s.gold[(lang, c)], s.gold[(lang, c)])
        an = s.an[col].get(word)
        if an:
            first = True
            for b in s.pick(col, an, word):
                try:
                    w = s.gen(col, b[1], b[2], b[3], c)
                    if w and re.fullmatch(r'[abcçdeəfgğhxıijkqlmnñoöprsştuūüvyz ]+', w):
                        if lang in ('uzn', 'uig') and len(w) > 3 and w.endswith('b') and c.endswith('b') and w[-2] in 'aeəıioöuü': w = w[:-1] + 'p'
                        s.stats['analysed' if first else 'analysed2'] += 1; return w
                except Unmapped as e: s.stats['unmapped:' + str(e)] += first
                except Exception as e: s.stats['error'] += first
                first = False
        s.stats['fallback'] += 1
        return s.lk[col].get(word) or c

if __name__ == '__main__':
    import convergence as C
    rows = C.load_rows(); need = collections.defaultdict(set)
    for r in rows:
        for c in C.COLS:
            if r.get(c): need[c].update(C.low(w, c) for w in C.TOK.findall(r[c]))
    import os; T = Teacher(C.COLS, need, transfer=os.environ.get('TRANSFER', '1') == '1', neural=os.environ.get('NEURAL', '1') == '1')
    score, pairs = C.measure(lambda c, ws: [T.convert(c, w) for w in ws], rows)
    tot = sum(v for k, v in T.stats.items() if not k.startswith('unmapped'))
    print(f'YAQINLASHUV: o\'qituvchi = {score}  (v0 31.29, lug\'at v0.1 29.58, transliteratsiya 23.4) | ko\'chirish jadvali: {len(T.tr):,} | neyron o\'zaklar: {len(T.nn):,}')
    print('manba ulushi:', {k: f'{v/tot:.1%}' for k, v in T.stats.items() if not k.startswith('unmapped')})
    print('eng ko\'p xaritalanmagan teglar:', [(k[9:], v) for k, v in T.stats.most_common(40) if k.startswith('unmapped')][:14])
    best = sorted(pairs.items(), key=lambda kv: -kv[1]); print('juftlar:', best[:4], '...', best[-3:])
    r = rows[3]
    for c in ('tur_Latn', 'uzn_Latn', 'kaz_Cyrl', 'tat_Cyrl', 'azj_Latn'):
        print(c[:3], '|', ' '.join(T.convert(c, C.low(w, c)) for w in C.TOK.findall(r[c]))[:230])
    json.dump({'teacher': score, 'pairs': pairs, 'sources': dict(T.stats), 'transfer_entries': len(T.tr)}, open(TT + '/teacher/convergence_teacher_' + os.environ.get('TAG', 'v1') + '.json', 'w'), indent=1)
