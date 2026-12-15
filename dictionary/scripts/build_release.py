#!/usr/bin/env python3
"""MST · 8-qadam: topshiriladigan fayllar. Lug'at jadvallari, tovush mosliklari, standart hujjati (EN), README (UZ), Excel."""
import os as _os
TT = _os.environ.get('TPC_ROOT', _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))   # ishchi katalog: public_out/ va mst_out/ shu yerda

import json, os, collections, sys
import pandas as pd, pyarrow as pa, pyarrow.parquet as pq
from translit import translit, CTA, VOW
from engine import nw, SPK, SPK_V01, HIST, unit, HIST_SHARE, HARM_DELTA
OUT = TT + '/mst_out'; REL = f'{OUT}/release'; os.makedirs(REL, exist_ok=True)
VER, DATE = os.environ.get('MST_VER', '0.2'), os.environ.get('MST_DATE', '2026-12-15')
GRAM = os.environ.get('MST_GRAMMAR', f'{TT}/teacher/grammar_v0.2.json')   # translator/teacher/grammar.py chiqishi
PREV = os.environ.get('MST_PREV')   # oldingi versiyaning gold_entries.parquet fayli (o'zgarishlarni sanash uchun)
e = pq.read_table(f'{OUT}/gold_entries.parquet').to_pandas(); p = pq.read_table(f'{OUT}/gold_pairs.parquet').to_pandas()
e['voted'] = (e.method != 'single')
n = lambda x: f'{int(x):,}'

# ---------------------------------------------------------------- lug'at jadvallari
lex = e[['mst', 'pos', 'gloss_en', 'gloss_ru', 'proto_turkic', 'kind', 'rank', 'score_S', 'conf', 'n_lang', 'langs', 'harmonic', 'method', 'source', 'forms', 'entry_id', 'edition', 'homonym']].sort_values(['mst', 'kind', 'rank'])
pq.write_table(pa.Table.from_pandas(lex, preserve_index=False), f'{REL}/MST_lexicon.parquet', compression='zstd')
core = lex[(lex.kind == 'root') | ((lex.kind == 'concept-primary') & (((lex.n_lang >= 2) & (lex.method != 'single')) | (lex.edition == 'hand')))]
core.drop(columns=['forms']).to_csv(f'{REL}/MST_lexicon_core.csv', index=False)
pq.write_table(pa.Table.from_pandas(p, preserve_index=False), f'{REL}/MST_evidence.parquet', compression='zstd')
G = json.load(open(GRAM)); json.dump(G, open(f'{REL}/MST_grammar_v{VER}.json', 'w'), ensure_ascii=False, indent=1)
import importlib.util as _iu
_gs = _iu.spec_from_file_location('grammar', _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', 'translator', 'teacher', 'grammar.py')); _g = _iu.module_from_spec(_gs); _gs.loader.exec_module(_g)
SUFN = {'PL': 'plural', 'GEN': 'genitive', 'ACC': 'accusative', 'DAT': 'dative', 'DAT.PX3': 'dative after 3rd person possessive', 'DAT.PX12': 'dative after 1st/2nd person possessive', 'LOC': 'locative', 'LOC.PX3': 'locative after 3rd person possessive',
        'ABL': 'ablative', 'ABL.PX3': 'ablative after 3rd person possessive', 'PST': 'past', 'PRF': 'perfect participle', 'PRS': 'present (converb stem)', 'PRS.3': 'present, 3rd person', 'AOR': 'aorist', 'FUT': 'future', 'COND': 'conditional', 'CVB': 'converb -Ip',
        'VN': 'verbal noun', 'INF': 'infinitive', 'AGT': 'agent noun', 'IMP.2PL': 'imperative 2nd plural', 'IMP.3': 'imperative 3rd person', 'OPT.1SG': 'optative 1st singular', 'OPT.1PL': 'optative 1st plural', 'P1SG': 'predicative 1st singular',
        'P2SG': 'predicative 2nd singular', 'P1PL': 'predicative 1st plural', 'P2PL': 'predicative 2nd plural', 'PX1SG': 'possessive 1st singular', 'PX2SG': 'possessive 2nd singular', 'PX3': 'possessive 3rd person', 'PX1PL': 'possessive 1st plural',
        'PX2PL': 'possessive 2nd plural', 'PST.1SG': 'past 1st singular', 'PST.2SG': 'past 2nd singular', 'PST.1PL': 'past 1st plural', 'PST.2PL': 'past 2nd plural', 'NEG': 'negative (verb)', 'PASS': 'passive', 'CAUS': 'causative', 'RECIP': 'reciprocal',
        'REFL': 'reflexive', 'EQU': 'equative', 'ABE': 'privative ("without")', 'COM': 'having, with', 'ABST': 'abstract noun', 'ORD': 'ordinal', 'LOC.ADJ': 'locative adjective ("which is in")', 'VN2': 'action noun'}
suf = [dict(name=x['tag'], function=SUFN.get(x['tag'], ''), archiphoneme=x['mst'], mst_back='-' + _g.attach('qal', x['mst'])[3:], mst_front='-' + _g.attach('kel', x['mst'])[3:], voted=x['voted'], conf=x['conf'], forms=x['forms']) for x in G['suffixes']]
pd.DataFrame([dict(name=x['name'], function=x['function'], archiphoneme=x['archiphoneme'], mst_back=x['mst_back'], mst_front=x['mst_front'], voted=x['voted'], conf=x['conf'], **x['forms']) for x in suf]).to_csv(f'{REL}/MST_suffixes.csv', index=False)
pd.DataFrame([dict(concept=x['concept'], mst=x['mst'], voted=x.get('voted', x['mst']), score=x['score'], conf=x['conf'], **x['forms']) for x in G['function_words']]).to_csv(f'{REL}/MST_function_words.csv', index=False)
LN = {'tur': 'Turkish', 'azj': 'Azerbaijani', 'uzn': 'Uzbek', 'kaz': 'Kazakh', 'uig': 'Uyghur', 'tuk': 'Turkmen', 'tat': 'Tatar', 'kir': 'Kyrgyz', 'bak': 'Bashkir', 'chv': 'Chuvash', 'kaa': 'Karakalpak', 'sah': 'Sakha', 'kum': 'Kumyk', 'crh': 'Crimean Tatar',
      'nog': 'Nogai', 'kmz': 'Khorasani Turkic', 'krc': 'Karachay-Balkar', 'tyv': 'Tuvan', 'gag': 'Gagauz', 'kjh': 'Khakas', 'alt': 'Southern Altai', 'uum': 'Urum', 'slr': 'Salar', 'sty': 'Siberian Tatar', 'cjs': 'Shor', 'clw': 'Chulym', 'dlg': 'Dolgan',
      'klj': 'Khalaj', 'kim': 'Tofa', 'ybe': 'Western Yugur', 'kdr': 'Karaim', 'jct': 'Krymchak', 'otk': 'Old Turkic', 'xqa': 'Karakhanid', 'chg': 'Chagatai', 'zkh': 'Khorezmian Turkic', 'xbo': 'Bolgar', 'oui': 'Old Uyghur', 'qwm': 'Kipchak (Codex Cumanicus)',
      'ota': 'Ottoman Turkish', 'oat': 'Old Anatolian Turkish', 'atv': 'Northern Altai', 'ili': 'Ili Turki', 'qxq': 'Qashqai', 'bgx': 'Balkan Gagauz', 'xpc': 'Pecheneg', 'zkz': 'Khazar'}
used = collections.Counter(l for ls in e[e.voted].langs for l in ls.split())
W = pd.DataFrame([dict(code=l, language=LN.get(l, l), speakers_million=SPK.get(l, 0), speakers_million_v01=SPK_V01.get(l, 0), historical=l in HIST, entries_voted_in=used[l]) for l in sorted(used, key=lambda l: (-SPK.get(l, 0), l))])
W.to_csv(f'{REL}/MST_languages_weights.csv', index=False)

# ---------------------------------------------------------------- tovush mosliklari
roots = e[e.kind == 'root']
pt2 = collections.defaultdict(collections.Counter)
for r in roots.itertuples():
    pt = translit(r.proto_turkic or '', 'pt')
    if not pt: continue
    for pi, mj in nw(pt, r.mst)[1]:
        if pi is None: continue
        pos = 'initial' if pi == 0 else 'other'
        pt2[(pt[pi], pos if pt[pi] not in VOW else 'any')][r.mst[mj] if mj is not None else '∅'] += 1
rows = []
for (s, pos), c in sorted(pt2.items()):
    t = sum(c.values())
    if t < 15: continue
    top = c.most_common(3); rows.append(dict(proto_turkic=s, position=pos, n=t, mst=top[0][0], share=round(top[0][1] / t, 3), others=' '.join(f'{k}:{v}' for k, v in top[1:])))
SL = pd.DataFrame(rows); SL.to_csv(f'{REL}/MST_sound_laws.csv', index=False)
MAIN = ['tur', 'azj', 'tuk', 'uzn', 'uig', 'kaz', 'kir', 'tat', 'bak', 'crh', 'kaa', 'sah', 'tyv', 'kjh', 'alt', 'chv']
cor = collections.defaultdict(collections.Counter); rid = set(roots.entry_id)
for r in p[p.entry_id.isin(rid) & (p.col != 'sav')].itertuples():
    l = unit(r.lang)
    if l not in MAIN: continue
    for mi, wj in nw(r.mst, r.cta)[1]:
        if mi is None: continue
        s = r.mst[mi]; pos = 'initial' if (mi == 0 and s not in VOW) else 'any'
        cor[(s, pos, l)][r.cta[wj] if wj is not None else '∅'] += 1
        if pos == 'initial': cor[(s, 'any', l)][r.cta[wj] if wj is not None else '∅'] += 1
crow = []
for s in CTA:
    for pos in ('initial', 'any'):
        d = dict(mst=s, position=pos); ok = False
        for l in MAIN:
            c = cor.get((s, pos, l))
            if c and sum(c.values()) >= 8: k, v = c.most_common(1)[0]; d[l] = f'{k} {round(100 * v / sum(c.values()))}%'; ok = True
        if ok: crow.append(d)
CR = pd.DataFrame(crow); CR.to_csv(f'{REL}/MST_correspondences.csv', index=False)

# ---------------------------------------------------------------- statistikalar
ev = json.load(open(f'{OUT}/tagger_eval.json')); ev0 = json.load(open(f'{OUT}/tagger_eval_v0.json'))
ls = json.load(open(f'{OUT}/lookup_stats.json')) if os.path.exists(f'{OUT}/lookup_stats.json') else []
tot = collections.Counter(); tok = collections.Counter()
for r in ls: tot[r['conf_class']] += r['types']; tok[r['conf_class']] += r['tokens']
T, K = sum(tot.values()) or 1, sum(tok.values()) or 1
boot = pq.read_table(f'{OUT}/boot_pairs.parquet').num_rows
S = dict(version=VER, date=DATE, entries=len(e), unique_mst=int(e.mst.nunique()), roots=int((e.kind == 'root').sum()), concept_primary=int(((e.kind == 'concept-primary') & (e.source != 'savelyev')).sum()),
         concept_variant=int((e.kind == 'concept-variant').sum()), voted=int(e.voted.sum()), single=int((~e.voted).sum()), core=len(core), pairs=len(p), harmonic_roots=round(float(roots.harmonic.mean()), 3), mean_conf_roots=round(float(roots.conf.mean()), 3),
         laws_applied=int(roots.method.str.contains('laws').sum()), medoid=int(e.method.str.startswith('medoid').sum()), tagger_acc=round(ev['test_acc'], 3), tagger_acc_v0=round(ev0['test_acc'], 3), identity_acc=round(ev['identity_acc'], 3), tagger_test=ev['n_test'], tagger_train=ev['n_train'],
         boot_pairs=boot, phrase=int((e.kind == 'phrase').sum()), attested=int(e.method.str.startswith('attested').sum()), hand=int((e.edition == 'hand').sum()), hand_decisions=int(e.method.fillna('').str.contains('hand').sum()),
         homonym_forms=int(e[e.homonym.notna()].mst.nunique()), lookup_types=T, lookup_tokens=K, lookup={k: dict(types=tot[k], type_share=round(tot[k] / T, 4), token_share=round(tok[k] / K, 4)) for k in 'ABCDE'}, languages_voting=len(used))
if PREV:
    _a = pq.read_table(PREV).to_pandas(); _k = lambda d: d[d.kind.isin(['root', 'concept-primary'])].assign(k=lambda x: x.source + '|' + x.src_id.astype(str)).drop_duplicates('k').set_index('k')
    _j = _k(_a)[['mst']].join(_k(e)[['mst']], rsuffix='2', how='inner'); S['compared_prev'] = len(_j); S['changed_prev'] = int((_j.mst != _j.mst2).sum())
json.dump(S, open(f'{REL}/MST_stats.json', 'w'), indent=1)

# ---------------------------------------------------------------- namunalar
def pick(g):
    c = e[(e.gloss_en.fillna('').str.lower() == g) & e.voted].sort_values(['kind', 'n_lang'], ascending=[False, False])
    c = pd.concat([c[c.kind == 'root'], c[c.kind == 'concept-primary']]).sort_values('n_lang', ascending=False)
    return c.iloc[0] if len(c) else None
GL = ['one', 'two', 'three', 'five', 'ten', 'hundred', 'thousand', 'water', 'stone', 'mountain', 'eye', 'head', 'hand', 'heart', 'mother', 'father', 'language', 'road', 'star', 'moon', 'day', 'night', 'year', 'new', 'black', 'white', 'green', 'gold', 'iron', 'fish', 'bird', 'horse',
      'book', 'school', 'world', 'city', 'friend', 'love', 'freedom', 'history', 'word', 'to come', 'to give', 'to see', 'to know']
ex = []
for g in GL:
    r = pick(g)
    if r is None: continue
    f = json.loads(r.forms) if r.forms else {}
    ex.append(f"| {g} | **{r.mst}** | {r.proto_turkic if isinstance(r.proto_turkic, str) else ''} | {f.get('tur','')} | {f.get('azj','')} | {f.get('uzn','')} | {f.get('kaz','')} | {f.get('uig','')} | {f.get('tat','')} | {f.get('kir','')} | {f.get('tuk','')} | {r.conf} |")
EXT = '\n'.join(ex)
SUFT = '\n'.join(f"| {s['name']} | {s['function']} | `{s['archiphoneme']}` | **{s['mst_back']} / {s['mst_front']}** | {s['voted']} | " + ' '.join(f"{l}:{v}" for l, v in s['forms'].items()) + ' |' for s in suf)
FWT = '\n'.join(f"| {x['concept']} | **{x['mst']}** | {x.get('voted', '') if x.get('voted', x['mst']) != x['mst'] else ''} | " + ' '.join(f"{l}:{v}" for l, v in x['forms'].items()) + ' |' for x in G['function_words'] if '.' not in x['concept'] or x['concept'].startswith('where'))
PRT = '\n'.join(f"| {p} | " + ' | '.join(_g.PRON_MST[f'{p}.{c}'] for c in ('gen', 'dat', 'acc', 'loc', 'abl')) + ' |' for p in ('I', 'thou', 'he', 'we', 'you', 'they'))
EXS = ', '.join(f"{a} + {'+'.join(b)} = *{_w}*" for a, b in [('kitap', ['lAr', 'ImIz', 'DA']), ('öy', ['DAQI']), ('kel', ['mA', 'DIm']), ('yaz', ['Il', 'GAn']), ('bir', ['InçI']), ('köz', ['sIz'])] for _w in [__import__('functools').reduce(_g.attach, b, a)])
def law(s, pos):
    r = SL[(SL.proto_turkic == s) & (SL.position == pos)]
    return f"{r.iloc[0].mst} ({round(100 * r.iloc[0].share)}% of {r.iloc[0].n})" if len(r) else '—'
def corr(s, pos):
    r = CR[(CR.mst == s) & (CR.position == pos)]
    return ' | '.join(str(r.iloc[0].get(l, '') or '').replace('nan', '') for l in MAIN) if len(r) else ''
CORT = '\n'.join(f"| {lab} | {corr(s, pos)} |" for lab, s, pos in [('t- (initial)', 't', 'initial'), ('k- (initial)', 'k', 'initial'), ('q- (initial)', 'q', 'initial'), ('b- (initial)', 'b', 'initial'), ('y- (initial)', 'y', 'initial'), ('s- (initial)', 's', 'initial'),
                                                                   ('ş', 'ş', 'any'), ('ç', 'ç', 'any'), ('ñ', 'ñ', 'any'), ('ğ', 'ğ', 'any'), ('z', 'z', 'any'), ('a', 'a', 'any'), ('e', 'e', 'any'), ('o', 'o', 'any'), ('ö', 'ö', 'any'), ('u', 'u', 'any'), ('ü', 'ü', 'any'), ('ı', 'ı', 'any'), ('i', 'i', 'any')])
WT = '\n'.join(f"| `{r.code}` | {r.language} | {r.speakers_million:g} | {'yes' if r.historical else ''} | {n(r.entries_voted_in)} |" for r in W.head(34).itertuples())
LK = '\n'.join(f"| {k} | {d} | {n(S['lookup'][k]['types'])} | {S['lookup'][k]['type_share']:.1%} | {S['lookup'][k]['token_share']:.1%} |" for k, d in [('A', 'the word is in the voted lexicon'), ('B', 'a lexicon stem plus suffixes converted by the model and brought under R5, R6 and section 5'), ('C', 'model output on which three or more languages converge, or which equals a lexicon headword'), ('D', 'model output only'), ('E', 'Arabic-script abjad source: transliteration is approximate')])

SPEC = f"""# Modern Standard Turkic (MST) — Standard and Lexicon, v{VER}

Status: second working draft · {DATE} · Stage 1 of 2 (lexicon and grammar). Stage 2 is the translator. Changes against v0.1 are listed in section 11.

MST is an averaged Turkic language. Every word is computed from the words the Turkic languages actually use, by a fixed formula, and written only with the 34 letters of the Common Turkic Alphabet. Where a choice had to be made, it is stated as a numbered rule or a parameter with its value. Where an editor overrode the formula, the override is listed with its reason (rule E1).

## 1. Lineage

- **Ortatürk** (B. Karimov, Sh. Mutalov, Tashkent, 1992): an averaged language. For each unit, take the variant used by the majority of Turkic languages.
- **Öztürk** (V. Mireev, 2023; program `AmbientLighter/Ortaturk`): the same idea as a program. Words from up to 50 varieties (36 living, 14 historical) are written in one alphabet and compared letter by letter. A letter's score is the share of languages that have it plus the share of speakers those languages have (the "double majority"). The word's harmony class, back or front, is decided by the summed scores, and letters are brought into that class.
- **MST** keeps the double majority, the historical voters and the harmony rule. It changes these things: the alphabet is the 34-letter Common Turkic Alphabet; words are aligned automatically instead of by hand; all Turkic languages in the dataset vote ({S['languages_voting']} varieties); sound laws keep inherited stems regular; a neural model extends the lexicon to every word form in the dataset; a grammar of function words and suffixes is decided by the same vote (section 5); and a hand-written edition reviews the words entry by entry (rule E1).

## 2. Orthography

**R1. Alphabet.** MST uses exactly these 34 letters and no others:

`A B C Ç D E Ə F G Ğ H X I İ J K Q L M N Ñ O Ö P R S Ş T U Ū Ü V Y Z`

No Cyrillic, no Arabic script, no national letters (ä, ý, ň, ž, w, oʻ, gʻ, sh, ch), no apostrophes, no digraphs. Every MST form in the data files is checked against this set.

**R2. One letter, one sound.** Values follow the Declaration on the Common Turkic Alphabet (Baku, 11 September 2024): C [dʒ], Ç [tʃ], Ə [æ], Ğ [ɣ], X [χ], I [ɯ], İ [i], J [ʒ], Q [q], Ñ [ŋ], Ş [ʃ], Y [j]. Capital of ı is I; capital of i is İ.

**R3. What is not written.** Vowel length; the glottal stop (hamza, ayn, tutuq belgisi); palatalisation. [w] has no letter of its own and is written V. [ts] is written TS. Arabic خ is X, ح and ه are H; an initial ع is not written.

**R4. Ū.** The letter is part of the alphabet but no MST word in v{VER} contains it: the vowel it stands for in Kazakh corresponds to U in the vote.

**R5. Back and front consonants.** In inherited Turkic stems and in all suffixes, Q and Ğ stand with back vowels (a ı o u) and K and G with front vowels (ə e i ö ü). Loan stems keep the consonants the vote gives them (*gazeta*).

**R6. Vowel harmony.** An inherited stem has vowels of one class only. A suffix has a back form and a front form; the last vowel of the stem selects it. Loan stems keep their voted vowels (*kitap*), and suffixes follow the last vowel (*kitaplar*).

**R7. Final consonants.** A word ends in a voiceless consonant where the languages differ only in voicing (*kitap*, *azat*, *azap*). Before a suffix that begins with a vowel, a final p, q, k of a stem of two or more syllables becomes b, ğ, g (*kitabımız*).

## 3. Formulas

**F1. Weights.** Each language ℓ has n(ℓ) native speakers. v{VER} uses the Ethnologue figures (2019) as given in the table of Wikipedia's *List of Turkic languages* (retrieved 2026-12-15); v0.1 used the undated figures of the Öztürk program. Both columns are in `MST_languages_weights.csv`. Historical languages have n = 0. Script variants of one language are one voter; Northern and Southern Azerbaijani are one voter, and so are Northern and Southern Uzbek.

**F2. Score.** For an item attested in the set U of languages, a variant v used by the languages A(v) scores

    S(v) = L(v) + P(v),    L(v) = |A(v)| / |U|,    P(v) = Σ n(ℓ) over A(v)  /  Σ n(ℓ) over U

S runs from 0 to 2. The variant with the highest S wins.

**F3. Choice of sounds.** The words of a cognate set are transliterated into the Common Turkic Alphabet and aligned (Needleman–Wunsch with a sound-similarity table). F2 is applied at every position, with "no sound here" as one of the variants. The alignment is repeated once against the result.

**F4. Choice of root.** When languages use different roots for one meaning, the words are grouped into cognate classes and F2 is applied to the classes. The winning class gives the primary MST word; the others stay in the lexicon as ranked variants.

**F5. Historical layer.** In the Öztürk program 14 of 50 voters are historical languages, {HIST_SHARE:.0%} of the language vote. MST gives the same {HIST_SHARE:.0%} of L to history: attested historical languages in the set vote as languages, and the Proto-Turkic reconstruction, when there is one, takes the remainder.

**F6. Harmony preference.** The word's class is back if the summed scores of back sounds (a o u ı q ğ) exceed those of front sounds (ə e ö ü i k g), otherwise front. If the winning vowel at a position is of the other class and a vowel of the word's class is within {HARM_DELTA} of it, that vowel is taken.

**F7. Attested form.** If the mean winning score is below 0.5 of the maximum and the result occurs in no language, the attested form with the highest similarity-weighted support replaces it ({S['medoid']} entries).

**F7a. No blends.** For a meaning with words from two or more languages, a result that occurs in no language and is less than 0.8 similar to every word it was computed from is a blend of different word forms (*semik* from *kemik*, *sümük*, *söñek*). The attested form with the highest similarity-weighted support replaces it ({n(S['attested'])} entries).

**F8. Uneven orthographies.** Uzbek and Uyghur spelling does not separate some vowels that the vote must separate. Their vote is split: Uzbek o → a 0.75, o 0.25; oʻ → o 0.5, ö 0.5; u → u/ü; i → i/ı; a → a 0.5, e 0.25, ə 0.25. Uyghur i → i 0.6, ı 0.4; ə → ə/e. Languages whose spelling has no q or ğ (Turkish, Kyrgyz, Altai, Tuvan, Nogai, Tatar Cyrillic, Turkmen, Gagauz) have k and g read as q and ğ next to back vowels.

**F8a. Loanwords.** The split of F8 is for inherited Uzbek vowels. An Uzbek word that is at least 0.7 similar to the Russian word of the same row, or has the shape of a Russian or European loan (-iya, -tor, -ka after a consonant, ts, f, initial v), votes with its letters as written: *dorojka* keeps its o.

**F9. Confidence.** `conf` of an entry is the mean of S(winner)/2 over its positions. `score_S` is the F2 score of its cognate class.

**F10. Voters.** Only Turkic languages vote. Columns of other languages in the source tables (English, Russian) are used to find loanwords (F8a) and to give meanings; in v0.1 they took part in the vote.

**F11. Phrases.** A row whose meaning is a sentence or a phrase with a subject (*I don't know*, *you are welcome*) is kept with kind `phrase` ({n(S['phrase'])} entries). Its words are inflected forms of different persons and tenses; it is not voted into a dictionary word, and its words are not used as evidence for word forms.

## 4. Sound laws for inherited stems

Applied after the vote to stems with a Proto-Turkic etymon ({n(S['laws_applied'])} of {n(S['roots'])} stems changed). They keep MST regular where a small or Oghuz-heavy cognate set would otherwise give an irregular form.

| Law | Proto-Turkic | MST | Vote result across all stems |
|---|---|---|---|
| SL1 | initial *t- | t-, never d- | {law('t', 'initial')} |
| SL2 | initial *k- | k- / q-, never g- | {law('k', 'initial')} ; {law('q', 'initial')} |
| SL3 | initial *b- | b-, never v- or p- (m- stays where the vote gives it) | {law('b', 'initial')} |
| SL4 | *č | ç | {law('ç', 'other')} |
| SL5 | *š, *ĺ | ş | {law('ş', 'other')} |
| SL6 | *ŋ | ñ | {law('ñ', 'other')} |
| SL7 | *d after a vowel | y | {law('d', 'other')} |

*ĺ, *ŕ and *ń are read in their Common Turkic values ş, z and y. SL1 does not apply where nearly all languages have d (*de-* "to say": eight of nine). The full table is `MST_sound_laws.csv`.

How the main languages reflect MST sounds in inherited stems (most frequent reflex and its share):

| MST | {' | '.join(MAIN)} |
|---|{'---|' * len(MAIN)}
{CORT}

Full table: `MST_correspondences.csv`.

## 5. Grammar

Each function word and each suffix was chosen by F2 and F3 from its forms in eleven literary languages (Turkish, Azerbaijani, Turkmen, Uzbek, Uyghur, Kazakh, Kyrgyz, Tatar, Bashkir, Crimean Tatar, Karakalpak). Where the chosen form differs from the voted one, the voted form is shown and the reason is in rule E1 or below.

**G1. Writing suffixes.** A suffix is written with capitals for its alternating sounds: A = a/e, I = ı/i, D = d/t (t after a voiceless consonant), G = ğ/g (q/k after a voiceless consonant), Q = q/k. After a vowel, a suffix loses its first vowel (*-Im* → *-m*), a possessive *-I* becomes *-sI*, and a suffix in *A* or *Ip* takes *y* or loses the vowel as listed in `MST_grammar_v{VER}.json`. Rule R7 applies before a vowel. Examples: {EXS}.

**G2. One form per suffix.** MST writes one form per suffix. Assimilated variants such as Kazakh *-dar/-tar* or Kyrgyz *-dor/-tör* are not written. Rounding harmony in suffixes is not part of v{VER}.

### 5.1 Suffixes

| Tag | Function | Archiphoneme | MST (back / front) | Voted | Forms voted on |
|---|---|---|---|---|---|
{SUFT}

The chosen form differs from the vote where the vote is a blend of different suffixes (PRS.3 *-ıdo*, PRF *-mış/-ğan*: the Karluk and Kipchak participle is the one all branches understand) or where the hand-written edition decided (ORD *-InçI*: five of nine languages have ç, entry *birinçi*).

### 5.2 Personal pronouns

| | genitive | dative | accusative | locative | ablative |
|---|---|---|---|---|---|
{PRT}

The nominative forms are *men, sen, o, biz, siz, olar*. The voted case forms were levelled to one paradigm; the Oghuz short forms (*bizi*, *olara*) are not written.

### 5.3 Function words

| Meaning | MST | Voted | Forms voted on |
|---|---|---|---|
{FWT}

## 6. The lexicon

| | |
|---|---:|
| Entries | {n(S['entries'])} |
| Distinct MST forms | {n(S['unique_mst'])} |
| Inherited stems with a Proto-Turkic etymon | {n(S['roots'])} |
| Primary words for concepts | {n(S['concept_primary'])} |
| Ranked variants | {n(S['concept_variant'])} |
| Phrases (F11) | {n(S['phrase'])} |
| Entries decided by a vote of two or more languages | {n(S['voted'])} |
| Entries attested in one language only | {n(S['single'])} |
| Entries whose headword is in the hand-written edition (`edition` = hand) | {n(S['hand'])} |
| Entries changed by a decision of rule E1 | {n(S['hand_decisions'])} |
| Forms marked for a homonym check (rule E2) | {n(S['homonym_forms'])} |
| Word–MST evidence pairs | {n(S['pairs'])} |

Sources: Proto-Turkic cognate sets and translation tables from Wiktionary, NorthEuraLex, GATITOS, Unicode CLDR, and the expert cognate classes of Savelyev & Robbeets (2020), all taken from the Turkic Parallel Collection.

**E1. The hand-written edition.** The dictionary `dictionary/ai/` is written entry by entry, with the forms in nine languages and the reason for every choice, starting with the most used words. Its one rule is that a word must be understood by speakers of all Turkic languages; when the languages disagree it takes, in this order, a word that lives in every branch, a word built transparently from parts everyone knows, the double majority, and an international word. Where it decides otherwise than the vote, the decision is listed in `dictionary/ai/decisions.tsv` with its reason and is applied to the lexicon: a `primary` rule makes the named word the primary word for a meaning, a `spell` rule corrects a form. Such entries have `+hand` in `method`.

**E2. One spelling, two words.** The vote can give the same form to different words of different branches (*yap* is "do" in Oghuz and "close, cover" in Kipchak). An entry is marked in `homonym` (with the meaning of the other word) when another primary entry has the same form, the two are attested in no common language, and their meanings share no word. The mark is a list for review, not a decision: the hand-written edition decides each case. A program that replaces words automatically must not replace a word by a marked form.

Sample entries (forms shown in the Common Turkic Alphabet):

| Meaning | MST | Proto-Turkic | tur | azj | uzn | kaz | uig | tat | kir | tuk | conf |
|---|---|---|---|---|---|---|---|---|---|---|---:|
{EXT}

## 7. Covering every word of the dataset

1. **Vocabulary.** All word forms of the 41 Turkic language–script columns of the Turkic Parallel Collection (public release): {n(S['lookup_types'])} forms, {n(S['lookup_tokens'])} running words.
2. **Transliteration.** Every form is rewritten in the Common Turkic Alphabet by per-language rules (`translit.py`): Cyrillic, Latin and Arabic script.
3. **Parallel sentences.** In multi-way rows of tier A, word forms of different languages that normalise to the same consonant frame are voted on with F2 and F3 ({n(S['boot_pairs'])} word-form pairs).
4. **Model.** A character-level bidirectional GRU tagger takes the language and the transliterated word and outputs the MST form. It is trained on {n(S['tagger_train'])} word–MST pairs from the lexicon of v0.1 and from step 3; v{VER} reuses it.
5. **Lookup table.** Each form gets its MST form in this order: (a) the lexicon, if the word is there; (b) a lexicon stem plus the model's output for the rest of the word, where the split is the one whose remainder occurs with the most other words of that language, the remainder is harmonised to the stem (R5, R6), o/ö in it become a/e, and plural and locative/ablative take their single MST form; (c) the analysis of the translator's teacher (lemma → MST stem, morphological tags → the suffixes of section 5), where the teacher has one; (d) the model. `mst` is the MST form of the word itself; `mst_primary` is the primary MST word for its meaning when the lexicon knows it (Kazakh *үлкен* → `mst` ülken, `mst_primary` the primary word for "big").

| Class | Meaning | Word forms | Share of forms | Share of running words |
|---|---|---:|---:|---:|
{LK}

## 8. Evaluation

- **Cognate grouping** against the expert classes of Savelyev & Robbeets (254 concepts, 32 varieties): pairwise precision 0.946, recall 0.838 at the threshold used (0.36).
- **Model** on {n(S['tagger_test'])} word–MST pairs of inherited stems it never saw in training: exact MST form for {S['tagger_acc']:.1%} (copying the transliteration unchanged gives {S['identity_acc']:.1%}; before step 3 was added, {S['tagger_acc_v0']:.1%}). Chuvash and Sakha are far below the average, the Kipchak and Oghuz languages above it. Classes C and D of the lookup table are therefore estimates, not dictionary entries.
- **Inherited stems:** mean confidence {S['mean_conf_roots']}; {S['harmonic_roots']:.1%} harmonic.
- **Against v0.1:** of {n(S.get('compared_prev', 0))} primary words and stems present in both versions, {n(S.get('changed_prev', 0))} changed (new weights F1, voters F10, F7a, F8a and rule E1).
- No native speaker or Turkologist has reviewed the entries. The hand-written edition is the review of one editor, an AI assistant.

Voters and weights (first 34 by weight; full list in `MST_languages_weights.csv`):

| Code | Language | Speakers, million | Historical | Entries voted in |
|---|---|---:|:---:|---:|
{WT}

## 9. Known limits of v{VER}

- **Inflected forms.** Class B splits a word into a lexicon stem and a remainder without a morphological analyser where the teacher has no analysis. It can pick the wrong stem and it cannot tell homonyms apart (Kazakh *бас* 'head' and 'press').
- **Words outside inherited stems** have no sound laws applied, so a few Oghuz-only words keep g- or d- (*güzel*).
- **Cognate grouping** merges unrelated look-alikes in about one pair in twenty.
- **Arabic-script sources** other than Uyghur do not write all vowels; their MST forms (class E) are approximate.
- **Homonyms** (E2) are marked, not decided, except where the hand-written edition has an entry.
- **Meaning.** Glosses come from the source tables. Senses are not disambiguated.
- **Grammar.** Section 5 gives function words and suffixes. Word order, agreement and the use of the tenses are not specified yet.
- **Review.** No native speakers have checked the vote, the function words or the hand-written decisions.

## 10. Files

In the repository `overlordbyte/mst`:

| Path | Contents |
|---|---|
| `dictionary/v{VER}/MST_lexicon.parquet` | all entries: `mst`, `pos`, `gloss_en`, `gloss_ru`, `proto_turkic`, `kind` (root, concept-primary, concept-variant, phrase), `rank`, `score_S`, `conf`, `n_lang`, `langs`, `harmonic`, `method`, `source`, `forms` (JSON: language → form in the Common Turkic Alphabet), `entry_id`, `edition`, `homonym` |
| `dictionary/v{VER}/MST_lexicon_core.csv` | inherited stems, primary concept words decided by a vote, and words of the hand-written edition ({n(S['core'])} rows) |
| `dictionary/v{VER}/MST_evidence.parquet` | `lang`, `col`, `orig` (word in its own script), `cta`, `mst`, `entry_id`, `src` |
| `dictionary/v{VER}/lookup/<lang>_<script>.parquet` | every word form of the dataset, one file per language and script: `word`, `mst`, `conf_class`, `mst_primary`, `gloss_en`, `cta`, `src` (lexicon, stem, teacher, model), `freq`, `p_model`, `n_support` |
| `standard/v{VER}/` | this document, `MST_grammar_v{VER}.json`, `MST_suffixes.csv`, `MST_function_words.csv`, `MST_sound_laws.csv`, `MST_correspondences.csv`, `MST_languages_weights.csv` |
| `dictionary/ai/` | the hand-written edition and `decisions.tsv` (rule E1) |
| `dictionary/scripts/` | the build pipeline; `README.md` there gives the order |

## 11. Changes against v0.1

| Item | v0.1 | v{VER} |
|---|---|---|
| Speaker weights (F1) | Öztürk program, undated | Ethnologue 2019 via Wikipedia |
| Voters (F10) | English and Russian columns voted with the Turkic languages | Turkic languages only |
| Blends (F7a) | kept when the mean score was high | replaced by the best attested form when less than 0.8 similar to every source word |
| Uzbek loans (F8a) | soft vote turned o into a (*dorojka* → *daracka*) | written as they are |
| Phrases (F11) | voted letter by letter (*I don't know* → *bilmiyrim*) | kind `phrase`, not voted, not used as evidence |
| Evidence pairs | word and MST form at least 0.45 similar, length difference up to 3 (Kazakh *ертең* → *er*) | at least 0.5 similar, length difference up to 2 |
| Grammar | draft inside the translator folder | section 5: {len(G['suffixes'])} suffixes, pronoun paradigm, {len([x for x in G['function_words'] if '.' not in x['concept'] or x['concept'].startswith('where')])} function words |
| Editorial review | none | hand-written edition and rule E1; homonym list E2 |
| Lookup | lexicon, stem split, model | the teacher's analysis before the model |

## References

- B. R. Karimov, Sh. Sh. Mutalov. *Oʻrtaturk tili*. Tashkent, 1992; *Averaged Languages: An Attempt to Solve the World Language Problem*. Tashkent: Fan, 1993, 2nd ed. 2008.
- V. A. Mireev. *Öztürk Tili*. Shymkent, 2023. ISBN 978-601-7678-55-5. Program: https://github.com/AmbientLighter/Ortaturk
- Turkic Academy. *Declaration on Common Turkic Alphabet*. Baku, 11 September 2024.
- A. Savelyev, M. Robbeets. Bayesian phylolinguistics infers the internal structure and the time-depth of the Turkic language family. *Journal of Language Evolution* 5(1), 2020.
- Wikipedia. *List of Turkic languages*, table "Turkic languages by the number of speakers" (figures of 2019, citing Ethnologue, "Turkic", retrieved 18 August 2022). https://en.wikipedia.org/wiki/List_of_Turkic_languages
"""
open(f'{REL}/MST_standard_v{VER}.md', 'w', encoding='utf-8').write(SPEC)

UZ = f"""# Modern Standard Turkic (MST) — standart va lug'at, v{VER}

{DATE} · ikkinchi ishchi qoralama: lug'at va grammatika. To'liq matn: `MST_standard_v{VER}.md` (inglizcha). v0.1 dan farqlar shu hujjatning 11-bo'limida.

## MST nima

MST — o'rtalashtirilgan turkiy til. Har bir so'z turkiy tillardagi mavjud so'zlardan qat'iy formula bilan hisoblanadi va faqat Umumiy turkiy alifboning 34 harfi bilan yoziladi. Usul Ortatürk (Karimov, Mutalov, 1992) va Öztürk (Mireev, 2023) sxemasining davomi.

## Asosiy qoidalar

1. **Alifbo.** Faqat `A B C Ç D E Ə F G Ğ H X I İ J K Q L M N Ñ O Ö P R S Ş T U Ū Ü V Y Z`. Kirill, arab yozuvi, milliy harflar, apostrof va digraflar yo'q.
2. **Formula (qo'sh ko'pchilik).** Har bir variant uchun `S = L + P`: L — shu variantni qo'llaydigan tillar ulushi, P — o'sha tillar so'zlashuvchilarining ulushi. Eng katta S g'olib. Formula so'zning har bir tovushiga va o'zak tanlashga qo'llanadi. Faqat turkiy tillar ovoz beradi; so'zlashuvchilar soni Ethnologue (2019) raqamlari.
3. **Tarixiy qatlam.** Til ovozlarining {HIST_SHARE:.0%} qismi tarixiy tillar va prototurkiy shaklga beriladi (Öztürk dasturidagi ulush).
4. **Singarmonizm.** Turkiy o'zaklarda unlilar bir qatordan; Q, Ğ orqa qator, K, G old qator unlilar bilan. O'zlashma o'zaklar ovoz bergan shaklida qoladi (*kitap*).
5. **Tovush qonunlari.** Turkiy o'zaklarda so'z boshida t-, k-/q-, b-; *č → ç, *š → ş, *ŋ → ñ, unlidan keyingi *d → y.
6. **Grammatika.** {len(G['suffixes'])} ta qo'shimcha, olmoshlar turlanishi va yordamchi so'zlar ovoz bilan tanlangan (standartning 5-bo'limi, `MST_grammar_v{VER}.json`). Masalan: {EXS}.
7. **Qo'lda yozilgan nashr.** `dictionary/ai/` dagi lug'at har bir so'zni sababi bilan hal qiladi; ovozdan farq qilgan qarorlari (`decisions.tsv`) lug'atga qo'llanadi.

## Raqamlar

- Lug'at yozuvlari: {n(S['entries'])}; noyob MST shakllari: {n(S['unique_mst'])}; prototurkiy o'zaklar: {n(S['roots'])}; kontseptlar uchun asosiy so'zlar: {n(S['concept_primary'])}; iboralar: {n(S['phrase'])}.
- v0.1 bilan solishtirilgan {n(S.get('compared_prev', 0))} ta asosiy so'z va o'zakdan {n(S.get('changed_prev', 0))} tasi o'zgardi.
- Datasetdagi so'z shakllari: {n(S['lookup_types'])} ({n(S['lookup_tokens'])} so'z qo'llanishi). Har biriga MST shakli va ishonch darajasi berilgan:
  - A — lug'atda bor: {S['lookup']['A']['type_share']:.1%} shakl, matnning {S['lookup']['A']['token_share']:.1%} qismi;
  - B — lug'atdagi o'zak + qo'shimchalar yoki tarjimon o'qituvchisining tahlili: {S['lookup']['B']['type_share']:.1%} shakl, matnning {S['lookup']['B']['token_share']:.1%} qismi;
  - C — model natijasi, kamida 3 til bir xil shaklga keladi yoki natija lug'atdagi so'zga teng: {S['lookup']['C']['type_share']:.1%} shakl, matnning {S['lookup']['C']['token_share']:.1%} qismi;
  - D — faqat model: {S['lookup']['D']['type_share']:.1%} shakl, matnning {S['lookup']['D']['token_share']:.1%} qismi;
  - E — arab yozuvli (unlilari to'liq yozilmaydigan) manba: {S['lookup']['E']['type_share']:.1%} shakl.
- Model aniqligi (o'qitishda ko'rilmagan turkiy o'zaklarda MST shaklini aynan topish): {S['tagger_acc']:.1%}. Shu sababli C va D darajalari lug'at yozuvi emas, taxmin.

## So'zni qanday topish

`lookup/<til>_<yozuv>.parquet` fayllarida `word` bo'yicha qidiring:

```python
import duckdb
duckdb.sql("SELECT word, cta, mst, mst_primary, gloss_en, conf_class FROM 'dictionary/v{VER}/lookup/kaz_Cyrl.parquet' WHERE word = 'жұлдыз'").show()
```

## Hali qilinmagan ishlar

Ona tili sohiblari va turkologlar tekshirmagan; bir xil yozilgan turli so'zlar (E2) belgilangan, lekin hal qilinmagan; so'z tartibi va zamonlarning qo'llanishi hali yozilmagan; arab yozuvli manbalarda unlilar taxminiy.
"""
open(f'{REL}/README.uz.md', 'w', encoding='utf-8').write(UZ)
print(json.dumps(S, indent=0)[:1500]); print(os.listdir(REL))
