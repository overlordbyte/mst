#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""z_release — ochiq (qayta tarqatsa bo'ladigan manbalardan iborat) relizni GitHub repo papkasiga joylaydi:
ma'lumot fayllari, README (en/uz), LICENSES.md, docs/, scripts/. Katta fayllar reliz aktivlari papkasiga ajratiladi.

  TPC_OUT=<ochiq to'plam katalogi> python3 z_release.py <repo_papkasi> <aktivlar_papkasi>
"""
import sys, os, json, shutil, glob, math
import pandas as pd, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(__file__))
from common import *

DEST, ASSETS = sys.argv[1], sys.argv[2]
REPO, TAG, VERSION, BUILT = 'overlordbyte/mst', 'tpc-v1.0.0', '1.0.0', '2026-12-12'
SUB = 'datasets/turkic-parallel-collection'
INTREE_MAX = 48 * 1024 * 1024          # GitHub 50 MiB dan katta fayllar haqida ogohlantiradi, 100 MiB dan kattasini rad etadi
PART_MAX = 300 * 1024 * 1024           # reliz aktivlari uchun qism hajmi

T = pd.read_csv(f'{OUT}/tiers.csv'); L = pd.read_csv(f'{OUT}/languages.csv'); S = pd.read_csv(f'{OUT}/sources.csv'); C = pd.read_csv(f'{OUT}/nway_curve.csv')
W = json.load(open(f'{OUT}/stats_words.json')); ST = json.load(open(f'{OUT}/stats_sentences.json'))
n = lambda x: f'{int(x):,}'
tr = {r['tier']: r for _, r in T.iterrows()}
total = int(T['n'].sum()); multi = int(sum(r['n'] for t, r in tr.items() if t[0] in 'ABCDE')); human = int(sum(r['n'] for t, r in tr.items() if t[0] in 'ABC'))
tcols = ST['turkic_columns']; niso = len({c.split('_')[0] for c in tcols})

# ---------------------------------------------------------------- fayllarni joylash
for d in (f'{DEST}/data/sentences', f'{DEST}/data/words', f'{DEST}/docs', f'{DEST}/scripts', ASSETS):
    os.makedirs(d, exist_ok=True)
manifest = []
def place(src, rel_name, asset_name):
    size = os.path.getsize(src)
    if size <= INTREE_MAX:
        shutil.copyfile(src, f'{DEST}/{rel_name}'); manifest.append({'file': rel_name, 'where': 'repo', 'bytes': size, 'rows': pq.ParquetFile(src).metadata.num_rows if src.endswith('.parquet') else None})
    elif size <= PART_MAX or not src.endswith('.parquet'):
        shutil.copyfile(src, f'{ASSETS}/{asset_name}'); manifest.append({'file': asset_name, 'where': 'release', 'bytes': size, 'rows': pq.ParquetFile(src).metadata.num_rows if src.endswith('.parquet') else None})
    else:
        # qismlarga bo'lish: row group'larning siqilgan hajmi bo'yicha teng taqsimlanadi (har bir qism <= PART_MAX)
        pf = pq.ParquetFile(src); md = pf.metadata; ng = pf.num_row_groups
        gsz = [sum(md.row_group(g).column(c).total_compressed_size for c in range(md.num_columns)) for g in range(ng)]
        k = math.ceil(sum(gsz) * 1.03 / PART_MAX); target = sum(gsz) / k; parts, cur, acc = [], [], 0
        for g in range(ng):
            if cur and acc + gsz[g] / 2 > target * (len(parts) + 1) and len(parts) < k - 1: parts.append(cur); cur = []
            cur.append(g); acc += gsz[g]
        parts.append(cur); k = len(parts)
        for p, groups in enumerate(parts):
            fn = asset_name.replace('.parquet', f'_part{p+1}of{k}.parquet'); w = pq.ParquetWriter(f'{ASSETS}/{fn}', pf.schema_arrow, compression='zstd'); rows = 0
            for g in groups:
                t = pf.read_row_group(g); w.write_table(t); rows += t.num_rows
            w.close(); manifest.append({'file': fn, 'where': 'release', 'bytes': os.path.getsize(f'{ASSETS}/{fn}'), 'rows': rows})
for f in sorted(glob.glob(f'{OUT}/parquet/sentences/*.parquet')):
    b = os.path.basename(f); place(f, f'data/sentences/{b}', f'TPC_v{VERSION}_sentences_{b}')
for f in sorted(glob.glob(f'{OUT}/parquet/words/*.parquet')):
    b = os.path.basename(f); place(f, f'data/words/{b}', f'TPC_v{VERSION}_words_{b}')
for f in sorted(glob.glob(f'{OUT}/excel/*.xlsx')):
    b = f'TPC_v{VERSION}_' + os.path.basename(f); shutil.copyfile(f, f'{ASSETS}/{b}'); manifest.append({'file': b, 'where': 'release', 'bytes': os.path.getsize(f), 'rows': None})
for f in ('sources', 'languages', 'tiers', 'nway_curve', 'pair_cooccurrence_human'):
    shutil.copyfile(f'{OUT}/{f}.csv', f'{DEST}/docs/{f}.csv')
shutil.copyfile(f'{ROOT}/out/docs/common-turkic-alphabet.md', f'{DEST}/docs/common-turkic-alphabet.md')
for f in sorted(glob.glob(f'{ROOT}/scripts/*.py') + glob.glob(f'{ROOT}/scripts/*.sh')):
    shutil.copyfile(f, f'{DEST}/scripts/{os.path.basename(f)}')
shutil.copyfile(f'{ROOT}/scripts/README.md', f'{DEST}/scripts/README.md')
json.dump(manifest, open(f'{DEST}/docs/manifest.json', 'w'), indent=1)
mb = lambda b: f'{b / 1048576:.1f} MB'
REL = f'https://github.com/{REPO}/releases/tag/{TAG}'
DL = f'https://github.com/{REPO}/releases/download/{TAG}'

# ---------------------------------------------------------------- matn bo'laklari
TD = {
 'A_gold_nway': ('Gold N-way', 'Human translation, natively aligned by id: FLORES-200, NTREX-128, X-WMT, Belebele, UDHR, SMOL, OLDI Seed, SUMI prompts. Mostly evaluation benchmarks.',
                 "Oltin N-way", "Inson tarjimasi, tabiiy id bo'yicha hizalangan: FLORES-200, NTREX-128, X-WMT, Belebele, UDHR, SMOL, OLDI Seed, SUMI. Asosan baholash to'plamlari."),
 'B_multiway_human': ('Human, multi-way', 'Human translation with at least two Turkic languages: Tatoeba links, MASSIVE, Dilmash (Karakalpak–Uzbek), Lutfiy (Uzbek Latin–Arabic script), and Bashkir, Chuvash, Khakas, Tuvan and Karakalpak bitexts joined on identical Russian or English sentences.',
                      "Inson tarjimasi, ko'p tilli", "Kamida 2 ta turkiy til: Tatoeba, MASSIVE, Dilmash (qoraqalpoq–o'zbek), Lutfiy (o'zbek lotin–arab yozuvi), bir xil ruscha yoki inglizcha gap orqali birlashtirilgan boshqird, chuvash, xakas, tuva, qoraqalpoq korpuslari."),
 'C_localization': ('Software localization', 'Interface strings from GNOME, KDE, Ubuntu, translatewiki and tldr-pages: short, volunteer-translated, up to 20+ languages per row.',
                    'Interfeys satrlari', "GNOME, KDE, Ubuntu, translatewiki, tldr-pages: qisqa satrlar, ko'ngillilar tarjimasi."),
 'D_mined': ('Mined pairs', 'Turkic–Turkic sentence pairs mined automatically from the web and Wikipedia (NLLB, WikiMatrix). Not translations of each other; filter on `score`.',
             'Avtomatik topilgan juftliklar', "NLLB va WikiMatrix: avtomatik topilgan turkiy–turkiy gap juftliklari. Tarjima emas; `score` bo'yicha filtrlang."),
 'E_noisy_or_unverified': ('Noisy alignment', 'Wikipedia Content Translation (OPUS wikimedia): human edits over machine drafts, sentence alignment is loose.',
                           'Shovqinli hizalanish', "Vikipediya Content Translation (OPUS wikimedia): mashina qoralamasi ustidan inson tahriri, gaplar hizalanishi bo'sh."),
 'F_bitext_pivot': ('Bilingual', 'One Turkic language plus English or Russian. Most of the volume for Bashkir, Chuvash, Khakas, Tuvan and Karakalpak is here.',
                    'Ikki tilli', "Bitta turkiy til va ingliz yoki rus. Boshqird, chuvash, xakas, tuva, qoraqalpoq uchun asosiy hajm shu yerda."),
}
def where(tier):
    m = [x for x in manifest if tier in x['file'] and 'sentences' in x['file']]
    return 'repo' if m and m[0]['where'] == 'repo' else 'release'
tier_rows_en = '\n'.join(f"| **{t[0]}** | {TD[t][0]} | {n(r['n'])} | {TD[t][1]} | {where(t)} |" for t, r in tr.items())
tier_rows_uz = '\n'.join(f"| **{t[0]}** | {TD[t][2]} | {n(r['n'])} | {TD[t][3]} |" for t, r in tr.items())
cur = C[(C.scope == 'A+B (inson tarjimasi)') & (C.k_langs >= 2)]
pick = [k for k in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15) if k in set(cur.k_langs)]
curve_rows = '\n'.join(f"| {int(r.k_langs)} | {n(r.complete_rows)} | {r.langs} |" for _, r in cur.iterrows() if r.k_langs in pick)
curC = C[(C.scope == 'A+B+C (+lokalizatsiya)')]
curveC_rows = '\n'.join(f"| {int(r.k_langs)} | {n(r.complete_rows)} | {r.langs} |" for _, r in curC.iterrows() if r.k_langs in (12, 15, 18, 20) )
tc = [c for c in L.columns if c[:2] in ('A_', 'B_', 'C_', 'D_', 'E_', 'F_')]
lang_rows = '\n'.join(f"| `{r['column']}` | {r['language']} | {r['branch']} | " + ' | '.join(n(r[c]) if r[c] else '·' for c in tc) + f" | {n(r['total'])} |" for _, r in L.iterrows())
lang_head = '| Column | Language | Branch | ' + ' | '.join(c[0] for c in tc) + ' | Total |\n|---|---|---|' + '---:|' * (len(tc) + 1)
src_rows = '\n'.join(f"| {r['source']} | {str(r['base_tier'])[0]} | {n(r['rows_in_collection'])} | {r['license']} | {r['origin']} | {str(r['url']).split(' ; ')[0]} |" for _, r in S.iterrows())
repo_files = '\n'.join(f"| `{x['file']}` | {n(x['rows']) if x['rows'] else '—'} | {mb(x['bytes'])} |" for x in manifest if x['where'] == 'repo')
rel_files = '\n'.join(f"| [`{x['file']}`]({DL}/{x['file']}) | {n(x['rows']) if x['rows'] else '—'} | {mb(x['bytes'])} |" for x in manifest if x['where'] == 'release')
EXCLUDED_EN = """| Source | Why it is not in this release |
|---|---|
| Quran translations (Tanzil, QuranEnc) | non-commercial, no-modification terms |
| eBible: Azerbaijani, Turkish | CC BY-NC and CC BY-ND (the Uyghur text, CC BY-SA, is included) |
| TED2020, NeuLab-TedTalks, QED | CC BY-NC-ND / research-only terms |
| OpenSubtitles | site terms rather than an open licence |
| WMT-News, News-Commentary, GoURMET, ELRC Kazakh legal | research-use or unclear terms |
| *The Little Prince* in Sakha, Bashkir, Tatar, Karachay-Balkar, Chuvash, Altai, Khakas | translations under copyright |
| Tatar–Russian, Sakha–Russian (three corpora), Altai–Russian, Uzbek–Kazakh corpora | publishers state no licence |
| Karachay-Balkar–Russian corpus | CC BY-NC-SA |
| FLORES+ additions (Chuvash, Karakalpak, Khakas, Tuvan, Southern Uzbek), KazParC, QIRIM Crimean Tatar corpus | gated on Hugging Face; add them with your own access |
| TIL Corpus (training part) | contains JW300, withdrawn from OPUS over copyright, with no per-line source labels |
| YaTURK-7lang | machine-translated |"""

# ---------------------------------------------------------------- README.md (English)
README = f"""# Turkic Parallel Collection (TPC)

Multi-way parallel sentences and cross-Turkic word tables, compiled from openly licensed sources into one schema and graded by quality.

`v{VERSION}` · built {BUILT} · {n(total)} rows · {niso} Turkic languages in {len(tcols)} language–script columns · pivot languages: English, Russian

Every row holds the same sentence, phrase or word in as many Turkic languages as an open source provides. Every row also says where it came from and how far its alignment can be trusted.

## At a glance

| Tier | Name | Rows | What it contains | Where |
|:---:|---|---:|---|:---:|
{tier_rows_en}

- Rows with at least two Turkic languages: **{n(multi)}**; of these, human-translated (tiers A–C): **{n(human)}**.
- Word tables: **{n(W['cognates_wiktionary']['rows'])}** Proto-Turkic cognate sets, **{n(W['concepts']['rows'])}** concepts, **{n(W['wiki_titles']['rows'])}** Wikipedia titles, **{n(W['cognates_savelyev_transcription']['rows'])}** expert-coded cognate classes in transcription.

Quality order is A, B, C, E, D. Tier F is not multi-way, but it is where most low-resource Turkic text lives.

## Read this first: the table is sparse

No open, human-translated corpus has every Turkic language in every row at scale. TPC stores what exists: a row has text for the languages its source covers and nulls for the rest. A strict N-way slice is one `dropna` away, and it shrinks fast as languages are added.

Complete rows in tiers A+B (human translation), for the best language set of each size:

| Languages | Complete rows | Language set |
|---:|---:|---|
{curve_rows}

With interface strings (tier C) added, wider sets become possible:

| Languages | Complete rows | Language set |
|---:|---:|---|
{curveC_rows}

Counts are per language: either script of a language counts as that language. The full table is in [`docs/nway_curve.csv`](docs/nway_curve.csv).

## Getting the data

Files in this folder:

| File | Rows | Size |
|---|---:|---:|
{repo_files}

Larger files are attached to the release [`{TAG}`]({REL}):

| File | Rows | Size |
|---|---:|---:|
{rel_files}

Files named `_partXofY` are slices of one table and can be read together.

```python
import pandas as pd

df = pd.read_parquet("data/sentences/B_multiway_human.parquet")

# strict N-way: rows complete in all four languages
langs = ["tur_Latn", "azj_Latn", "kaz_Cyrl", "tat_Cyrl"]
nway = df.dropna(subset=langs)

# training split: drop benchmarks and rows that overlap them
train = df[df["split"] == "train"]
```

```sql
-- DuckDB, across tiers
SELECT tier, count(*)
FROM read_parquet('data/sentences/*.parquet', union_by_name = true)
WHERE uzn_Latn IS NOT NULL AND kaz_Cyrl IS NOT NULL
GROUP BY tier;
```

## Schema

| Column | Meaning |
|---|---|
| `id` | stable identifier: `source:key` for natively aligned sources, a content hash otherwise |
| `tier` | quality tier, see above |
| `source` | source name; several names joined by `+` mean the row was merged from several corpora |
| `domain` | broad domain of the source |
| `unit` | `sentence`, `phrase` or `word` |
| `split` | `train`; `benchmark` for evaluation sets; `benchmark_overlap` for other rows that share a sentence with a benchmark |
| `n_turkic`, `n_pivot` | number of Turkic languages and of pivot languages in the row |
| `score` | tier D only: the mining score published with the source |
| `eng_Latn`, `rus_Cyrl` | pivot languages |
| `xxx_Yyyy` | one column per language and script: ISO 639-3 code plus ISO 15924 script, e.g. `uzn_Latn`, `kaz_Cyrl`, `uig_Arab` |

Text is never transliterated. `uzn_Latn` and `uzn_Cyrl` are separate columns because the sources are in different scripts.

## Language coverage

Filled cells per column and tier.

{lang_head}
{lang_rows}

## Word tables

| File | Rows | What it is | Built from |
|---|---:|---|---|
| `data/words/cognates_wiktionary.parquet` | {n(W['cognates_wiktionary']['rows'])} | one row per Proto-Turkic root, one column per language with the reflexes of that root | Wiktionary Proto-Turkic entries and etymology sections |
| `data/words/concepts.parquet` | {n(W['concepts']['rows'])} | one row per concept, one column per language with the word for it | Wiktionary translation tables, NorthEuraLex, GATITOS, Unicode CLDR |
| `data/words/cognates_savelyev_transcription.parquet` | {n(W['cognates_savelyev_transcription']['rows'])} | expert cognate classes for 254 basic concepts in 32 Turkic varieties, in scholarly transcription | Savelyev & Robbeets (2020) |
| `data/words/wiki_titles.parquet` | {n(W['wiki_titles']['rows'])} | article titles shared by at least two Turkic Wikipedias | Wikidata sitelinks |

Single-word and short-phrase rows found in the sentence sources stay in the sentence tables with `unit = 'word'` or `'phrase'`.

## How it was built

1. **Cleaning.** Unicode NFC; control characters and markup residue removed; whitespace normalised; per-script fixes such as the Uzbek `oʻ gʻ` apostrophes and Arabic presentation forms.
2. **Routing by script.** Each text is assigned to a language–script column by its dominant script.
3. **Multi-way rows.** Natively keyed sources are joined on their keys. Pairwise corpora are merged as a graph: a node is a (language, normalised sentence), an edge is an aligned pair. An edge survives only if it is the majority translation in both directions, and components are merged so that a row never holds two sentences for one language.
4. **Filters.** Length ratio, untranslated copies, mojibake, over-long texts, Latin residue in Cyrillic- and Arabic-script sources.
5. **Deduplication** on the normalised Turkic content, keeping the higher tier.
6. **Benchmark hygiene.** FLORES-200, NTREX-128, X-WMT and Belebele rows carry `split = benchmark`; rows elsewhere that share a sentence with them carry `benchmark_overlap`.

Details and the reasoning behind each step: [`docs/methodology.md`](docs/methodology.md). The whole pipeline is in [`scripts/`](scripts/).

## Limitations

- Row counts, id uniqueness and tier invariants were verified; samples from every tier were read. Translations were not reviewed by native speakers.
- Tier D pairs are mined, not translated. Low scores are loose matches.
- Tier E alignment is noisy.
- Rows merged across corpora through a short pivot sentence can pair context-dependent translations.
- Source licences are as declared by each publisher and were not independently verified.
- Coverage is uneven: Turkish, Azerbaijani, Uzbek, Tatar and Bashkir dominate; Nogai, Kumyk, Gagauz, Shor and Dolgan have only a few hundred cells.

## Licensing

TPC has no single licence. Each row keeps the licence of its source, listed with attribution in [`LICENSES.md`](LICENSES.md). This release contains only sources whose publishers allow redistribution under an open licence.

Left out of this release:

{EXCLUDED_EN}

The build scripts can regenerate a collection that includes sources you have the right to use.

## Common Turkic Alphabet

[`docs/common-turkic-alphabet.md`](docs/common-turkic-alphabet.md) specifies the 34 letters of the Common Turkic Alphabet (Baku, 11 September 2024) down to Unicode code points, with sources. TPC text is not transliterated into it.

## Credit

TPC is a compilation. If you use it, cite the original datasets you draw on; names, licences and links are in [`LICENSES.md`](LICENSES.md) and [`docs/sources.csv`](docs/sources.csv).

O'zbekcha: [`README.uz.md`](README.uz.md)
"""
open(f'{DEST}/README.md', 'w', encoding='utf-8').write(README)

# ---------------------------------------------------------------- README.uz.md
README_UZ = f"""# Turkic Parallel Collection (TPC)

Turkiy tillar uchun ko'p tilli parallel gaplar va so'z jadvallari. Ochiq litsenziyali manbalardan yig'ilgan, yagona sxemaga keltirilgan va sifat darajalariga ajratilgan.

`v{VERSION}` · yig'ilgan sana {BUILT} · {n(total)} qator · {niso} ta turkiy til, yozuv variantlari bilan {len(tcols)} ustun · tayanch tillar: ingliz, rus

## Darajalar

| Daraja | Nomi | Qatorlar | Mazmuni |
|:---:|---|---:|---|
{tier_rows_uz}

- Kamida 2 ta turkiy tilli qatorlar: **{n(multi)}**; shundan inson tarjimasi (A–C): **{n(human)}**.
- So'z jadvallari: **{n(W['cognates_wiktionary']['rows'])}** pra-turkiy kognat to'plami, **{n(W['concepts']['rows'])}** tushuncha, **{n(W['wiki_titles']['rows'])}** Vikipediya sarlavhasi, **{n(W['cognates_savelyev_transcription']['rows'])}** kognat sinfi (transkripsiyada).

## Jadval siyrak

Inson tarjimasidan iborat, barcha tillarda to'liq katta N-way turkiy korpus mavjud emas. Shuning uchun har qatorda manba qamragan tillar to'ldirilgan, qolganlari bo'sh. Qat'iy N-way kesim `dropna` bilan olinadi va tillar qo'shilgani sari tez kichrayadi (A+B darajalar):

| Tillar soni | To'liq qatorlar | Til to'plami |
|---:|---:|---|
{curve_rows}

## Ustunlar

`id`, `tier`, `source`, `domain`, `unit` (sentence / phrase / word), `split` (train / benchmark / benchmark_overlap), `n_turkic`, `n_pivot`, `score` (faqat D), `eng_Latn`, `rus_Cyrl` va til ustunlari (`uzn_Latn`, `kaz_Cyrl`, `uig_Arab` …). Matn hech qayerda transliteratsiya qilinmagan.

## Fayllar

Kichik fayllar shu papkada (`data/`), kattalari [`{TAG}`]({REL}) reliziga biriktirilgan. To'liq ro'yxat va foydalanish misollari: [`README.md`](README.md).

## Litsenziya

Yagona litsenziya yo'q: har qator o'z manbasining litsenziyasida qoladi ([`LICENSES.md`](LICENSES.md)). Bu relizga faqat qayta tarqatishga ochiq litsenziya bilan ruxsat bergan manbalar kirgan. Qur'on va Bibliya tarjimalarining bir qismi, TED/QED, OpenSubtitles, litsenziyasi ko'rsatilmagan korpuslar kiritilmagan; ro'yxati `README.md` da.

## Umumiy turkiy alifbo

[`docs/common-turkic-alphabet.md`](docs/common-turkic-alphabet.md): 34 harf, aniq Unicode belgilari va manbalari.
"""
open(f'{DEST}/README.uz.md', 'w', encoding='utf-8').write(README_UZ)

# ---------------------------------------------------------------- LICENSES.md
LIC = f"""# Licences and attribution

The Turkic Parallel Collection is a compilation. It has no single licence: **each row is covered by the licence of the source named in its `source` column**. Rows merged from several sources (`A+B`) are covered by all of them.

- Licences are quoted as declared by each publisher on {BUILT}. They were not independently verified.
- Changes made to the source texts: Unicode normalisation, removal of control characters and markup residue, whitespace normalisation, script-specific character fixes, filtering, deduplication and re-alignment into multi-way rows. No text was translated or transliterated.
- Share-alike sources (CC BY-SA) keep their share-alike condition.

## Sentence sources in this release

| Source | Tier | Rows | Licence | Origin | Link |
|---|:---:|---:|---|---|---|
{src_rows}

## Word-table sources

| Table | Source | Licence | Link |
|---|---|---|---|
| `cognates_wiktionary`, part of `concepts` | English Wiktionary, via the kaikki.org machine-readable extract | CC BY-SA 4.0 and GFDL | https://kaikki.org/dictionary/rawdata.html |
| part of `concepts` | NorthEuraLex 0.9 (Dellert et al. 2020), CLDF dataset | CC BY 4.0 | https://github.com/lexibank/northeuralex |
| part of `concepts` | GATITOS, in SMOL (Google) | CC BY 4.0 | https://huggingface.co/datasets/google/smol |
| part of `concepts` | Unicode CLDR locale data | Unicode License | https://github.com/unicode-org/cldr-json |
| `cognates_savelyev_transcription` | Savelyev & Robbeets (2020), CLDF dataset | CC BY 4.0 | https://github.com/lexibank/savelyevturkic |
| `wiki_titles` | Wikidata sitelinks | CC0 1.0 | https://dumps.wikimedia.org/wikidatawiki/ |

## Not included

{EXCLUDED_EN}

## Documentation and scripts

The documentation and build scripts in this folder were written for this collection. Their licence is set by the repository owner at the repository level.
"""
open(f'{DEST}/LICENSES.md', 'w', encoding='utf-8').write(LIC)

# ---------------------------------------------------------------- docs/methodology.md
ov = {r['tier']: (int(r['bench']), int(r['ovl'])) for _, r in T.iterrows()}
METH = f"""# Methodology

How the Turkic Parallel Collection v{VERSION} was built. Script names refer to [`../scripts/`](../scripts/).

## 1. Column naming and scripts

A column is one language in one script: ISO 639-3 code, underscore, ISO 15924 script (`uzn_Latn`, `kaz_Cyrl`, `uig_Arab`). The script of every text is detected from its letters (at least 60 % of letters in one script) and the text goes to the matching column. Text is never transliterated, so one language can have several columns.

Source language codes are mapped to these columns in `common.py`. Azerbaijani in Arabic script goes to `azb_Arab`, Uzbek in Arabic script to `uzs_Arab`.

## 2. Cleaning (`common.py`)

- Unicode NFC.
- Removal of control and formatting characters (bidi marks, soft hyphen, zero-width space; the zero-width non-joiner is kept because Arabic-script orthographies need it).
- Removal of simple markup residue and HTML entities.
- Whitespace collapsed to single spaces.
- Uzbek Latin: every apostrophe variant after o/g becomes U+02BB (`oʻ`, `gʻ`); the tutuq belgisi becomes U+02BC.
- Arabic script: tatweel removed, presentation forms mapped to base letters.
- Chuvash: Latin look-alike letters ă ĕ ç ÿ, common in older Chuvash text, mapped to Cyrillic ӑ ӗ ҫ ӳ.

## 3. Natively keyed sources (`b01_keyed.py`)

FLORES-200, NTREX-128, Belebele, OLDI Seed, MASSIVE and SMOL are joined on their own ids; UDHR on article number; the Bible on verse reference (the BibleNLP verse-aligned corpus; merged verse ranges are dropped); X-WMT on the English source sentence.

## 4. Pairwise sources to multi-way rows (`b02_pairs.py`, `b03_graph.py`)

Pairs are first filtered. Defaults: both sides non-empty and at most 1,000 characters, length ratio at most 3.5 for pairs longer than 24 characters, identical source and target dropped. Tatoeba uses a ratio of 4.0; Lutfiy (book paragraphs in two scripts) uses 6.0 and 3,000 characters.

Multi-way rows are then built per source group (Tatoeba; interface strings; Wikipedia Content Translation; the pool of Russian- and English-pivot bitexts):

1. A node is a (column, normalised sentence). Normalisation for matching is lower-casing and removal of everything that is not a letter or digit.
2. An edge is an aligned pair; its weight is the number of times the pair occurs.
3. An edge is kept only if it carries at least half of the weight from each endpoint to the other endpoint's language. This removes one-to-many alignments of short, ambiguous sentences.
4. Edges are processed by descending weight in a union-find structure, with one constraint: two components are merged only if they share no language column. A row therefore never contains two different sentences for one language.
5. Each component with at least two nodes becomes a row; its `source` lists the corpora that contributed accepted edges.

This is what turns separate Bashkir–Russian, Chuvash–Russian, Tuvan–Russian and Khakas–Russian corpora into Bashkir–Chuvash–Tuvan–Khakas rows wherever they translate the same Russian sentence.

## 5. Assembly (`z_assemble.py`)

- **Cell checks.** A cell is emptied if it is longer than 2,000 characters, contains U+FFFD or mojibake patterns, equals the English cell (Latin-script columns) or the Russian cell (Cyrillic-script columns, longer than 12 characters).
- **Latin residue.** In OPUS and bitext sources, Latin-script text under Kazakh, Tatar and Uyghur codes is almost always untranslated English and is dropped. translatewiki (explicit Latin-script locales) and Tatoeba (genuine Latin-script Tatar) are exempt.
- **Copies.** Outside tier A, a row is dropped if two different languages in the same script have the same text longer than 25 characters; in tier C the threshold is 3 characters.
- **Tiering.** A row with at least two Turkic languages takes the tier of its source; a row with one Turkic language and a pivot goes to tier F; anything else is dropped.
- **Deduplication.** Rows with the same normalised Turkic content are collapsed, keeping the highest tier and the widest row.
- **Unit.** `sentence` if any Turkic cell has five or more tokens, or two or more tokens and sentence-final punctuation; `word` if every cell is one token; otherwise `phrase`.
- **Benchmark flags.** Cells of FLORES-200, NTREX-128, X-WMT and Belebele longer than 20 characters are hashed; any other row containing one of them is marked `benchmark_overlap`.

## 6. Tier D scores

`score` is the margin-based mining score distributed with NLLB in OPUS. It starts at 1.04. Higher is closer; a threshold between 1.06 and 1.10 is a reasonable starting point. WikiMatrix rows have no score.

## 7. Word tables (`w01_words.py`, `w02_wikititles.py`)

- **Cognates.** Each Proto-Turkic entry of the English Wiktionary gives one row; its descendant tree is flattened into language columns. Reflexes named in the etymology sections of individual Turkic entries are added to the matching root. Forms are kept only in scripts the language is actually written in.
- **Concepts.** Wiktionary translation tables (one row per English headword and sense), NorthEuraLex, GATITOS and CLDR names are put in the same shape. Up to four synonyms per cell, separated by `; `.
- **Savelyev & Robbeets.** One row per expert cognate class; forms are in the authors' transcription, so columns are named after their varieties, not after orthographies.
- **Wikipedia titles.** Wikidata sitelinks for the Turkic Wikipedias; trailing disambiguation in parentheses removed; namespace pages dropped; titles in the wrong script for their column dropped; rows whose Turkic titles are all identical dropped.

## 8. Checks run on the final tables

- Every id is unique across tiers.
- No row outside tier F has fewer than two Turkic languages.
- Row totals in the statistics equal the row counts of the files.
- Random samples of every tier and of the multi-way merged rows were read.

Benchmark rows: {n(ov.get('A_gold_nway', (0, 0))[0])} in tier A. Rows flagged `benchmark_overlap` across all tiers: {n(sum(v[1] for v in ov.values()))}.
"""
open(f'{DEST}/docs/methodology.md', 'w', encoding='utf-8').write(METH)
CHANGELOG = f"""# Changelog

## v{VERSION} · {BUILT}

First public release.

- {n(total)} rows in six quality tiers; {niso} Turkic languages in {len(tcols)} language–script columns; English and Russian pivots.
- Tiers A, B, C and E and four word tables in the repository; tiers D and F and two Excel workbooks attached to release `{TAG}`.
- Built only from sources whose publishers allow redistribution; see `LICENSES.md` for the list and for what was left out.
- Character-level specification of the Common Turkic Alphabet in `docs/common-turkic-alphabet.md`.
"""
open(f'{DEST}/CHANGELOG.md', 'w', encoding='utf-8').write(CHANGELOG)
print('repo fayllari:', sum(1 for x in manifest if x['where'] == 'repo'), '| reliz aktivlari:', sum(1 for x in manifest if x['where'] == 'release'))
for x in manifest: print(f"  {x['where']:8s} {mb(x['bytes']):>10s} {x['rows'] or '':>10} {x['file']}")
