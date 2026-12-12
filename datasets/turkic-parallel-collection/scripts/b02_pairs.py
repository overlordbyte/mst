#!/usr/bin/env python3
"""b02 — barcha juftlik (bitext) manbalarini normalizatsiya qilib work/pairs/<guruh>/ ga yozadi.
Chiqish ustunlari: src, a_col, a_text, b_col, b_text [, score]"""
import sys, os, re, json, zipfile, tarfile, io, csv, glob
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
sys.path.insert(0, os.path.dirname(__file__))
from common import *
HF = f'{RAW}/hf'
only = set(sys.argv[1:])
def want(n): return not only or n in only
STATS = {}

def emit(group, src, tag, code_a, A, code_b, B, score=None, l10n=False, max_len=1000, ratio=3.5, force_a=None, force_b=None):
    """A, B — bir xil uzunlikdagi matn ro'yxatlari. Tozalash + filtrlar + parquet."""
    n0 = min(len(A), len(B))
    if n0 == 0: return 0
    A, B = A[:n0], B[:n0]
    if l10n:  # UI tezkor tugma belgilarini olib tashlash (_File, &Open)
        A = pc.replace_substring_regex(pa.array(A, type=pa.string()), r'[_&](\p{L})', r'\1')
        B = pc.replace_substring_regex(pa.array(B, type=pa.string()), r'[_&](\p{L})', r'\1')
    ca, ta = route(code_a, A, force_col=force_a); cb, tb = route(code_b, B, force_col=force_b)
    keep = np.array([x is not None for x in ca], dtype=bool) & np.array([x is not None for x in cb], dtype=bool)
    ta_a, tb_a = pa.array(ta, type=pa.string()), pa.array(tb, type=pa.string())
    la = pc.fill_null(pc.utf8_length(ta_a), 0).to_numpy(zero_copy_only=False); lb = pc.fill_null(pc.utf8_length(tb_a), 0).to_numpy(zero_copy_only=False)
    keep &= (la <= max_len) & (lb <= max_len) & (la >= 1) & (lb >= 1)
    mx, mn = np.maximum(la, lb), np.maximum(np.minimum(la, lb), 1)
    keep &= ~((mx > 24) & (mx / mn > ratio))                       # uzunlik nisbati
    same = pc.fill_null(pc.equal(pc.utf8_lower(ta_a), pc.utf8_lower(tb_a)), False).to_numpy(zero_copy_only=False)
    keep &= ~same                                                  # tarjima qilinmagan (aynan nusxa)
    idx = np.nonzero(keep)[0]
    if len(idx) == 0: return 0
    d = {'src': pa.array([src] * len(idx), type=pa.string()),
         'a_col': pa.array(ca[idx].tolist(), type=pa.string()), 'a_text': ta_a.take(pa.array(idx)),
         'b_col': pa.array(cb[idx].tolist(), type=pa.string()), 'b_text': tb_a.take(pa.array(idx))}
    if score is not None:
        d['score'] = pa.array(np.asarray(score[:n0], dtype='float32')[idx])
    os.makedirs(f'{PAIRS}/{group}', exist_ok=True)
    pq.write_table(pa.table(d), f'{PAIRS}/{group}/{src}__{tag}.parquet', compression='zstd')
    STATS[f'{group}/{src}/{tag}'] = (n0, len(idx))
    return len(idx)

# ---------------- OPUS ----------------
GROUPS = {'TED2020':'talks','QED':'talks','NeuLab-TedTalks':'talks','OpenSubtitles':'subs','wikimedia':'wikimedia',
          'WMT-News':'news','News-Commentary':'news','ELRC-wikipedia_health':'news','ELRC-5042-Kazakh_Legal_MT':'news',
          'GNOME':'l10n','KDE4':'l10n','Ubuntu':'l10n','translatewiki':'l10n','tldr-pages':'l10n',
          'ChuBiCo':'misc','GoURMET':'misc','NLLB':'mined','WikiMatrix':'mined'}
if want('opus'):
    sel = json.load(open(f'{WORK}/opus_selected.json'))
    for x in sorted(sel, key=lambda x: (x['corpus'], x['source'], x['target'])):
        c, s, t = x['corpus'], x['source'], x['target']; g = GROUPS[c]
        if only and not ({'opus'} & only): continue
        if os.path.exists(f'{PAIRS}/{g}/{c}__{s}-{t}.parquet') or (c == 'GoURMET' and {s, t} == {'en', 'tr'}): continue
        p = f'{RAW}/opus/{c}/{s}-{t}.zip'
        try:
            z = zipfile.ZipFile(p); nm = z.namelist()
            fa = [n for n in nm if n.endswith(f'.{s}-{t}.{s}')][0]; fb = [n for n in nm if n.endswith(f'.{s}-{t}.{t}')][0]
            A = z.read(fa).decode('utf-8', 'replace').split('\n'); B = z.read(fb).decode('utf-8', 'replace').split('\n')
            sc = None
            if g == 'mined':
                fs = [n for n in nm if n.endswith('.scores')]
                if fs:
                    raw = z.read(fs[0]).decode().split('\n')
                    sc = [float(v) if v.strip() else np.nan for v in raw]
            if s.lower() not in CODE_MAP or t.lower() not in CODE_MAP: print('  kod yoq', c, s, t); continue
            n = emit(g, c, f'{s}-{t}', s, A, t, B, score=sc, l10n=(g == 'l10n'))
            print(f'  opus {c:24s} {s}-{t:9s} {min(len(A), len(B)):>8d} -> {n}', flush=True)
        except Exception as e:
            print('  XATO', c, s, t, repr(e)[:200], flush=True)

# ---------------- HF va boshqa bitextlar ----------------
if want('hf'):
    rd = lambda p: pq.read_table(p).to_pandas()
    def col(df, c): return df[c].astype(object).where(df[c].notna(), None).tolist()
    d = rd(f'{HF}/AigizK__bashkir-russian-parallel-corpora/data__train-00000-of-00001.parquet'); print(' bak-rus', emit('misc', 'AigizK-bak-rus', 'all', 'ba', col(d,'ba'), 'ru', col(d,'ru')))
    d = rd(f'{HF}/AigizK__tatar-russian-parallel-corpora/data__train-00000-of-00001.parquet'); print(' tat-rus', emit('misc', 'AigizK-tat-rus', 'all', 'tt', col(d,'tat'), 'ru', col(d,'rus')))
    d = rd(f'{HF}/alexantonov__chuvash_russian_parallel/data__train-00000-of-00001.parquet'); print(' chv-rus', emit('misc', 'alexantonov-chv-rus', 'all', 'cv', col(d,'chv'), 'ru', col(d,'ru')))
    d = rd(f'{HF}/alexantonov__chuvash_english_parallel/data__train-00000-of-00001.parquet'); print(' chv-eng', emit('misc', 'alexantonov-chv-eng', 'all', 'cv', col(d,'chv'), 'en', col(d,'en')))
    d = rd(f'{HF}/adeshkin__khakas-russian-parallel-corpus/data__train-00000-of-00001.parquet'); print(' kjh-rus', emit('misc', 'adeshkin-kjh-rus', 'all', 'kjh', col(d,'kjh'), 'ru', col(d,'ru')))
    d = rd(f'{HF}/adeshkin__russian-khakas-base-phrases/data__train-00000-of-00001.parquet'); print(' kjh-rus phr', emit('misc', 'adeshkin-kjh-rus-phrases', 'all', 'kjh', col(d,'kjh'), 'ru', col(d,'ru')))
    f = glob.glob(f'{HF}/Agisight__tyv-rus-200k/*.tsv')[0]
    d = pd.read_csv(f, sep='\t', quoting=csv.QUOTE_NONE, dtype=str, on_bad_lines='skip'); print(' tyv-rus', d.columns.tolist(), emit('misc', 'Agisight-tyv-rus', 'all', 'tyv', col(d,'tyv'), 'ru', col(d,'ru')))
    d = pd.read_csv(f'{HF}/Agisight__tyvan-russian-parallel-50k/rus_tyv_parallel_50k.tsv', sep='\t', quoting=csv.QUOTE_NONE, dtype=str, on_bad_lines='skip'); print(' tyv-rus50k', emit('misc', 'Agisight-tyv-rus-50k', 'all', 'tyv', col(d,'tyv'), 'ru', col(d,'ru')))
    z = zipfile.ZipFile(f'{HF}/wmt__yakut/data__yakut.zip'); L = z.read('yakut/sah-ru.parallel.uniq.tsv').decode('utf-8').split('\n')
    P = [x.split('\t') for x in L if x.count('\t') >= 1]; print(' sah-rus wmt', emit('misc', 'WMT-sah-rus', 'all', 'sah', [p[0] for p in P], 'ru', [p[1] for p in P]))
    d = rd(f'{HF}/averoo__sakha-russian-parallel-corpora-all/data__train-00000-of-00001.parquet'); print(' sah-rus averoo', emit('misc', 'averoo-sah-rus', 'all', 'sah', col(d,'sah'), 'ru', col(d,'ru')))
    d = rd(f'{HF}/lab-ii__yakut-translate/data__train-00000-of-00001.parquet'); tr = d['translation'].tolist()
    print(' sah-rus lab-ii', emit('misc', 'lab-ii-sah-rus', 'all', 'sah', [x.get('sah') for x in tr], 'ru', [x.get('ru') for x in tr]))
    d = rd(f'{HF}/TSjB__qarachay-malqar_russian_parallel_corpora/data__train-00000-of-00001.parquet'); print(' krc-rus', emit('misc', 'TSjB-krc-rus', 'all', 'krc', col(d,'krc'), 'ru', col(d,'rus')))
    d = rd(f'{HF}/Lil-Graver__small-altai-corpus-plus/data__train-00000-of-00001.parquet'); print(' alt-rus', emit('misc', 'LilGraver-alt-rus', 'all', 'alt', col(d,'Алтайский'), 'ru', col(d,'Русский')))
    d = pd.read_csv(f'{HF}/bekan__english_karakalpak_parallel_corpus_v10/en_kaa_v10_full_50K.csv', dtype=str); print(' kaa-eng bekan', emit('misc', 'bekan-kaa-eng', 'all', 'kaa', col(d,'kaa'), 'en', col(d,'en')))
    d = rd(f'{HF}/failed09__bashkir-multilingual-phrasebooks/reviewed.parquet'); print(' bak-rus phr', emit('misc', 'failed09-bak-rus-phrasebooks', 'all', 'ba', col(d,'text_ba'), 'ru', col(d,'text_ru')))
    for f, bc in [('kaa_uzb','uz'), ('kaa_rus','ru'), ('kaa_eng','en')]:
        d = rd(f'{RAW}/dilmash/{f}.parquet'); print(' dilmash', f, emit('misc', 'Dilmash', f, 'kaa', col(d,'src_sent'), bc, col(d,'tgt_sent')))
    d = rd(f'{HF}/tahrirchi__lutfiy/data__train-00000-of-00001.parquet'); u = d[d.src_lang == 'uzn_Latn']; e = d[d.src_lang == 'eng_Latn']
    print(' lutfiy uzn-uzs', emit('misc', 'Lutfiy', 'uzn-uzs', 'uz', col(u,'src_sent'), 'uzs', col(u,'tgt_sent'), force_a='uzn_Latn', force_b='uzs_Arab', ratio=6.0, max_len=3000))
    print(' lutfiy eng-uzs', emit('misc', 'Lutfiy', 'eng-uzs', 'en', col(e,'src_sent'), 'uzs', col(e,'tgt_sent'), force_b='uzs_Arab', ratio=6.0, max_len=3000))
    A = open(f'{HF}/Sanatbek__uzbek-kazakh-parallel-corpora/parallel_data__Languages.uz-kz.uz', encoding='utf-8').read().split('\n')
    B = open(f'{HF}/Sanatbek__uzbek-kazakh-parallel-corpora/parallel_data__Languages.uz-kz.kz', encoding='utf-8').read().split('\n')
    print(' uz-kk sanatbek', len(A), len(B), emit('unverified', 'Sanatbek-uzn-kaz', 'all', 'uz', A, 'kk', B))

# ---------------- Tatoeba ----------------
if want('tatoeba'):
    TL = {'tur','aze','uzb','kaz','kir','tuk','tat','bak','uig','crh','chv','sah','kaa','tyv','kjh','alt','gag','krc','kum','nog','ota','otk','cjs','dlg','sty','slr','kdr','chg','qxq'}
    PL = {'eng','rus'}
    tf = tarfile.open(f'{RAW}/tatoeba/sentences_detailed.tar.bz2'); fh = io.TextIOWrapper(tf.extractfile('sentences_detailed.csv'), encoding='utf-8', newline='')
    tk, pv = {}, {}
    for line in fh:
        p = line.rstrip('\n').split('\t')
        if len(p) < 3: continue
        if p[1] in TL: tk[int(p[0])] = (p[1], p[2])
        elif p[1] in PL: pv[int(p[0])] = (p[1], p[2])
    print('  tatoeba turkiy gaplar:', len(tk), '| pivot gaplar:', len(pv), flush=True)
    import collections
    print('  ', collections.Counter(v[0] for v in tk.values()).most_common())
    tf = tarfile.open(f'{RAW}/tatoeba/links.tar.bz2'); fh = io.TextIOWrapper(tf.extractfile('links.csv'), encoding='utf-8')
    buck = collections.defaultdict(lambda: ([], []))
    for line in fh:
        a, b = line.split('\t'); a = int(a); b = int(b)
        if a >= b: continue                       # har juftlik ikki yo'nalishda turadi
        x = tk.get(a) or pv.get(a); y = tk.get(b) or pv.get(b)
        if x is None or y is None: continue
        if x[0] in PL and y[0] in PL: continue    # eng–rus kerak emas
        if x[0] == y[0]: continue
        if x[0] > y[0]: x, y = y, x
        bk = buck[(x[0], y[0])]; bk[0].append(x[1]); bk[1].append(y[1])
    for (la, lb), (A, B) in sorted(buck.items()):
        if la not in CODE_MAP or lb not in CODE_MAP: print('  kod yo\'q', la, lb); continue
        emit('tatoeba', 'Tatoeba', f'{la}-{lb}', la, A, lb, B, ratio=4.0)
    print('  tatoeba juftliklari:', sum(v[1] for k, v in STATS.items() if k.startswith('tatoeba/')))

json.dump(STATS, open(f'{WORK}/pairs_stats_{"_".join(sorted(only)) or "all"}.json', 'w'), indent=0)
tot = {}
for k, (a, b) in STATS.items():
    g = k.split('/')[0]; tot[g] = tot.get(g, 0) + b
print('JAMI juftliklar guruh bo\'yicha:', tot); print('B02 DONE')
