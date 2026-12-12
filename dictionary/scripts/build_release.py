#!/usr/bin/env python3
"""MST · 8-qadam: topshiriladigan fayllar. Lug'at jadvallari, tovush mosliklari, standart hujjati (EN), README (UZ), Excel."""
import os as _os
TT = _os.environ.get('TPC_ROOT', _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))   # ishchi katalog: public_out/ va mst_out/ shu yerda

import json, os, collections, sys
import pandas as pd, pyarrow as pa, pyarrow.parquet as pq
from translit import translit, CTA, VOW
from engine import nw, SPK, HIST, unit, HIST_SHARE, HARM_DELTA
OUT = TT + '/mst_out'; REL = f'{OUT}/release'; os.makedirs(REL, exist_ok=True)
VER, DATE = '0.1', '2026-12-12'
e = pq.read_table(f'{OUT}/gold_entries.parquet').to_pandas(); p = pq.read_table(f'{OUT}/gold_pairs.parquet').to_pandas()
e['voted'] = (e.method != 'single')
n = lambda x: f'{int(x):,}'

# ---------------------------------------------------------------- lug'at jadvallari
lex = e[['mst', 'pos', 'gloss_en', 'gloss_ru', 'proto_turkic', 'kind', 'rank', 'score_S', 'conf', 'n_lang', 'langs', 'harmonic', 'method', 'source', 'forms', 'entry_id']].sort_values(['mst', 'kind', 'rank'])
pq.write_table(pa.Table.from_pandas(lex, preserve_index=False), f'{REL}/MST_lexicon.parquet', compression='zstd')
core = lex[(lex.kind == 'root') | ((lex.kind == 'concept-primary') & (lex.n_lang >= 2) & (lex.method != 'single'))]
core.drop(columns=['forms']).to_csv(f'{REL}/MST_lexicon_core.csv', index=False)
pq.write_table(pa.Table.from_pandas(p, preserve_index=False), f'{REL}/MST_evidence.parquet', compression='zstd')
suf = json.load(open(f'{OUT}/suffixes.json'))
pd.DataFrame([dict(name=s['name'], function=s['function'], mst_back='-' + s['mst_back'], mst_front='-' + s['mst_front'], conf=s['conf'], **s['forms']) for s in suf]).to_csv(f'{REL}/MST_suffixes.csv', index=False)
LN = {'tur': 'Turkish', 'azj': 'Azerbaijani', 'uzn': 'Uzbek', 'kaz': 'Kazakh', 'uig': 'Uyghur', 'tuk': 'Turkmen', 'tat': 'Tatar', 'kir': 'Kyrgyz', 'bak': 'Bashkir', 'chv': 'Chuvash', 'kaa': 'Karakalpak', 'sah': 'Sakha', 'kum': 'Kumyk', 'crh': 'Crimean Tatar',
      'nog': 'Nogai', 'kmz': 'Khorasani Turkic', 'krc': 'Karachay-Balkar', 'tyv': 'Tuvan', 'gag': 'Gagauz', 'kjh': 'Khakas', 'alt': 'Southern Altai', 'uum': 'Urum', 'slr': 'Salar', 'sty': 'Siberian Tatar', 'cjs': 'Shor', 'clw': 'Chulym', 'dlg': 'Dolgan',
      'klj': 'Khalaj', 'kim': 'Tofa', 'ybe': 'Western Yugur', 'kdr': 'Karaim', 'jct': 'Krymchak', 'otk': 'Old Turkic', 'xqa': 'Karakhanid', 'chg': 'Chagatai', 'zkh': 'Khorezmian Turkic', 'xbo': 'Bolgar', 'oui': 'Old Uyghur', 'qwm': 'Kipchak (Codex Cumanicus)',
      'ota': 'Ottoman Turkish', 'oat': 'Old Anatolian Turkish', 'atv': 'Northern Altai', 'ili': 'Ili Turki', 'qxq': 'Qashqai', 'bgx': 'Balkan Gagauz', 'xpc': 'Pecheneg', 'zkz': 'Khazar'}
used = collections.Counter(l for ls in e[e.voted].langs for l in ls.split())
W = pd.DataFrame([dict(code=l, language=LN.get(l, l), speakers_million=SPK.get(l, 0), historical=l in HIST, entries_voted_in=used[l]) for l in sorted(used, key=lambda l: (-SPK.get(l, 0), l))])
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
         boot_pairs=boot, lookup_types=T, lookup_tokens=K, lookup={k: dict(types=tot[k], type_share=round(tot[k] / T, 4), token_share=round(tok[k] / K, 4)) for k in 'ABCDE'}, languages_voting=len(used))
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
SUFT = '\n'.join(f"| {s['name']} | {s['function']} | **-{s['mst_back']} / -{s['mst_front']}** | {s['conf']} | " + ' '.join(f"{l}:{v}" for l, v in s['forms'].items()) + ' |' for s in suf)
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

Status: first working draft · {DATE} · Stage 1 of 2 (lexicon). Stage 2 is the translator.

MST is an averaged Turkic language. Every word is computed from the words the Turkic languages actually use, by a fixed formula, and written only with the 34 letters of the Common Turkic Alphabet. Nothing in this document was chosen by taste: where a choice had to be made, it is stated as a numbered rule or a parameter with its value.

## 1. Lineage

- **Ortatürk** (B. Karimov, Sh. Mutalov, Tashkent, 1992): an averaged language. For each unit, take the variant used by the majority of Turkic languages.
- **Öztürk** (V. Mireev, 2023; program `AmbientLighter/Ortaturk`): the same idea as a program. Words from up to 50 varieties (36 living, 14 historical) are written in one alphabet and compared letter by letter. A letter's score is the share of languages that have it plus the share of speakers those languages have (the "double majority"). The word's harmony class, back or front, is decided by the summed scores, and letters are brought into that class.
- **MST** keeps the double majority, the historical voters and the harmony rule. It changes five things: the alphabet is the 34-letter Common Turkic Alphabet; words are aligned automatically instead of by hand; all languages in the dataset vote ({S['languages_voting']} varieties); sound laws keep inherited stems regular; and a neural model extends the lexicon to every word form in the dataset.

## 2. Orthography

**R1. Alphabet.** MST uses exactly these 34 letters and no others:

`A B C Ç D E Ə F G Ğ H X I İ J K Q L M N Ñ O Ö P R S Ş T U Ū Ü V Y Z`

No Cyrillic, no Arabic script, no national letters (ä, ý, ň, ž, w, oʻ, gʻ, sh, ch), no apostrophes, no digraphs. Every MST form in the data files is checked against this set.

**R2. One letter, one sound.** Values follow the Declaration on the Common Turkic Alphabet (Baku, 11 September 2024): C [dʒ], Ç [tʃ], Ə [æ], Ğ [ɣ], X [χ], I [ɯ], İ [i], J [ʒ], Q [q], Ñ [ŋ], Ş [ʃ], Y [j]. Capital of ı is I; capital of i is İ.

**R3. What is not written.** Vowel length; the glottal stop (hamza, ayn, tutuq belgisi); palatalisation. [w] has no letter of its own and is written V. [ts] is written TS.

**R4. Ū.** The letter is part of the alphabet but no MST word in v{VER} contains it: the vowel it stands for in Kazakh corresponds to U in the vote.

**R5. Back and front consonants.** In inherited Turkic stems and in all suffixes, Q and Ğ stand with back vowels (a ı o u) and K and G with front vowels (ə e i ö ü). Loan stems keep the consonants the vote gives them (*gazeta*).

**R6. Vowel harmony.** An inherited stem has vowels of one class only. A suffix has a back form and a front form; the last vowel of the stem selects it. Loan stems keep their voted vowels (*kitap*), and suffixes follow the last vowel (*kitaplar*).

## 3. Formulas

**F1. Weights.** Each language ℓ has n(ℓ) speakers. The values are those of the Öztürk program (table in section 8), so MST results are comparable with it. Historical languages have n = 0. Script variants of one language are one voter; Northern and Southern Azerbaijani are one voter, and so are Northern and Southern Uzbek.

**F2. Score.** For an item attested in the set U of languages, a variant v used by the languages A(v) scores

    S(v) = L(v) + P(v),    L(v) = |A(v)| / |U|,    P(v) = Σ n(ℓ) over A(v)  /  Σ n(ℓ) over U

S runs from 0 to 2. The variant with the highest S wins.

**F3. Choice of sounds.** The words of a cognate set are transliterated into the Common Turkic Alphabet and aligned (Needleman–Wunsch with a sound-similarity table). F2 is applied at every position, with "no sound here" as one of the variants. The alignment is repeated once against the result.

**F4. Choice of root.** When languages use different roots for one meaning, the words are grouped into cognate classes and F2 is applied to the classes. The winning class gives the primary MST word; the others stay in the lexicon as ranked variants.

**F5. Historical layer.** In the Öztürk program 14 of 50 voters are historical languages, {HIST_SHARE:.0%} of the language vote. MST gives the same {HIST_SHARE:.0%} of L to history: attested historical languages in the set vote as languages, and the Proto-Turkic reconstruction, when there is one, takes the remainder.

**F6. Harmony preference.** The word's class is back if the summed scores of back sounds (a o u ı q ğ) exceed those of front sounds (ə e ö ü i k g), otherwise front. If the winning vowel at a position is of the other class and a vowel of the word's class is within {HARM_DELTA} of it, that vowel is taken.

**F7. Attested form.** If the mean winning score is below 0.5 of the maximum and the result occurs in no language, the attested form with the highest similarity-weighted support replaces it ({S['medoid']} entries).

**F8. Uneven orthographies.** Uzbek and Uyghur spelling does not separate some vowels that the vote must separate. Their vote is split: Uzbek o → a 0.75, o 0.25; oʻ → o 0.5, ö 0.5; u → u/ü; i → i/ı; a → a 0.5, e 0.25, ə 0.25. Uyghur i → i 0.6, ı 0.4; ə → ə/e. Languages whose spelling has no q or ğ (Turkish, Kyrgyz, Altai, Tuvan, Nogai, Tatar Cyrillic, Turkmen, Gagauz) have k and g read as q and ğ next to back vowels.

**F9. Confidence.** `conf` of an entry is the mean of S(winner)/2 over its positions. `score_S` is the F2 score of its cognate class.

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

*ĺ, *ŕ and *ń are read in their Common Turkic values ş, z and y. The full table is `MST_sound_laws.csv`.

How the main languages reflect MST sounds in inherited stems (most frequent reflex and its share):

| MST | {' | '.join(MAIN)} |
|---|{'---|' * len(MAIN)}
{CORT}

Full table: `MST_correspondences.csv`.

## 5. Suffixes

Each suffix was chosen by F2 and F3 from its forms in eleven literary languages. The front form follows from R6.

| Tag | Function | MST | conf | Forms voted on |
|---|---|---|---:|---|
{SUFT}

MST writes one form per suffix. Assimilated variants such as Kazakh *-dar/-tar* or Kyrgyz *-dor/-tör* are not written. Rounding harmony in suffixes is not part of v{VER}.

## 6. The lexicon

| | |
|---|---:|
| Entries | {n(S['entries'])} |
| Distinct MST forms | {n(S['unique_mst'])} |
| Inherited stems with a Proto-Turkic etymon | {n(S['roots'])} |
| Primary words for concepts | {n(S['concept_primary'])} |
| Ranked variants | {n(S['concept_variant'])} |
| Entries decided by a vote of two or more languages | {n(S['voted'])} |
| Entries attested in one language only | {n(S['single'])} |
| Word–MST evidence pairs | {n(S['pairs'])} |

Sources: Proto-Turkic cognate sets and translation tables from Wiktionary, NorthEuraLex, GATITOS, Unicode CLDR, and the expert cognate classes of Savelyev & Robbeets (2020), all taken from the Turkic Parallel Collection.

Sample entries (forms shown in the Common Turkic Alphabet):

| Meaning | MST | Proto-Turkic | tur | azj | uzn | kaz | uig | tat | kir | tuk | conf |
|---|---|---|---|---|---|---|---|---|---|---|---:|
{EXT}

## 7. Covering every word of the dataset

1. **Vocabulary.** All word forms of the 41 Turkic language–script columns of the Turkic Parallel Collection (public release): {n(S['lookup_types'])} forms, {n(S['lookup_tokens'])} running words.
2. **Transliteration.** Every form is rewritten in the Common Turkic Alphabet by per-language rules (`translit.py`): Cyrillic, Latin and Arabic script.
3. **Parallel sentences.** In multi-way rows of tier A, word forms of different languages that normalise to the same consonant frame are voted on with F2 and F3 ({n(S['boot_pairs'])} word-form pairs).
4. **Model.** A character-level bidirectional GRU tagger takes the language and the transliterated word and outputs the MST form. It is trained on {n(S['tagger_train'])} word–MST pairs from the lexicon and from step 3.
5. **Lookup table.** Each form gets its MST form in this order: (a) the lexicon, if the word is there; (b) a lexicon stem plus the model's output for the rest of the word, where the split is the one whose remainder occurs with the most other words of that language, the remainder is harmonised to the stem (R5, R6), o/ö in it become a/e, and plural and locative/ablative take their single MST form; (c) the model. `mst` is the MST form of the word itself; `mst_primary` is the primary MST word for its meaning when the lexicon knows it (Kazakh *үлкен* → `mst` ülken, `mst_primary` ulu).

| Class | Meaning | Word forms | Share of forms | Share of running words |
|---|---|---:|---:|---:|
{LK}

## 8. Evaluation

- **Cognate grouping** against the expert classes of Savelyev & Robbeets (254 concepts, 32 varieties): pairwise precision 0.946, recall 0.838 at the threshold used (0.36).
- **Model** on {n(S['tagger_test'])} word–MST pairs of inherited stems it never saw in training: exact MST form for {S['tagger_acc']:.1%} (copying the transliteration unchanged gives {S['identity_acc']:.1%}; before step 3 was added, {S['tagger_acc_v0']:.1%}). Chuvash and Sakha are far below the average, the Kipchak and Oghuz languages above it. Classes C and D of the lookup table are therefore estimates, not dictionary entries.
- **Inherited stems:** mean confidence {S['mean_conf_roots']}; {S['harmonic_roots']:.1%} harmonic.
- No native speaker or Turkologist has reviewed the entries.

Voters and weights (first 34 by weight; full list in `MST_languages_weights.csv`):

| Code | Language | Speakers, million | Historical | Entries voted in |
|---|---|---:|:---:|---:|
{WT}

## 9. Known limits of v{VER}

- **Inflected forms.** Class B splits a word into a lexicon stem and a remainder without a morphological analyser. It can pick the wrong stem (Kyrgyz *балдар* 'children' is read as *bal* 'honey' + plural) and it cannot tell homonyms apart (Kazakh *бас* 'head' and 'press'). Of the suffix forms in section 5, only plural and locative/ablative are enforced.
- **Words outside inherited stems** have no sound laws applied, so a few Oghuz-only words keep g- or d- (*güzel*).
- **Cognate grouping** merges unrelated look-alikes in about one pair in twenty.
- **Arabic-script sources** other than Uyghur do not write all vowels; their MST forms (class E) are approximate.
- **Speaker numbers** are those of the Öztürk program and are dated; they are a parameter (`engine.py`, `SPK`).
- **Meaning.** Glosses come from the source tables. Senses are not disambiguated, and multi-word expressions are not included.
- **Grammar.** Section 5 lists suffix forms only. Syntax, the verb system and word formation rules are not specified yet.

## 10. Files

In the repository `overlordbyte/mst`:

| Path | Contents |
|---|---|
| `dictionary/v{VER}/MST_lexicon.parquet` | all entries: `mst`, `pos`, `gloss_en`, `gloss_ru`, `proto_turkic`, `kind`, `rank`, `score_S`, `conf`, `n_lang`, `langs`, `harmonic`, `method`, `source`, `forms` (JSON: language → form in the Common Turkic Alphabet), `entry_id` |
| `dictionary/v{VER}/MST_lexicon_core.csv` | inherited stems and primary concept words decided by a vote ({n(S['core'])} rows) |
| `dictionary/v{VER}/MST_evidence.parquet` | `lang`, `col`, `orig` (word in its own script), `cta`, `mst`, `entry_id`, `src` |
| `dictionary/v{VER}/lookup/<lang>_<script>.parquet` | every word form of the dataset, one file per language and script: `word`, `mst`, `conf_class`, `mst_primary`, `gloss_en`, `cta`, `src` (lexicon, stem, model), `freq`, `p_model`, `n_support` |
| `standard/v{VER}/` | this document and `MST_suffixes.csv`, `MST_sound_laws.csv`, `MST_correspondences.csv`, `MST_languages_weights.csv` |
| `dictionary/scripts/` | the build pipeline; `README.md` there gives the order |

## References

- B. R. Karimov, Sh. Sh. Mutalov. *Oʻrtaturk tili*. Tashkent, 1992; *Averaged Languages: An Attempt to Solve the World Language Problem*. Tashkent: Fan, 1993, 2nd ed. 2008.
- V. A. Mireev. *Öztürk Tili*. Shymkent, 2023. ISBN 978-601-7678-55-5. Program: https://github.com/AmbientLighter/Ortaturk
- Turkic Academy. *Declaration on Common Turkic Alphabet*. Baku, 11 September 2024.
- A. Savelyev, M. Robbeets. Bayesian phylolinguistics infers the internal structure and the time-depth of the Turkic language family. *Journal of Language Evolution* 5(1), 2020.
"""
open(f'{REL}/MST_standard_v{VER}.md', 'w', encoding='utf-8').write(SPEC)

UZ = f"""# Modern Standard Turkic (MST) — standart va lug'at, v{VER}

{DATE} · 1-bosqich (lug'at). To'liq matn: `MST_standard_v{VER}.md` (inglizcha).

## MST nima

MST — o'rtalashtirilgan turkiy til. Har bir so'z turkiy tillardagi mavjud so'zlardan qat'iy formula bilan hisoblanadi va faqat Umumiy turkiy alifboning 34 harfi bilan yoziladi. Usul Ortatürk (Karimov, Mutalov, 1992) va Öztürk (Mireev, 2023) sxemasining davomi.

## Asosiy qoidalar

1. **Alifbo.** Faqat `A B C Ç D E Ə F G Ğ H X I İ J K Q L M N Ñ O Ö P R S Ş T U Ū Ü V Y Z`. Kirill, arab yozuvi, milliy harflar, apostrof va digraflar yo'q.
2. **Formula (qo'sh ko'pchilik).** Har bir variant uchun `S = L + P`: L — shu variantni qo'llaydigan tillar ulushi, P — o'sha tillar so'zlashuvchilarining ulushi. Eng katta S g'olib. Formula so'zning har bir tovushiga va o'zak tanlashga qo'llanadi.
3. **Tarixiy qatlam.** Til ovozlarining {HIST_SHARE:.0%} qismi tarixiy tillar va prototurkiy shaklga beriladi (Öztürk dasturidagi ulush).
4. **Singarmonizm.** Turkiy o'zaklarda unlilar bir qatordan; Q, Ğ orqa qator, K, G old qator unlilar bilan. O'zlashma o'zaklar ovoz bergan shaklida qoladi (*kitap*).
5. **Tovush qonunlari.** Turkiy o'zaklarda so'z boshida t-, k-/q-, b-; *č → ç, *š → ş, *ŋ → ñ, unlidan keyingi *d → y.
6. **Qo'shimchalar.** Har biri bitta shaklda (orqa/old varianti bilan): -lar/-ler, -nıñ/-niñ, -ğa/-ge, -nı/-ni, -da/-de, -dan/-den va boshqalar (`MST_suffixes.csv`).

## Raqamlar

- Lug'at yozuvlari: {n(S['entries'])}; noyob MST shakllari: {n(S['unique_mst'])}; prototurkiy o'zaklar: {n(S['roots'])}; kontseptlar uchun asosiy so'zlar: {n(S['concept_primary'])}.
- Datasetdagi so'z shakllari: {n(S['lookup_types'])} ({n(S['lookup_tokens'])} so'z qo'llanishi). Har biriga MST shakli va ishonch darajasi berilgan:
  - A — lug'atda bor: {S['lookup']['A']['type_share']:.1%} shakl, matnning {S['lookup']['A']['token_share']:.1%} qismi;
  - B — lug'atdagi o'zak + model o'girgan qo'shimchalar (singarmonizm va qo'shimcha qoidalari qo'llangan): {S['lookup']['B']['type_share']:.1%} shakl, matnning {S['lookup']['B']['token_share']:.1%} qismi;
  - C — model natijasi, kamida 3 til bir xil shaklga keladi yoki natija lug'atdagi so'zga teng: {S['lookup']['C']['type_share']:.1%} shakl, matnning {S['lookup']['C']['token_share']:.1%} qismi;
  - D — faqat model: {S['lookup']['D']['type_share']:.1%} shakl, matnning {S['lookup']['D']['token_share']:.1%} qismi;
  - E — arab yozuvli (unlilari to'liq yozilmaydigan) manba: {S['lookup']['E']['type_share']:.1%} shakl.
- Model aniqligi (o'qitishda ko'rilmagan turkiy o'zaklarda MST shaklini aynan topish): {S['tagger_acc']:.1%}. Shu sababli C va D darajalari lug'at yozuvi emas, taxmin.

## So'zni qanday topish

`mst_lookup.parquet` faylida `col` (til va yozuv, masalan `kaz_Cyrl`) va `word` bo'yicha qidiring:

```python
import duckdb
duckdb.sql("SELECT word, cta, mst, mst_primary, gloss_en, conf_class FROM 'mst_lookup.parquet' WHERE col = 'kaz_Cyrl' AND word = 'жұлдыз'").show()
```

`mst` — so'zning o'zining MST shakli, `mst_primary` — shu ma'no uchun MST dagi asosiy so'z (masalan qozoqcha *үлкен* → ülken, asosiy so'z: ulu).

## Hali qilinmagan ishlar

B darajada so'z morfologik tahlilsiz o'zak va qo'shimchaga bo'linadi, shuning uchun o'zak ba'zan xato tanlanadi va omonimlar ajratilmaydi; ona tili sohiblari va turkologlar tekshirmagan; grammatika (sintaksis, fe'l tizimi) hali yozilmagan; so'zlashuvchilar soni Öztürk dasturidan olingan va eskirgan.
"""
open(f'{REL}/README.uz.md', 'w', encoding='utf-8').write(UZ)
print(json.dumps(S, indent=0)[:1500]); print(os.listdir(REL))
