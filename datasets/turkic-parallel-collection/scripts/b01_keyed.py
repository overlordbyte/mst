#!/usr/bin/env python3
"""b01 — tabiiy kalitli (id / oyat / modda) N-way manbalar."""
import sys, os, re, json, gzip, zipfile, tarfile, io, ast, hashlib, requests, glob
import pandas as pd, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(__file__))
from common import *
HF = f'{RAW}/hf'
only = set(sys.argv[1:])
def want(n): return not only or n in only

# ---------------- FLORES-200 ----------------
if want('flores'):
    FL = ['azb_Arab','azj_Latn','bak_Cyrl','crh_Latn','kaz_Cyrl','kir_Cyrl','tat_Cyrl','tuk_Latn','tur_Latn','uig_Arab','uzn_Latn','eng_Latn','rus_Cyrl']
    w = Wide(); tf = tarfile.open(f'{RAW}/flores/flores200_dataset.tar.gz')
    names = {m.name.lstrip('./'): m for m in tf.getmembers()}
    for split in ('dev', 'devtest'):
        for l in FL:
            lines = tf.extractfile(names[f'flores200_dataset/{split}/{l}.{split}']).read().decode('utf-8').split('\n')
            if lines[-1] == '': lines = lines[:-1]
            w.add([f'flores200:{split}:{i+1}' for i in range(len(lines))], None, lines, 'FLORES-200', trust_col=l)
    save_block(w.df(), 'flores200')
    register('FLORES-200', tier='A_gold_nway', domain='wiki/general', license='CC BY-SA 4.0', align='native id', origin='professional human translation (en→X)',
             url='https://github.com/facebookresearch/flores', split='benchmark', note="Baholash to'plami: o'qitishga qo'shilsa test sifatida ishlatib bo'lmaydi. FLORES+ (gated) da qo'shimcha chv, kaa, kjh, tyv, uzs bor.")

# ---------------- NTREX-128 ----------------
if want('ntrex'):
    d = pq.read_table(f'{RAW}/ntrex/test.parquet').to_pandas()
    M = {'tuk_Latn':'tuk_Latn','kir_Cyrl':'kir_Cyrl','tur_Latn':'tur_Latn','uzb_Latn':'uzn_Latn','kaz_Cyrl':'kaz_Cyrl','tat_Cyrl':'tat_Cyrl','aze_Latn':'azj_Latn','bak_Cyrl':'bak_Cyrl','uig_Arab':'uig_Arab','eng_Latn':'eng_Latn','rus_Cyrl':'rus_Cyrl'}
    w = Wide(); keys = [f'ntrex128:{i+1}' for i in range(len(d))]
    for src, col in M.items(): w.add(keys, None, d[src].tolist(), 'NTREX-128', trust_col=col)
    save_block(w.df(), 'ntrex128')
    register('NTREX-128', tier='A_gold_nway', domain='news', license='CC BY-SA 4.0', align='native line', origin='professional human translation (en→X)',
             url='https://github.com/MicrosoftTranslator/NTREX', split='benchmark', note="Baholash to'plami (WMT19 newstest).")

# ---------------- X-WMT (TIL) ----------------
if want('xwmt'):
    z = zipfile.ZipFile(f'{RAW}/xwmt/test.zip'); w = Wide()
    rd = lambda p: z.read(p).decode('utf-8').split('\n')
    en_ref = [x for x in rd('test/en-ru/en-ru.en.txt') if x.strip()]
    key_of = {norm_key(t): f'xwmt:{i+1}' for i, t in enumerate(en_ref)}
    w.add(list(key_of.values()), 'en', en_ref, 'X-WMT')
    for x in ['ru','az','ba','kaa','kk','ky','sah','tr','uz']:
        en = rd(f'test/en-{x}/en-{x}.en.txt'); tg = rd(f'test/en-{x}/en-{x}.{x}.txt')
        ks, ts = [], []
        for e, t in zip(en, tg):
            k = key_of.get(norm_key(e))
            if k and t.strip(): ks.append(k); ts.append(t)
        n = w.add(ks, x, ts, 'X-WMT'); print('  xwmt', x, len(tg), '->', n)
    save_block(w.df(), 'xwmt')
    register('X-WMT', tier='A_gold_nway', domain='news', license='MIT (HF card)', align='English source sentence', origin='professional + volunteer human translation of WMT20 en-ru test',
             url='https://github.com/turkic-interlingua/til-mt', split='benchmark', note='Mirzakhalov et al. 2021; qisman tarjima (300–1000 gap).')

# ---------------- Belebele (savol-javoblar) ----------------
if want('belebele'):
    w = Wide()
    for l in ['azj_Latn','kaz_Cyrl','kir_Cyrl','tur_Latn','uzn_Latn','eng_Latn','rus_Cyrl']:
        rows = [json.loads(x) for x in open(f'{HF}/facebook__belebele/data__{l}.jsonl', encoding='utf-8')]
        ks, ts = [], []
        for r in rows:
            h = hashlib.md5(r['link'].encode()).hexdigest()[:8]
            for f in ('question','mc_answer1','mc_answer2','mc_answer3','mc_answer4'):
                ks.append(f"belebele:{h}:{r['question_number']}:{f}"); ts.append(r[f])
        assert len(set(ks)) == len(ks), l
        w.add(ks, None, ts, 'Belebele', trust_col=l)
    save_block(w.df(), 'belebele')
    register('Belebele', tier='A_gold_nway', domain='reading-comprehension Q&A', license='CC BY-SA 4.0', align='native id', origin='human translation (en→X)',
             url='https://huggingface.co/datasets/facebook/belebele', split='benchmark', note="Faqat savol va javob variantlari olingan (matn parchasi FLORES bilan bir xil).")

# ---------------- UDHR ----------------
if want('udhr'):
    ix = open(f'{RAW}/udhr/index.xml', encoding='utf-8').read()
    T = {'tur','azj','azb','uzn','uzs','kaz','kir','tuk','tat','bak','uig','crh','kaa','chv','sah','tyv','kjh','alt','gag','krc','kum','nog','cjs','slr','dlg','eng','rus'}
    w = Wide()
    for m in re.finditer(r"<udhr f='([^']*)'\s+iso639-3='([^']*)'\s+iso15924='([^']*)'", ix):
        f, iso, scr = m.groups()
        if iso not in T or f == '032': continue
        p = f'{RAW}/udhr/udhr_{f}.xml'
        if not os.path.exists(p):
            r = requests.get(f'https://raw.githubusercontent.com/unicode-org/udhr/main/data/udhr/udhr_{f}.xml', timeout=60)
            if r.status_code != 200: print('  udhr yo\'q', f); continue
            open(p, 'wb').write(r.content)
        x = open(p, encoding='utf-8').read()
        ks, ts = [], []
        def txt(s): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()
        pre = re.search(r'<preamble>(.*?)</preamble>', x, re.S)
        if pre:
            body = re.sub(r'<title>.*?</title>', '', pre.group(1), flags=re.S)
            ks.append('udhr:preamble'); ts.append(txt(body))
        for am in re.finditer(r'<article number="(\d+)">(.*?)</article>', x, re.S):
            body = re.sub(r'<title>.*?</title>', '', am.group(2), flags=re.S)
            body = re.sub(r"<listitem tag='([^']*)'>", r' \1 ', body)
            ks.append(f'udhr:art{int(am.group(1)):02d}'); ts.append(txt(body))
        code = iso
        n = w.add(ks, code, ts, 'UDHR'); print('  udhr', f, iso, scr, len(ks), '->', n)
    save_block(w.df(), 'udhr')
    register('UDHR', tier='A_gold_nway', domain='legal/human rights', license='Public domain (UN OHCHR; Unicode UDHR project)', align='article number', origin='official/human translations',
             url='https://github.com/unicode-org/udhr', split='train', note='Modda darajasida hizalangan (30 modda + muqaddima).')

# ---------------- SMOL (SmolSent / SmolDoc) ----------------
if want('smol'):
    w = Wide()
    def jl(p): return [json.loads(x) for x in open(p, encoding='utf-8')]
    def lst(s):
        if isinstance(s, list): return s
        try: return json.loads(s)
        except Exception: return ast.literal_eval(s)
    a = jl(f'{HF}/google__smol/smolsent__en_tyv.jsonl')
    en_by_id = {r['id']: r['src'] for r in a}
    w.add([f"smolsent:{r['id']}" for r in a], 'en', [r['src'] for r in a], 'SMOL')
    w.add([f"smolsent:{r['id']}" for r in a], 'tyv', [r['trg'] for r in a], 'SMOL')
    key2id = {norm_key(v): k for k, v in en_by_id.items()}
    c = pq.read_table(f'{HF}/alexantonov__smolsent_chuvash/data__train-00000-of-00001.parquet').to_pandas()
    c['sid'] = [key2id.get(norm_key(e)) for e in c['en']]
    print('  smolsent chv en-matn bo\'yicha mos:', int(c['sid'].notna().sum()), '/', len(c))
    c = c[c['sid'].notna()]
    w.add([f'smolsent:{i}' for i in c['sid']], 'cv', c['cv'].tolist(), 'SMOL')
    w.add([f'smolsent:{i}' for i in c['sid']], 'ru', c['ru'].tolist(), 'SMOL')
    # kjh: manba ruscha -> inglizcha (Agisight/google-smol-en-ru orqali)
    ag = pd.read_csv(f'{HF}/Agisight__google-smol-en-ru/smolsent.csv')
    ru2id = {}
    for _, r in ag.iterrows():
        sid = key2id.get(norm_key(str(r['en'])))
        if sid is None: continue
        for col in ag.columns[[0, 2]]:
            if isinstance(r[col], str) and r[col].strip(): ru2id[norm_key(r[col])] = sid
    for _, r in c.iterrows(): ru2id.setdefault(norm_key(r['ru']), r['sid'])
    k = jl(f'{HF}/google__smol/smolsent__ru_kjh.jsonl')
    kk = [(ru2id.get(norm_key(r['src'])), r['trg']) for r in k]
    kk = [(a_, b_) for a_, b_ in kk if a_ is not None]
    print('  smolsent kjh ru-matn bo\'yicha mos:', len(kk), '/', len(k))
    w.add([f'smolsent:{a_}' for a_, _ in kk], 'kjh', [b_ for _, b_ in kk], 'SMOL')
    # SmolDoc: gap ro'yxatlari uzunligi mos kelgandagina
    d = jl(f'{HF}/google__smol/smoldoc__en_tyv.jsonl'); ref = {}
    for r in d:
        s, t = lst(r['srcs']), lst(r['trgs'])
        if len(s) == len(t):
            ref[r['id']] = len(s)
            ks = [f"smoldoc:{r['id']}:{i}" for i in range(len(s))]
            w.add(ks, 'en', s, 'SMOL'); w.add(ks, 'tyv', t, 'SMOL')
    c = pq.read_table(f'{HF}/alexantonov__smoldoc_chuvash/data__train-00000-of-00001.parquet').to_pandas()
    for _, r in c.iterrows():
        try: cv, ru = lst(r['cv']), lst(r['ru'])
        except Exception: continue
        if ref.get(r['id']) == len(cv):
            ks = [f"smoldoc:{r['id']}:{i}" for i in range(len(cv))]
            w.add(ks, 'cv', cv, 'SMOL')
            if len(ru) == len(cv): w.add(ks, 'ru', ru, 'SMOL')
    for r in jl(f'{HF}/google__smol/smoldoc__ru_kjh.jsonl'):
        t = lst(r['trgs'])
        if ref.get(r['id']) == len(t):
            w.add([f"smoldoc:{r['id']}:{i}" for i in range(len(t))], 'kjh', t, 'SMOL')
    save_block(w.df(), 'smol')
    register('SMOL', tier='A_gold_nway', domain='general (sentences, dialogues)', license='CC BY 4.0 (google/smol); chv: alexantonov (license not stated)', align='native id',
             origin='professional human translation (en→tyv, ru→kjh), community (chv)', url='https://huggingface.co/datasets/google/smol', split='train', note='SmolSent 863 gap + SmolDoc.')

# ---------------- OLDI Seed ----------------
if want('seed'):
    w = Wide()
    for l in ['crh_Latn','kir_Cyrl','eng_Latn']:
        rows = [json.loads(x) for x in open(f'{HF}/openlanguagedata__oldi_seed/seed__{l}.jsonl', encoding='utf-8')]
        w.add([f"oldi_seed:{r['id']}" for r in rows], None, [r['text'] for r in rows], 'OLDI-Seed', trust_col=l)
    save_block(w.df(), 'oldi_seed')
    register('OLDI-Seed', tier='A_gold_nway', domain='wiki/general', license='CC BY-SA 4.0', align='native id', origin='human translation (crh); LLM draft + human post-edit (kir)',
             url='https://huggingface.co/datasets/openlanguagedata/oldi_seed', split='train', note="O'qitish uchun mo'ljallangan seed ma'lumot.")

# ---------------- Kichkina shahzoda (averoo) + SUMI ----------------
if want('lrpc'):
    d = pq.read_table(f'{HF}/averoo__low_resource_parallel_corpora/data__sentences.parquet').to_pandas(); w = Wide()
    ks = [f'littleprince:{i}' for i in d['id']]
    for c in ['ru','sah','ba','tt','krc','cv','alt','kjh']: w.add(ks, c, d[c].tolist(), 'LittlePrince-RU-minorities')
    save_block(w.df(), 'littleprince')
    register('LittlePrince-RU-minorities', tier='A_gold_nway', domain='fiction', license='other (see dataset card); translations © translators', align='native id (sentence-aligned by dataset authors)',
             origin='published human literary translations', url='https://huggingface.co/datasets/averoo/low_resource_parallel_corpora', split='train', note='"Kichkina shahzoda" — sah, bak, tat, krc, chv, alt, kjh.')
    d = pq.read_table(f'{HF}/averoo__sumi/data__prompts.parquet').to_pandas(); w = Wide(); ks = [f'sumi:{i}' for i in range(len(d))]
    w.add(ks, 'ru', d['ru'].tolist(), 'SUMI-prompts')
    for c in ['alt','ba','cv','kjh','kk','sah','tt']:
        m = (d[f'{c}_source'] == 'human')
        w.add([k for k, f in zip(ks, m) if f], c, d.loc[m, c].tolist(), 'SUMI-prompts')
    save_block(w.df(), 'sumi')
    register('SUMI-prompts', tier='A_gold_nway', domain='instructions/prompts', license='CC BY 4.0', align='native row', origin='human translation (faqat source=human kataklar olingan)',
             url='https://huggingface.co/datasets/averoo/sumi', split='train', note='124 ta qisqa ko\'rsatma.')

# ---------------- MASSIVE ----------------
if want('massive'):
    w = Wide()
    for l, code in [('az','az'),('tr','tr'),('en','en'),('ru','ru')]:
        for sp in ('train','validation','test'):
            rows = [json.loads(x) for x in gzip.open(f'{HF}/mteb__amazon_massive_intent/{sp}__{l}.json.gz', 'rt', encoding='utf-8')]
            w.add([f"massive:{r['id']}" for r in rows], code, [r['text'] for r in rows], 'MASSIVE')
    save_block(w.df(), 'massive')
    register('MASSIVE', tier='B_multiway_human', domain='voice-assistant utterances', license='CC BY 4.0', align='native id', origin='professional human localization (en→X)',
             url='https://huggingface.co/datasets/AmazonScience/massive', split='train', note="Lokalizatsiya: atoqli otlar mahalliylashtirilgan bo'lishi mumkin.")

# ---------------- Qur'on ----------------
if want('quran'):
    def load_fa(e):
        d = json.load(open(f'{RAW}/quran/{e}.json', encoding='utf-8'))['quran']
        return {f"{r['chapter']}:{r['verse']}": r['text'] for r in d}
    def load_qe(k):
        out = {}
        for s in range(1, 115):
            for r in json.load(open(f'{RAW}/quranenc/{k}/{s}.json', encoding='utf-8'))['result']:
                out[f"{r['sura']}:{r['aya']}"] = r['translation']
        return out
    def tidy(t):
        t = re.sub(r'\([^()]{80,}\)', ' ', t)            # uzun sharhlar
        t = re.sub(r'\[\d+\]|\*+|\(\d+\)', ' ', t)        # izoh belgilari
        return t
    ED = {  # til kodi -> variantlar ro'yxati
        'az': [('fa','aze_alikhanmusayev'), ('fa','aze_vasimmammadaliy')],
        'kk': [('fa','kaz_khalifahaltai'), ('fa','kaz_khalifahaltaich')],
        'ky': [('fa','kir_shamsaldinhakim')],
        'tt': [('fa','tat_yakubibnnugman')],
        'tr': [('fa','tur_diyanetisleri'), ('fa','tur_diyanetvakfi'), ('fa','tur_suatyildirim')],
        'ug': [('fa','uig_muhammadsaleh')],
        'uz': [('fa','uzb_muhammadsodikmu'), ('fa','uzb_alauddinmansour'), ('qe','uzbek_rwwad')],
        'en': [('fa','eng_ummmuhammad'), ('fa','eng_mustafakhattaba'), ('fa','eng_abdelhaleem')],
        'ru': [('fa','rus_elmirkuliev'), ('fa','rus_abuadel'), ('fa','rus_ministryofawqaf')],
    }
    w = Wide()
    for code, eds in ED.items():
        for v, (kind, e) in enumerate(eds, 1):
            d = load_fa(e) if kind == 'fa' else load_qe(e)
            ks = [f'quran:v{v}:{k}' for k in d]; ts = [tidy(t) if t else t for t in d.values()]
            n = w.add(ks, code, ts, "Quran-translations"); print('  quran', code, v, e, len(d), '->', n)
    save_block(w.df(), 'quran')
    register('Quran-translations', tier='B_multiway_human', domain='religious', license='Translators\' copyright; Tanzil / QuranEnc terms (non-commercial, attribution, no modification)', align='sura:ayah',
             origin='published human translations', url='https://github.com/fawazahmed0/quran-api ; https://quranenc.com', split='train',
             note="v1/v2/v3 — har til uchun turli tarjimon nashrlari. O'zbekcha nashrlar kirillda (uzn_Cyrl). Uzun qavs ichidagi sharhlar olib tashlangan.")

# ---------------- Bibliya (BibleNLP / eBible) ----------------
if want('bible'):
    os.makedirs(f'{RAW}/biblenlp', exist_ok=True)
    def get(name):
        p = f'{RAW}/biblenlp/{name.replace("/","__")}'
        if not os.path.exists(p):
            r = requests.get(f'https://raw.githubusercontent.com/BibleNLP/ebible/main/{name}', timeout=180); r.raise_for_status(); open(p, 'wb').write(r.content)
        return open(p, encoding='utf-8').read().split('\n')
    vref = [x for x in get('metadata/vref.txt') if x]
    w = Wide()
    for f, code, force in [('azb-azb','az',None), ('tur-turytc','tr',None), ('uig-uigara','ug','uig_Arab'), ('uig-uigcyr','ug','uig_Cyrl'), ('uig-uiglat','ug','uig_Latn'), ('eng-engwebp','en',None), ('rus-russyn','ru',None)]:
        L = get(f'corpus/{f}.txt')[:len(vref)]
        L += [''] * (len(vref) - len(L))
        ks, ts = [], []
        for i, t in enumerate(L):
            t = t.strip()
            if not t or t == '<range>': continue
            if i + 1 < len(L) and L[i+1].strip() == '<range>': continue   # birlashtirilgan oyatlar (1:n) tashlanadi
            ks.append('bible:' + vref[i].replace(' ', '.')); ts.append(t)
        n = w.add(ks, code, ts, 'eBible', force_col=force); print('  bible', f, len(ks), '->', n)
    save_block(w.df(), 'bible')
    register('eBible', tier='B_multiway_human', domain='religious', license='azj: CC BY-NC; tur (YTC): CC BY-ND; uig: CC BY-SA; eng WEB / rus Synodal: public domain', align='verse reference (BibleNLP vref, versification-mapped)',
             origin='published human translations', url='https://github.com/BibleNLP/ebible ; https://ebible.org', split='train', note="Birlashtirilgan (range) oyatlar tashlangan. Uyg'ur 3 yozuvda (arab, kirill, lotin).")
print('B01 DONE')
