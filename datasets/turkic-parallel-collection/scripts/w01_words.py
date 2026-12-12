#!/usr/bin/env python3
"""w01 — so'z darajasidagi ko'p tilli jadvallar: Wiktionary (tarjimalar, pra-turkiy kognatlar),
NorthEuraLex, Savelyev&Robbeets kognatlari, GATITOS, CLDR."""
import sys, os, re, json, csv, hashlib, unicodedata, collections
import pandas as pd, pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(__file__))
from common import *
WD = f'{WORK}/words'; HF = f'{RAW}/hf'
only = set(sys.argv[1:])
def want(n): return not only or n in only

WISO = {'tr':'tur','az':'azj','azb':'azb','uz':'uzn','uzs':'uzs','kk':'kaz','ky':'kir','tk':'tuk','tt':'tat','ba':'bak','ug':'uig','cv':'chv',
        'xbo-vol':'xbo','trk-oat':'oat','en':'eng','ru':'rus'}
TURKIC3 = {'tur','azj','azb','uzn','uzs','kaz','kir','tuk','tat','bak','uig','chv','crh','sah','kaa','tyv','kjh','alt','gag','krc','kum','nog','ota','otk','cjs','dlg','sty','slr','kdr',
           'atv','kim','qxq','klj','bgx','uum','jct','ybe','ili','kmz','chg','xqa','qwm','xbo','zkz','xpc','aib','clw','oat','zkh','oui'}
RL = re.compile(r'[A-Za-zÀ-ɏəḀ-ỿʻʼ]'); RC = re.compile(r'[Ѐ-ԯ]'); RA = re.compile(r'[؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿]'); RO = re.compile(r'[\U00010C00-\U00010C4F]')
def script_of(t):
    l, c, a, o = len(RL.findall(t)), len(RC.findall(t)), len(RA.findall(t)), len(RO.findall(t))
    m = max(l, c, a, o)
    if m == 0: return None
    if m / (l + c + a + o) < 0.7: return None
    return 'Latn' if m == l else 'Cyrl' if m == c else 'Arab' if m == a else 'Orkh'
def clean_w(t):
    if not isinstance(t, str): return None
    t = unicodedata.normalize('NFC', t).replace('‎', '').replace('‏', '')
    t = re.sub(r'\s+', ' ', t).strip(' \t,;')
    return t or None
# har til uchun haqiqiy yozuvlar; boshqa yozuvdagi shakllar (odatda transliteratsiya) so'z jadvallariga kiritilmaydi
_C, _L, _A, _O = {'Cyrl'}, {'Latn'}, {'Arab'}, {'Orkh'}
ALLOWED = {'tur': _L, 'azj': _L | _C, 'azb': _A, 'tuk': _L | _C, 'gag': _L, 'ota': _A | _L, 'slr': _L, 'qxq': _A | _L, 'uzn': _L | _C, 'uzs': _A, 'uig': _A | _L | _C, 'chg': _A,
           'kaz': _C | _L | _A, 'kir': _C, 'kaa': _L | _C, 'tat': _C | _L, 'bak': _C, 'crh': _L | _C, 'nog': _C, 'kum': _C, 'krc': _C, 'kdr': _L | _C, 'sty': _C, 'sah': _C, 'tyv': _C,
           'kjh': _C, 'alt': _C, 'cjs': _C, 'dlg': _C, 'chv': _C, 'otk': _O | _L, 'atv': _C, 'kim': _C, 'xqa': _A | _L, 'klj': _L | _A, 'oat': _A, 'ybe': _L, 'oui': _L | _O, 'qwm': _L,
           'uum': _C | _L, 'jct': _C, 'xbo': _A | _L, 'zkh': _A, 'clw': _C, 'ili': _L, 'kmz': _A | _L, 'zkz': _L | _O, 'xpc': _L, 'bgx': _L, 'aib': _A, 'eng': _L, 'rus': _C}
def wcol(code, text):
    iso = WISO.get(code, code if (len(code) == 3 and code.isalpha()) else None)
    if iso is None or (iso not in TURKIC3 and iso not in ('eng', 'rus')): return None
    sc = script_of(text)
    if sc is None: return None
    if iso == 'azj' and sc == 'Arab': iso = 'azb'
    if iso == 'uzn' and sc == 'Arab': iso = 'uzs'
    if iso in ALLOWED and sc not in ALLOWED[iso]: return None
    return f'{iso}_{sc}'
def fix_cell(col, t):
    if col == 'chv_Cyrl': t = t.translate(str.maketrans('ăĕçÿĂĔÇŸ', 'ӑӗҫӳӐӖҪӲ'))
    if col == 'uzn_Latn':
        t = re.sub(r"([OoGg])['`´‘’ʼʻ‛]", r"\1ʻ", t); t = re.sub(r"(?<=\w)['`´’ʼ](?=\w)", "ʼ", t)
    return t
class Rows:
    def __init__(self, turkic_only=False): self.rows = {}; self.turkic_only = turkic_only
    def cell(self, key, meta, code, text):
        if self.turkic_only and WISO.get(code, code) in ('eng', 'rus'): return
        text = clean_w(text)
        if not text or len(text) > 80: return
        col = wcol(code, text)
        if not col: return
        r = self.rows.setdefault(key, dict(meta, id=key, _c=collections.defaultdict(list)))
        v = fix_cell(col, text)
        if v not in r['_c'][col] and len(r['_c'][col]) < 4: r['_c'][col].append(v)
    def df(self, min_turkic=2):
        out = []
        for r in self.rows.values():
            cs = r.pop('_c'); isos = {c.split('_')[0] for c in cs if c.split('_')[0] in TURKIC3}
            if len(isos) < min_turkic: continue
            for c, v in cs.items(): r[c] = '; '.join(v)
            r['n_turkic'] = len(isos); out.append(r)
        return pd.DataFrame(out)
def save(df, name, meta_cols):
    lang = [c for c in df.columns if re.fullmatch(r'[a-z]{3}_(Latn|Cyrl|Arab|Orkh|Trsc)', c)]
    order = [c for c in ALL_COLS if c in lang] + sorted([c for c in lang if c not in ALL_COLS], key=lambda c: -df[c].notna().sum())
    df = df[[c for c in meta_cols if c in df.columns] + order]
    df = df.astype(object).where(df.notna(), None)
    pq.write_table(pa.Table.from_pandas(df, preserve_index=False), f'{WD}/{name}.parquet', compression='zstd')
    print(f'[words] {name}: {len(df)} qator, {len(order)} til ustuni; n_turkic taqsimoti: {df["n_turkic"].value_counts().sort_index().to_dict() if "n_turkic" in df else ""}', flush=True)

META = ['id', 'source', 'type', 'concept_eng', 'gloss', 'pos', 'proto_turkic', 'n_turkic']

# ---------------- Wiktionary ----------------
if want('wikt'):
    TR = Rows(True); PR = Rows(True); ET = collections.defaultdict(lambda: collections.defaultdict(list)); proto_meta = {}
    def walk(desc, key, meta, depth=0):
        for d in desc or []:
            lc = d.get('lang_code'); w = d.get('word')
            if lc and w and lc not in ('unknown',) and not lc.endswith('-pro'):
                PR.cell(key, meta, lc, w)
            walk(d.get('descendants'), key, meta, depth + 1)
    n = 0
    with open(f'{WORK}/wikt/filtered.jsonl', encoding='utf-8') as f:
        for line in f:
            try: d = json.loads(line)
            except Exception: continue
            lc = d.get('lang_code'); n += 1
            if lc == 'en' and d.get('translations'):
                word, pos = d.get('word'), d.get('pos')
                for t in d['translations']:
                    code = t.get('code') or t.get('lang_code'); w = t.get('word')
                    if not code or not w: continue
                    if WISO.get(code, code) not in TURKIC3: continue
                    sense = (t.get('sense') or '').strip()
                    key = 'wikt:' + hashlib.md5(f'{word}|{pos}|{sense}'.encode()).hexdigest()[:14]
                    TR.cell(key, {'source': 'Wiktionary-translations', 'type': 'concept', 'concept_eng': word, 'gloss': sense[:200], 'pos': pos}, code, w)
            elif lc == 'trk-pro':
                word, pos = d.get('word'), d.get('pos')
                gl = '; '.join(g for s in d.get('senses', []) for g in (s.get('glosses') or [])[:1])[:200]
                key = 'wiktproto:' + hashlib.md5(f'{word}|{pos}'.encode()).hexdigest()[:14]
                meta = {'source': 'Wiktionary-ProtoTurkic', 'type': 'cognate_set', 'proto_turkic': '*' + word.lstrip('*'), 'concept_eng': gl, 'gloss': gl, 'pos': pos}
                proto_meta.setdefault(word.lstrip('*'), []).append((key, meta))
                PR.rows.setdefault(key, dict(meta, id=key, _c=collections.defaultdict(list)))
                walk(d.get('descendants'), key, meta)
            elif lc and WISO.get(lc, lc) in TURKIC3 and d.get('etymology_templates'):
                for tpl in d['etymology_templates']:
                    a = tpl.get('args') or {}
                    if tpl.get('name') in ('inh', 'inh+', 'der', 'der+', 'inherited', 'derived', 'uder') and a.get('2') == 'trk-pro' and a.get('3'):
                        pf = a['3'].lstrip('*').strip()
                        if pf and pf != '-':
                            gl = '; '.join(g for s in d.get('senses', []) for g in (s.get('glosses') or [])[:1])[:120]
                            ET[pf][lc].append((d.get('word'), gl))
                        break
    # etimologiya shablonlaridan olingan reflekslarni pra-turkiy sahifalarga qo'shish
    added = new = 0
    for pf, bylang in ET.items():
        targets = proto_meta.get(pf)
        if targets and len(targets) == 1:
            key, meta = targets[0]
            for lc, ws in bylang.items():
                for w, _ in ws[:3]:
                    PR.cell(key, meta, lc, w); added += 1
        elif not targets:
            key = 'wiktetym:' + hashlib.md5(pf.encode()).hexdigest()[:14]
            gls = collections.Counter(g for ws in bylang.values() for _, g in ws if g).most_common(1)
            meta = {'source': 'Wiktionary-etymology', 'type': 'cognate_set', 'proto_turkic': '*' + pf, 'concept_eng': gls[0][0] if gls else None, 'gloss': gls[0][0] if gls else None, 'pos': None}
            for lc, ws in bylang.items():
                for w, _ in ws[:3]: PR.cell(key, meta, lc, w)
            new += 1
    print(f'  wikt: {n} yozuv; tarjima kontseptlari={len(TR.rows)}; pra-turkiy sahifalar={len(proto_meta)}; etimologiyadan qo\'shildi={added}, yangi to\'plamlar={new}')
    save(TR.df(), 'wikt_translations', META)
    save(PR.df(), 'wikt_cognates', META)

# ---------------- NorthEuraLex ----------------
if want('nelex'):
    P = {r['ID']: r for r in csv.DictReader(open(f'{RAW}/lexibank/northeuralex/parameters.csv', encoding='utf-8'))}
    R = Rows()
    for r in csv.DictReader(open(f'{RAW}/lexibank/northeuralex/forms.csv', encoding='utf-8')):
        l = r['Language_ID']
        if l not in ('tur','azj','uzn','kaz','bak','tat','sah','chv','eng','rus'): continue
        p = P[r['Parameter_ID']]; key = 'nelex:' + r['Parameter_ID']
        R.cell(key, {'source': 'NorthEuraLex', 'type': 'concept', 'concept_eng': p['Name'], 'gloss': p.get('Concepticon_Gloss'), 'pos': (p.get('NorthEuralex_Gloss') or '').split('::')[-1]}, l, r['Value'])
    save(R.df(), 'northeuralex', META)

# ---------------- Savelyev & Robbeets (kognatlar, transkripsiyada) ----------------
if want('savelyev'):
    P = {r['ID']: r for r in csv.DictReader(open(f'{RAW}/lexibank/savelyevturkic/parameters.csv', encoding='utf-8'))}
    F = {r['ID']: r for r in csv.DictReader(open(f'{RAW}/lexibank/savelyevturkic/forms.csv', encoding='utf-8'))}
    rows = {}
    for c in csv.DictReader(open(f'{RAW}/lexibank/savelyevturkic/cognates.csv', encoding='utf-8')):
        f = F[c['Form_ID']]; p = P[f['Parameter_ID']]; key = f"savelyev:{f['Parameter_ID']}:{c['Cognateset_ID']}"
        r = rows.setdefault(key, {'id': key, 'source': 'Savelyev-Robbeets-2020', 'type': 'cognate_set', 'concept_eng': p['Name'], 'gloss': p['Concepticon_Gloss'], 'cognateset_id': c['Cognateset_ID'], 'root': c.get('Root') or None})
        col = f['Language_ID']; v = clean_w(f['Value'])
        if v: r[col] = (r[col] + '; ' + v) if col in r else v
    df = pd.DataFrame(list(rows.values()))
    lang = [c for c in df.columns if c not in ('id','source','type','concept_eng','gloss','cognateset_id','root')]
    df['n_turkic'] = df[lang].notna().sum(axis=1)
    df = df[['id','source','type','concept_eng','gloss','cognateset_id','root','n_turkic'] + sorted(lang)]
    df = df.astype(object).where(df.notna(), None)
    pq.write_table(pa.Table.from_pandas(df, preserve_index=False), f'{WD}/savelyev_cognates.parquet', compression='zstd')
    print(f'[words] savelyev_cognates: {len(df)} kognat to\'plami, {len(lang)} til; >=2 til: {(df.n_turkic>=2).sum()}')

# ---------------- GATITOS ----------------
if want('gatitos'):
    import ast
    R = Rows()
    for f, code in [('en_ba','ba'), ('en_crh-Latn','crh'), ('en_crh','crh'), ('en_cv','cv'), ('en_kaa','kaa'), ('en_sah','sah'), ('en_tyv','tyv')]:
        for line in open(f'{HF}/google__smol/gatitos__{f}.jsonl', encoding='utf-8'):
            d = json.loads(line); src = d['src']; trgs = d['trgs']
            if isinstance(trgs, str):
                try: trgs = ast.literal_eval(trgs)
                except Exception: trgs = [trgs]
            key = 'gatitos:' + hashlib.md5(src.encode()).hexdigest()[:14]
            for t in trgs: R.cell(key, {'source': 'GATITOS', 'type': 'concept', 'concept_eng': src, 'gloss': None, 'pos': None}, code, t)
    save(R.df(), 'gatitos', META)

# ---------------- CLDR ----------------
if want('cldr'):
    LOC = {'en':'en','ru':'ru','tr':'tr','az':'az','az-Cyrl':'az','az-Arab':'azb','uz':'uz','uz-Cyrl':'uz','uz-Arab':'uzs','kk':'kk','kk-Arab':'kk','kk-Latn':'kk','ky':'ky','tk':'tk','tt':'tt','ba':'ba','ug':'ug','cv':'cv','sah':'sah',
           'kaa':'kaa','kaa-Cyrl':'kaa','crh':'crh','tyv':'tyv','gag':'gag','kum':'kum','nog':'nog','alt':'alt','kjh':'kjh','krc':'krc'}
    def flat(loc):
        out = {}
        def g(fn):
            p = f'{RAW}/cldr/{loc}/{fn}'
            return json.load(open(p, encoding='utf-8'))['main'][loc] if os.path.exists(p) else None
        d = g('territories.json')
        if d:
            for k, v in d['localeDisplayNames']['territories'].items():
                if '-alt-' not in k and not k.isdigit(): out[f'territory:{k}'] = v
        d = g('languages.json')
        if d:
            for k, v in d['localeDisplayNames']['languages'].items():
                if '-alt-' not in k: out[f'language:{k}'] = v
        d = g('ca-gregorian.json')
        if d:
            c = d['dates']['calendars']['gregorian']
            for k, v in c['months']['stand-alone']['wide'].items(): out[f'month:{k}'] = v
            for k, v in c['days']['stand-alone']['wide'].items(): out[f'day:{k}'] = v
            for k, v in c['quarters']['stand-alone']['wide'].items(): out[f'quarter:{k}'] = v
        d = g('dateFields.json')
        if d:
            for k, v in d['dates']['fields'].items():
                if '-' in k: continue
                if 'displayName' in v: out[f'field:{k}'] = v['displayName']
                for rk in ('relative-type--1', 'relative-type-0', 'relative-type-1'):
                    if rk in v: out[f'field:{k}:{rk}'] = v[rk]
        d = g('units.json')
        if d:
            for k, v in d['units']['long'].items():
                if isinstance(v, dict) and 'displayName' in v: out[f'unit:{k}'] = v['displayName']
        d = g('currencies.json')
        if d:
            for k, v in d['numbers']['currencies'].items():
                if 'displayName' in v: out[f'currency:{k}'] = v['displayName']
        return out
    en = flat('en'); R = Rows()
    for loc, code in LOC.items():
        if not os.path.isdir(f'{RAW}/cldr/{loc}'): continue
        fl = flat(loc); n = 0
        for k, v in fl.items():
            if k not in en: continue
            if loc != 'en' and v == en[k] and loc not in ('tr', 'az', 'uz', 'tk'): continue   # tarjima qilinmagan fallback
            if loc != 'en' and v == k.split(':')[-1]: continue
            want_sc = {'az-Cyrl':'Cyrl','az-Arab':'Arab','uz':'Latn','uz-Cyrl':'Cyrl','uz-Arab':'Arab','kk':'Cyrl','kk-Arab':'Arab','kk-Latn':'Latn','ky':'Cyrl','tt':'Cyrl','ba':'Cyrl','ug':'Arab','cv':'Cyrl','sah':'Cyrl','tyv':'Cyrl','ru':'Cyrl','tr':'Latn','az':'Latn','tk':'Latn','en':'Latn','kaa':'Latn','kaa-Cyrl':'Cyrl'}.get(loc)
            if want_sc and script_of(v) != want_sc: continue
            R.cell('cldr:' + k, {'source': 'CLDR', 'type': 'term', 'concept_eng': en[k], 'gloss': k.split(':')[0], 'pos': None}, code, v); n += 1
        print('   cldr', loc, len(fl), '->', n)
    save(R.df(), 'cldr', META)
print('W01 DONE')
