#!/usr/bin/env python3
"""MST · bitta versiyaning sayt sahifalari (v0.2 dan boshlab build_site_pages.py o'rniga).
Bosh sahifa va repo README fayllariga tegmaydi (ular qo'lda tahrirlanadi); faqat shu versiya fayllari, versiyalar ro'yxati va latest/ yo'naltirishi.
Ishga tushirish: MST_VER=0.2 MST_DATE=2026-12-15 python3 build_version_pages.py <repo>"""
import os, sys, json, shutil, re, markdown
REPO = sys.argv[1] if len(sys.argv) > 1 else os.environ.get('MST_REPO', '.')
VER, DATE = os.environ.get('MST_VER', '0.2'), os.environ.get('MST_DATE', '2026-12-15')
STATUS = os.environ.get('MST_STATUS', 'second working draft')
SITE = 'https://overlordbyte.github.io/mst'; GH = 'https://github.com/overlordbyte/mst'
D, ST = f'{REPO}/dictionary/v{VER}', f'{REPO}/standard/v{VER}'
S = json.load(open(f'{D}/MST_stats.json')); n = lambda x: f'{int(x):,}'


def page(title, desc, depth, body, cls=''):
    up = '../' * depth
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="{up}assets/site.css">
</head>
<body>
<header class="site"><nav><a class="brand" href="{up or './'}">Modern Standard Turkic</a><a href="{up}translator/">Translator</a><a href="{up}dictionary/">Dictionary versions</a><a href="{up}standard/v{VER}/">Standard v{VER}</a><a href="{GH}">GitHub</a></nav></header>
<main{cls}>
{body}
</main>
<footer>Modern Standard Turkic · <a href="{GH}">github.com/overlordbyte/mst</a></footer>
</body>
</html>
"""


# ---- versiyalar ro'yxati va latest/
vj = json.load(open(f'{REPO}/dictionary/versions.json'))
vs = [v for v in vj['versions'] if v['version'] != VER] + [dict(version=VER, date=DATE, status=STATUS, path=f'v{VER}/', standard=f'../standard/v{VER}/', entries=S['entries'], forms=S['lookup_types'], languages=S['languages_voting'])]
json.dump({'latest': VER, 'versions': vs}, open(f'{REPO}/dictionary/versions.json', 'w'), indent=1)
for sub, target in ((f'{REPO}/dictionary/latest', f'../v{VER}/'), (f'{REPO}/standard', f'v{VER}/')):
    os.makedirs(sub, exist_ok=True)
    open(f'{sub}/index.html', 'w', encoding='utf-8').write(f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><title>Modern Standard Turkic — latest version</title><meta http-equiv="refresh" content="0; url={target}"><link rel="canonical" href="{target}"></head><body><p>The current version is <a href="{target}">v{VER}</a>.</p></body></html>\n')

# ---- standart sahifasi
md = open(f'{ST}/MST_standard_v{VER}.md', encoding='utf-8').read()
html = markdown.markdown(md, extensions=['tables', 'fenced_code'])
files = ' · '.join(f'<a href="{f}">{t}</a>' for f, t in ((f'MST_grammar_v{VER}.json', 'grammar'), ('MST_suffixes.csv', 'suffixes'), ('MST_function_words.csv', 'function words'), ('MST_sound_laws.csv', 'sound laws'), ('MST_correspondences.csv', 'correspondences'), ('MST_languages_weights.csv', 'weights')) if os.path.exists(f'{ST}/{f}'))
doc = f'<p class="kicker">MST STANDARD · v{VER} · <a href="MST_standard_v{VER}.md">Markdown</a> · <a href="README.uz.md">Oʻzbekcha qisqacha</a> · tables: {files} · <a href="../../dictionary/v{VER}/">dictionary v{VER}</a></p>\n{html}'
open(f'{ST}/index.html', 'w', encoding='utf-8').write(page(f'MST Standard v{VER} — Modern Standard Turkic', f'The Modern Standard Turkic standard, version {VER}: alphabet, formulas, sound laws, grammar, lexicon build and evaluation.', 2, doc, ' class="doc"'))

# ---- lug'at sahifasi: oldingi versiyaning qidiruv sahifasi (ma'lumot fayllari nisbiy yo'l bilan o'qiladi)
prev = sorted((v['version'] for v in vs if v['version'] != VER), key=lambda x: [int(p) for p in x.split('.')])
if prev and not os.path.exists(f'{D}/index.html'):
    t = open(f'{REPO}/dictionary/v{prev[-1]}/index.html', encoding='utf-8').read()
    t = t.replace(f'v{prev[-1]}', f'v{VER}').replace(f'MST_tagger_v{VER}.pt', '../v0.1/MST_tagger_v0.1.pt')
    t = re.sub(r'(MST DICTIONARY · v[0-9.]+ · )[0-9-]+ · [a-z ]+(</div>)', lambda m: m.group(1) + DATE + ' · ' + STATUS + m.group(2), t)
    open(f'{D}/index.html', 'w', encoding='utf-8').write(t)

# ---- README
lk = '\n'.join(f"| {k} | {d} | {S['lookup'][k]['type_share']:.1%} | {S['lookup'][k]['token_share']:.1%} |" for k, d in (('A', 'the word is in the lexicon'), ('B', "a lexicon stem plus suffixes, or the analysis of the translator's teacher"), ('C', 'model output on which three or more languages converge, or which equals a lexicon headword'), ('D', 'model output only'), ('E', 'Arabic-script source that does not write all vowels')))
open(f'{D}/README.md', 'w', encoding='utf-8').write(f"""# MST Dictionary v{VER}

{DATE} · {STATUS} · built by [MST Standard v{VER}](../../standard/v{VER}/MST_standard_v{VER}.md) · [open the lookup page]({SITE}/dictionary/v{VER}/) · changes against v0.1: section 11 of the standard

| | |
|---|---:|
| Lexicon entries | {n(S['entries'])} |
| Distinct MST forms | {n(S['unique_mst'])} |
| Inherited stems with a Proto-Turkic etymon | {n(S['roots'])} |
| Entries decided by a vote of two or more languages | {n(S['voted'])} |
| Entries whose headword is in the hand-written edition | {n(S['hand'])} |
| Phrases (not voted) | {n(S['phrase'])} |
| Primary words and stems changed against v0.1 | {n(S.get('changed_prev', 0))} of {n(S.get('compared_prev', 0))} |
| Word forms of the dataset with an MST form | {n(S['lookup_types'])} |

## Files

| File | Contents |
|---|---|
| `MST_lexicon.parquet` | all entries: `mst`, `pos`, `gloss_en`, `gloss_ru`, `proto_turkic`, `kind` (root, concept-primary, concept-variant, phrase), `rank`, `score_S`, `conf`, `n_lang`, `langs`, `harmonic`, `method`, `source`, `forms` (JSON: language → form in the Common Turkic Alphabet), `entry_id`, `edition` (hand: the headword is in the hand-written edition), `homonym` (meaning of another word with the same form, for review) |
| `MST_lexicon_core.csv` | inherited stems, primary concept words decided by a vote, and words of the hand-written edition ({n(S['core'])} rows) |
| `MST_evidence.parquet` | `lang`, `col`, `orig` (word in its own script), `cta`, `mst`, `entry_id`, `src` |
| `MST_Dictionary_v{VER}.xlsx` | the lexicon and the rule tables as a workbook (sheet names and notes in Uzbek) |
| `lookup/<lang>_<script>.parquet` | every word form of the dataset for one language and script, sorted by `word`: `word`, `mst`, `conf_class`, `mst_primary`, `gloss_en`, `cta`, `src` (lexicon, stem, corpus, teacher, model), `freq`, `p_model`, `n_support` |
| `lookup/index.json` | languages, row counts, file sizes and the first word of each 5,000-row block (used by the lookup page) |
| `MST_stats.json` | counts and evaluation figures |
| `index.html`, `data/` | the lookup page and its data |
| `wikibase/` | the lexicon as lexemes for <https://mstdict.wikibase.cloud/> |

The neural normaliser is the one of v0.1 (`../v0.1/MST_tagger_v0.1.pt`).

## Confidence classes

| Class | Meaning | Share of word forms | Share of running words |
|---|---|---:|---:|
{lk}

The model finds the exact MST form for {S['tagger_acc']:.1%} of inherited stems it has not seen, so classes C and D are estimates. Known limits are listed in section 9 of the standard.

## Licence

- **MST word forms and the tables computed from them** (the `mst` and `mst_primary` columns, the lexicon, the grammar tables, the sound laws): **CC0 1.0** (public domain dedication by the project owner, 2026-12-15; until then CC BY 4.0).
- **Evidence** (words of the source languages, glosses, Proto-Turkic reconstructions) keeps the licence of its source: Wiktionary (CC BY-SA 4.0), NorthEuraLex (CC BY 4.0), GATITOS in SMOL (CC BY 4.0), Unicode CLDR (Unicode License), Savelyev & Robbeets 2020 (CC BY 4.0).

This summary is not legal advice.
""")
print('pages for v' + VER, 'written; latest ->', VER)
