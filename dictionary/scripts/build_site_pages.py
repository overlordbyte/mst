#!/usr/bin/env python3
"""MST · sayt sahifalari va repo README fayllari (statik HTML; raqamlar MST_stats.json dan)."""
import os as _os
TT = _os.environ.get('TPC_ROOT', _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))   # ishchi katalog: public_out/ va mst_out/ shu yerda

import json, os, sys, markdown
REPO = sys.argv[1] if len(sys.argv) > 1 else _os.environ.get('MST_REPO', '.'); SITE = 'https://overlordbyte.github.io/mst'; GH = 'https://github.com/overlordbyte/mst'
S = json.load(open(f'{REPO}/dictionary/v0.1/MST_stats.json')); n = lambda x: f'{int(x):,}'
VERS = [dict(version='0.1', date='2026-12-12', status='first working draft', path='v0.1/', standard='../standard/v0.1/', entries=S['entries'], forms=S['lookup_types'], languages=S['languages_voting'])]
json.dump({'latest': '0.1', 'versions': VERS}, open(f'{REPO}/dictionary/versions.json', 'w'), indent=1)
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
<header class="site"><nav><a class="brand" href="{up or './'}">Modern Standard Turkic</a><a href="{up}dictionary/">Dictionary versions</a><a href="{up}standard/v0.1/">Standard v0.1</a><a href="{GH}">GitHub</a></nav></header>
<main{cls}>
{body}
</main>
<footer>Modern Standard Turkic · <a href="{GH}">github.com/overlordbyte/mst</a></footer>
</body>
</html>
"""
vrows = lambda pre: '\n'.join(f"<tr><td><a href=\"{pre}{v['path']}\"><b>v{v['version']}</b></a></td><td>{v['date']}</td><td>{v['status']}</td><td class=\"num\">{n(v['entries'])}</td><td class=\"num\">{n(v['forms'])}</td><td class=\"num\">{v['languages']}</td><td><a href=\"{pre}{v['path']}\">dictionary</a> · <a href=\"{pre}{v['standard']}\">standard</a> · <a href=\"{pre}{v['path']}#download\">files</a></td></tr>" for v in reversed(VERS))
VT = lambda pre: f"""<div class="scroll"><table><thead><tr><th>Version</th><th>Date</th><th>Status</th><th class="num">Lexicon entries</th><th class="num">Word forms covered</th><th class="num">Varieties voting</th><th>Open</th></tr></thead><tbody>
{vrows(pre)}
</tbody></table></div>"""
home = f"""<section>
  <div class="kicker">AN AVERAGED TURKIC LANGUAGE · OPEN DATA</div>
  <h1>Modern Standard Turkic</h1>
  <p>MST is a common Turkic language computed from the Turkic languages themselves. For every sound and every root, the variant with the double majority of languages and of speakers wins. It is written only with the 34 letters of the Common Turkic Alphabet, and every decision is a published rule or parameter. It continues the Ortatürk and Öztürk projects.</p>
  <div class="tiles">
    <a class="tile" href="dictionary/v0.1/"><b>Dictionary v0.1 →</b><span>convert a word from any Turkic language to MST; search the lexicon</span></a>
    <a class="tile" href="standard/v0.1/"><b>Standard v0.1 →</b><span>alphabet, formulas, sound laws, suffixes, evaluation</span></a>
    <a class="tile" href="{GH}/tree/main/datasets/turkic-parallel-collection"><b>Dataset →</b><span>Turkic Parallel Collection: 13.5 million rows, 30 languages</span></a>
    <a class="tile" href="{GH}"><b>Source →</b><span>data, build scripts and this site on GitHub</span></a>
  </div>
  <p class="note">Version 0.1 is a first working draft. Lexicon entries are decided by the vote; forms of other words are model estimates; nothing has been reviewed by native speakers or Turkologists yet.</p>
</section>
<section>
  <h2>Versions</h2>
  <p class="muted">Each version is kept at its own address and does not change after release. <a href="dictionary/latest/">dictionary/latest/</a> always points to the newest one.</p>
  {VT('dictionary/')}
</section>
<section>
  <h2>How an MST word is made</h2>
  <div class="cols">
    <div><h3>1. One alphabet</h3><p class="muted">Words of {S['languages_voting']} Turkic varieties, in Cyrillic, Latin and Arabic script, are rewritten in the Common Turkic Alphabet.</p></div>
    <div><h3>2. Double majority</h3><p class="muted">Cognates are aligned sound by sound. At each position <span class="mono">S = L + P</span> decides: the share of languages plus the share of speakers. The same score chooses between competing roots.</p></div>
    <div><h3>3. Rules</h3><p class="muted">Vowel harmony and seven sound laws keep inherited stems regular. Loanwords keep the form the vote gives them.</p></div>
    <div><h3>4. Coverage</h3><p class="muted">A neural model trained on the lexicon extends it to all {n(S['lookup_types'])} word forms of the dataset, each with a confidence class.</p></div>
  </div>
</section>
<section>
  <h2>Use the data</h2>
  <p class="muted">All files of a version are plain static files. For example, with DuckDB:</p>
  <div class="scroll"><pre style="margin:0;padding:12px 14px"><code>SELECT word, mst, mst_primary, gloss_en, conf_class
FROM '{SITE}/dictionary/v0.1/lookup/kaz_Cyrl.parquet'
WHERE word = 'жұлдыз';</code></pre></div>
</section>"""
open(f'{REPO}/index.html', 'w', encoding='utf-8').write(page('Modern Standard Turkic (MST)', 'Modern Standard Turkic: an averaged Turkic language computed from the Turkic languages by a published formula, with an open dictionary, standard and dataset.', 0, home))
dv = f"""<section>
  <div class="kicker">MST DICTIONARY</div>
  <h1>Dictionary versions</h1>
  <p>Every released version of the MST dictionary stays available at its own address, with its lookup tool, its lexicon files and the standard it was built by.</p>
  {VT('')}
  <p class="muted">Stable link to the newest version: <a href="latest/">dictionary/latest/</a>. Machine-readable list: <a href="versions.json">versions.json</a>.</p>
</section>"""
open(f'{REPO}/dictionary/index.html', 'w', encoding='utf-8').write(page('MST Dictionary — versions', 'All released versions of the Modern Standard Turkic dictionary.', 1, dv))
os.makedirs(f'{REPO}/dictionary/latest', exist_ok=True)
open(f'{REPO}/dictionary/latest/index.html', 'w', encoding='utf-8').write('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><title>MST Dictionary — latest version</title><meta http-equiv="refresh" content="0; url=../v0.1/"><link rel="canonical" href="../v0.1/"></head><body><p>The latest version is <a href="../v0.1/">v0.1</a>.</p></body></html>\n')
md = open(f'{REPO}/standard/v0.1/MST_standard_v0.1.md', encoding='utf-8').read()
html = markdown.markdown(md, extensions=['tables', 'fenced_code'])
doc = f"""<p class="kicker">MST STANDARD · v0.1 · <a href="MST_standard_v0.1.md">Markdown</a> · <a href="README.uz.md">Oʻzbekcha qisqacha</a> · tables: <a href="MST_suffixes.csv">suffixes</a>, <a href="MST_sound_laws.csv">sound laws</a>, <a href="MST_correspondences.csv">correspondences</a>, <a href="MST_languages_weights.csv">weights</a></p>
{html}"""
open(f'{REPO}/standard/v0.1/index.html', 'w', encoding='utf-8').write(page('MST Standard v0.1 — Modern Standard Turkic', 'The Modern Standard Turkic standard, version 0.1: alphabet, formulas, sound laws, suffixes, lexicon build and evaluation.', 2, doc, ' class="doc"'))
os.makedirs(f'{REPO}/standard', exist_ok=True)
open(f'{REPO}/standard/index.html', 'w', encoding='utf-8').write('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><title>MST Standard</title><meta http-equiv="refresh" content="0; url=v0.1/"><link rel="canonical" href="v0.1/"></head><body><p>The current standard is <a href="v0.1/">v0.1</a>.</p></body></html>\n')
open(f'{REPO}/.nojekyll', 'w').write('')

# ---------------------------------------------------------------- README fayllari
open(f'{REPO}/README.md', 'w', encoding='utf-8').write(f"""# MST

Modern Standard Turkic (MST): an averaged Turkic language computed from the Turkic languages by a published formula, with its standard, dictionary and the data they are built from.

**Site: {SITE}/**

| Path | Contents |
|---|---|
| [`standard/`](standard/) | **MST Standard:** alphabet, formulas, sound laws, suffixes, evaluation. Current: [v0.1](standard/v0.1/MST_standard_v0.1.md) |
| [`dictionary/`](dictionary/) | **MST Dictionary:** one folder per version with the lexicon, the lookup table for every word form of the dataset, the lookup page and the build scripts. Current: [v0.1](dictionary/v0.1/) · [open it]({SITE}/dictionary/v0.1/) |
| [`datasets/turkic-parallel-collection/`](datasets/turkic-parallel-collection/) | **Turkic Parallel Collection (TPC):** multi-way parallel sentences and cross-Turkic word tables compiled from openly licensed sources, plus a character-level specification of the Common Turkic Alphabet |
| `index.html`, `assets/` | the site served by GitHub Pages from the root of `main` |

Status: v0.1 is a first working draft. Lexicon entries are decided by a vote of the languages; forms of other words are model estimates; no native speaker or Turkologist has reviewed them yet.
""")
open(f'{REPO}/dictionary/README.md', 'w', encoding='utf-8').write(f"""# MST Dictionary

One folder per version. A version does not change after release; corrections go into the next one.

| Version | Date | Status | Lexicon entries | Word forms covered | Open |
|---|---|---|---:|---:|---|
| [v0.1](v0.1/) | 2026-12-12 | first working draft | {n(S['entries'])} | {n(S['lookup_types'])} | [{SITE.replace('https://', '')}/dictionary/v0.1/]({SITE}/dictionary/v0.1/) |

- `versions.json` lists the versions for programs; `latest/` redirects to the newest one.
- `scripts/` is the build pipeline (see [`scripts/README.md`](scripts/README.md)). It reads the Turkic Parallel Collection in [`../datasets/`](../datasets/turkic-parallel-collection/).
- The rules a version was built by are in [`../standard/`](../standard/).

## Adding a version

1. Run the pipeline in `scripts/`; `build_site.py` and `build_site_pages.py` fill `dictionary/vX.Y/` and `standard/vX.Y/`.
2. Add the version to the list in `build_site_pages.py` and point `latest/` to it.
3. The lookup files of one version take about 210 MB. GitHub Pages sites are limited to 1 GB, so keep the full lookup for recent versions and only the lexicon for old ones.
""")
open(f'{REPO}/dictionary/v0.1/README.md', 'w', encoding='utf-8').write(f"""# MST Dictionary v0.1

2026-12-12 · first working draft · built by [MST Standard v0.1](../../standard/v0.1/MST_standard_v0.1.md) · [open the lookup page]({SITE}/dictionary/v0.1/)

| | |
|---|---:|
| Lexicon entries | {n(S['entries'])} |
| Distinct MST forms | {n(S['unique_mst'])} |
| Inherited stems with a Proto-Turkic etymon | {n(S['roots'])} |
| Entries decided by a vote of two or more languages | {n(S['voted'])} |
| Word forms of the dataset with an MST form | {n(S['lookup_types'])} |

## Files

| File | Contents |
|---|---|
| `MST_lexicon.parquet` | all entries: `mst`, `pos`, `gloss_en`, `gloss_ru`, `proto_turkic`, `kind`, `rank`, `score_S`, `conf`, `n_lang`, `langs`, `harmonic`, `method`, `source`, `forms` (JSON: language → form in the Common Turkic Alphabet), `entry_id` |
| `MST_lexicon_core.csv` | inherited stems and primary concept words decided by a vote ({n(S['core'])} rows) |
| `MST_evidence.parquet` | `lang`, `col`, `orig` (word in its own script), `cta`, `mst`, `entry_id`, `src` |
| `MST_Dictionary_v0.1.xlsx` | the lexicon and the rule tables as a workbook (sheet names and notes in Uzbek) |
| `lookup/<lang>_<script>.parquet` | every word form of the dataset for one language and script, sorted by `word`: `word`, `mst`, `conf_class`, `mst_primary`, `gloss_en`, `cta`, `src`, `freq`, `p_model`, `n_support` |
| `lookup/index.json` | languages, row counts, file sizes and the first word of each 5,000-row block (used by the lookup page) |
| `MST_tagger_v0.1.pt` | the neural normaliser; load it with `scripts/tagger.py` |
| `MST_stats.json` | counts and evaluation figures |
| `index.html`, `data/` | the lookup page and its data |

`mst` is the MST form of the word itself. `mst_primary` is the primary MST word for its meaning when the lexicon knows it: Kazakh *үлкен* has `mst` ülken and `mst_primary` ulu.

## Confidence classes

| Class | Meaning | Share of word forms | Share of running words |
|---|---|---:|---:|
| A | the word is in the voted lexicon | {S['lookup']['A']['type_share']:.1%} | {S['lookup']['A']['token_share']:.1%} |
| B | a lexicon stem plus suffixes converted by the model | {S['lookup']['B']['type_share']:.1%} | {S['lookup']['B']['token_share']:.1%} |
| C | model output on which three or more languages converge, or which equals a lexicon headword | {S['lookup']['C']['type_share']:.1%} | {S['lookup']['C']['token_share']:.1%} |
| D | model output only | {S['lookup']['D']['type_share']:.1%} | {S['lookup']['D']['token_share']:.1%} |
| E | Arabic-script source that does not write all vowels | {S['lookup']['E']['type_share']:.1%} | {S['lookup']['E']['token_share']:.1%} |

The model finds the exact MST form for {S['tagger_acc']:.1%} of inherited stems it has not seen, so classes C and D are estimates. Class B has not been measured against a human reference. Known limits are listed in section 9 of the standard.

## Example

```python
import duckdb
duckdb.sql(\"\"\"
    SELECT word, mst, mst_primary, gloss_en, conf_class
    FROM 'dictionary/v0.1/lookup/kaz_Cyrl.parquet'
    WHERE word IN ('жұлдыз', 'тастар', 'үлкен')
\"\"\").show()
```

## Licence

- **MST word forms and the tables computed from them** (the `mst` and `mst_primary` columns, the suffix table, the sound laws): CC BY 4.0, the licence chosen by the project owner for MST dictionary data.
- **Evidence** (words of the source languages, glosses, Proto-Turkic reconstructions) keeps the licence of its source: Wiktionary (CC BY-SA 4.0), NorthEuraLex (CC BY 4.0), GATITOS in SMOL (CC BY 4.0), Unicode CLDR (Unicode License), Savelyev & Robbeets 2020 (CC BY 4.0), and the sentence sources listed in [`LICENSES.md`](../../datasets/turkic-parallel-collection/LICENSES.md) of the Turkic Parallel Collection. Rows taken from Wiktionary stay under its share-alike condition when redistributed.
- `assets/vendor/hyparquet/` used by the lookup page is MIT-licensed (see its `LICENSE`).

This summary is not legal advice.
""")
open(f'{REPO}/standard/README.md', 'w', encoding='utf-8').write(f"""# MST Standard

The rules of Modern Standard Turkic: alphabet and orthography, the double-majority formulas, sound laws, suffixes, and how the lexicon is built and evaluated. One folder per version.

| Version | Date | Document | Tables |
|---|---|---|---|
| v0.1 | 2026-12-12 | [MST_standard_v0.1.md](v0.1/MST_standard_v0.1.md) · [web]({SITE}/standard/v0.1/) · [Oʻzbekcha qisqacha](v0.1/README.uz.md) | [suffixes](v0.1/MST_suffixes.csv), [sound laws](v0.1/MST_sound_laws.csv), [correspondences](v0.1/MST_correspondences.csv), [languages and weights](v0.1/MST_languages_weights.csv) |
""")
print('pages written')
