# Turkic Parallel Collection (TPC)

Multi-way parallel sentences and cross-Turkic word tables, compiled from openly licensed sources into one schema and graded by quality.

`v1.0.0` · built 2026-12-12 · 13,483,599 rows · 30 Turkic languages in 41 language–script columns · pivot languages: English, Russian

Every row holds the same sentence, phrase or word in as many Turkic languages as an open source provides. Every row also says where it came from and how far its alignment can be trusted.

## At a glance

| Tier | Name | Rows | What it contains | Where |
|:---:|---|---:|---|:---:|
| **A** | Gold N-way | 17,373 | Human translation, natively aligned by id: FLORES-200, NTREX-128, X-WMT, Belebele, UDHR, SMOL, OLDI Seed, SUMI prompts. Mostly evaluation benchmarks. | repo |
| **B** | Human, multi-way | 228,505 | Human translation with at least two Turkic languages: Tatoeba links, MASSIVE, Dilmash (Karakalpak–Uzbek), Lutfiy (Uzbek Latin–Arabic script), and Bashkir, Chuvash, Khakas, Tuvan and Karakalpak bitexts joined on identical Russian or English sentences. | repo |
| **C** | Software localization | 84,951 | Interface strings from GNOME, KDE, Ubuntu, translatewiki and tldr-pages: short, volunteer-translated, up to 20+ languages per row. | repo |
| **D** | Mined pairs | 6,044,772 | Turkic–Turkic sentence pairs mined automatically from the web and Wikipedia (NLLB, WikiMatrix). Not translations of each other; filter on `score`. | release |
| **E** | Noisy alignment | 206,180 | Wikipedia Content Translation (OPUS wikimedia): human edits over machine drafts, sentence alignment is loose. | repo |
| **F** | Bilingual | 6,901,818 | One Turkic language plus English or Russian. Most of the volume for Bashkir, Chuvash, Khakas, Tuvan and Karakalpak is here. | release |

- Rows with at least two Turkic languages: **6,581,781**; of these, human-translated (tiers A–C): **330,829**.
- Word tables: **2,313** Proto-Turkic cognate sets, **26,125** concepts, **389,228** Wikipedia titles, **660** expert-coded cognate classes in transcription.

Quality order is A, B, C, E, D. Tier F is not multi-way, but it is where most low-resource Turkic text lives.

## Read this first: the table is sparse

No open, human-translated corpus has every Turkic language in every row at scale. TPC stores what exists: a row has text for the languages its source covers and nulls for the rest. A strict N-way slice is one `dropna` away, and it shrinks fast as languages are added.

Complete rows in tiers A+B (human translation), for the best language set of each size:

| Languages | Complete rows | Language set |
|---:|---:|---|
| 2 | 92,133 | uzn kaa |
| 3 | 8,843 | uzn kaz kir |
| 4 | 8,790 | azj uzn kaz kir |
| 5 | 8,606 | tur azj uzn kaz kir |
| 6 | 4,450 | tur azj uzn kaz kir bak |
| 7 | 4,096 | tur azj tuk uzn kaz kir tat |
| 8 | 4,082 | tur azj tuk uzn uig kaz kir tat |
| 9 | 4,042 | tur azj tuk uzn uig kaz kir tat bak |
| 10 | 2,017 | tur azj tuk uzn uig kaz kir tat bak crh |
| 11 | 2,009 | tur azj azb tuk uzn uig kaz kir tat bak crh |
| 12 | 36 | tur azj tuk gag uzn uig kaz kir kaa tat sah tyv |
| 13 | 35 | tur azj tuk gag uzn uig kaz kir kaa tat crh sah tyv |
| 15 | 35 | tur azj tuk gag uzn uig kaz kir kaa tat crh sah tyv kjh alt |

With interface strings (tier C) added, wider sets become possible:

| Languages | Complete rows | Language set |
|---:|---:|---|
| 12 | 1,358 | tur azj azb tuk uig kaz tat bak krc sah tyv chv |
| 15 | 948 | tur azj azb tuk uig kaz kaa tat bak krc sah tyv kjh alt chv |
| 18 | 463 | tur azj azb tuk uzn uig kaz kir kaa tat bak crh krc sah tyv kjh alt chv |
| 20 | 193 | tur azj azb tuk uzn uig kaz kir kaa tat bak crh kum krc sty sah tyv kjh alt chv |

Counts are per language: either script of a language counts as that language. The full table is in [`docs/nway_curve.csv`](docs/nway_curve.csv).

## Getting the data

Files in this folder:

| File | Rows | Size |
|---|---:|---:|
| `data/sentences/A_gold_nway.parquet` | 17,373 | 5.3 MB |
| `data/sentences/B_multiway_human.parquet` | 228,505 | 21.9 MB |
| `data/sentences/C_localization.parquet` | 84,951 | 8.8 MB |
| `data/sentences/E_noisy_or_unverified.parquet` | 206,180 | 28.7 MB |
| `data/words/cognates_savelyev_transcription.parquet` | 660 | 0.1 MB |
| `data/words/cognates_wiktionary.parquet` | 2,313 | 0.3 MB |
| `data/words/concepts.parquet` | 26,125 | 2.0 MB |
| `data/words/wiki_titles.parquet` | 389,228 | 23.2 MB |

Larger files are attached to the release [`tpc-v1.0.0`](https://github.com/overlordbyte/mst/releases/tag/tpc-v1.0.0):

| File | Rows | Size |
|---|---:|---:|
| [`TPC_v1.0.0_sentences_D_mined_part1of2.parquet`](https://github.com/overlordbyte/mst/releases/download/tpc-v1.0.0/TPC_v1.0.0_sentences_D_mined_part1of2.parquet) | 3,010,560 | 258.4 MB |
| [`TPC_v1.0.0_sentences_D_mined_part2of2.parquet`](https://github.com/overlordbyte/mst/releases/download/tpc-v1.0.0/TPC_v1.0.0_sentences_D_mined_part2of2.parquet) | 3,034,212 | 261.3 MB |
| [`TPC_v1.0.0_sentences_F_bitext_pivot_part1of3.parquet`](https://github.com/overlordbyte/mst/releases/download/tpc-v1.0.0/TPC_v1.0.0_sentences_F_bitext_pivot_part1of3.parquet) | 2,809,856 | 296.7 MB |
| [`TPC_v1.0.0_sentences_F_bitext_pivot_part2of3.parquet`](https://github.com/overlordbyte/mst/releases/download/tpc-v1.0.0/TPC_v1.0.0_sentences_F_bitext_pivot_part2of3.parquet) | 2,306,048 | 307.8 MB |
| [`TPC_v1.0.0_sentences_F_bitext_pivot_part3of3.parquet`](https://github.com/overlordbyte/mst/releases/download/tpc-v1.0.0/TPC_v1.0.0_sentences_F_bitext_pivot_part3of3.parquet) | 1,785,914 | 305.9 MB |
| [`TPC_v1.0.0_TurkicParallel_Core.xlsx`](https://github.com/overlordbyte/mst/releases/download/tpc-v1.0.0/TPC_v1.0.0_TurkicParallel_Core.xlsx) | — | 48.2 MB |
| [`TPC_v1.0.0_TurkicParallel_Extended.xlsx`](https://github.com/overlordbyte/mst/releases/download/tpc-v1.0.0/TPC_v1.0.0_TurkicParallel_Extended.xlsx) | — | 87.0 MB |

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

| Column | Language | Branch | A | B | C | D | E | F | Total |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `eng_Latn` | English (pivot) | pivot | 17,249 | 54,988 | 72,402 | · | 21,694 | 3,004,548 | 3,170,881 |
| `rus_Cyrl` | Russian (pivot) | pivot | 9,491 | 87,392 | 30,653 | · | 42,337 | 4,133,336 | 4,303,209 |
| `tur_Latn` | Turkish | Oghuz | 8,854 | 41,543 | 72,278 | 2,093,416 | 84,217 | 1,503,695 | 3,804,003 |
| `azj_Latn` | Azerbaijani (North, Latin) | Oghuz | 8,866 | 23,295 | 34,050 | 1,751,817 | 38,716 | 92,218 | 1,948,962 |
| `azj_Cyrl` | Azerbaijani (North, Cyrillic) | Oghuz | 31 | 15 | 7 | 8 | 204 | 2,100 | 2,365 |
| `azb_Arab` | Azerbaijani (South, Arabic) | Oghuz | 2,009 | · | 5,473 | · | 1,359 | 1,131 | 9,972 |
| `tuk_Latn` | Turkmen (Latin) | Oghuz | 4,035 | 3,380 | 8,135 | 8,498 | 1,236 | 4,008 | 29,292 |
| `tuk_Cyrl` | Turkmen (Cyrillic) | Oghuz | 31 | 4 | · | · | · | 6 | 41 |
| `gag_Latn` | Gagauz | Oghuz | 31 | 49 | 458 | · | 127 | 22 | 687 |
| `ota_Arab` | Ottoman Turkish (Arabic) | Oghuz | · | 1,003 | · | · | · | 37 | 1,040 |
| `ota_Latn` | Ottoman Turkish (Latin) | Oghuz | · | 629 | · | · | · | 28 | 657 |
| `slr_Latn` | Salar | Oghuz | 31 | · | · | · | · | · | 31 |
| `qxq_Arab` | Qashqai | Oghuz | · | 17 | · | · | · | · | 17 |
| `uzn_Latn` | Uzbek (Latin) | Karluk | 9,145 | 128,738 | 22,320 | 1,617,425 | 98,807 | 1,500,659 | 3,377,094 |
| `uzn_Cyrl` | Uzbek (Cyrillic) | Karluk | 30 | 159 | 1,997 | 170,016 | 692 | 23,427 | 196,321 |
| `uzs_Arab` | Southern Uzbek (Arabic) | Karluk | · | 36,816 | · | 1,580 | 2 | 2,576 | 40,974 |
| `uig_Arab` | Uyghur (Arabic) | Karluk | 4,036 | 5,224 | 15,690 | 629,497 | 75 | 31,802 | 686,324 |
| `uig_Latn` | Uyghur (Latin) | Karluk | 30 | 3 | 177 | · | · | 30,252 | 30,462 |
| `uig_Cyrl` | Uyghur (Cyrillic) | Karluk | · | 5 | · | · | · | 29,431 | 29,436 |
| `chg_Arab` | Chagatai | Karluk | · | 8 | · | · | · | · | 8 |
| `kaz_Cyrl` | Kazakh (Cyrillic) | Kipchak | 9,178 | 2,052 | 43,769 | 386,400 | 22,883 | 67,205 | 531,487 |
| `kaz_Latn` | Kazakh (Latin) | Kipchak | 2 | 77 | 2,032 | · | · | 10 | 2,121 |
| `kaz_Arab` | Kazakh (Arabic) | Kipchak | · | · | 1,536 | · | 15 | 1 | 1,552 |
| `kir_Cyrl` | Kyrgyz | Kipchak | 15,034 | 523 | 10,144 | 1,524,757 | 3,424 | 12,280 | 1,566,162 |
| `kaa_Latn` | Karakalpak (Latin) | Kipchak | · | 99,474 | 5,134 | · | 17,419 | 186,281 | 308,308 |
| `kaa_Cyrl` | Karakalpak (Cyrillic) | Kipchak | 330 | 3 | · | · | 32 | 28 | 393 |
| `tat_Cyrl` | Tatar (Cyrillic) | Kipchak | 4,161 | 9,791 | 8,581 | 2,245,038 | 67,871 | 108,131 | 2,443,573 |
| `tat_Latn` | Tatar (Latin) | Kipchak | · | 8,566 | 1,295 | · | · | 8,543 | 18,404 |
| `bak_Cyrl` | Bashkir | Kipchak | 5,127 | 38,126 | 12,623 | 979,300 | 77,567 | 1,588,785 | 2,701,528 |
| `crh_Latn` | Crimean Tatar (Latin) | Kipchak | 8,228 | 638 | 15,597 | 681,792 | 161 | 929 | 707,345 |
| `crh_Cyrl` | Crimean Tatar (Cyrillic) | Kipchak | · | 25 | 1,078 | · | 29 | 10 | 1,142 |
| `nog_Cyrl` | Nogai | Kipchak | · | 261 | 374 | · | · | 8 | 643 |
| `kum_Cyrl` | Kumyk | Kipchak | · | 128 | 1,385 | · | · | 13 | 1,526 |
| `krc_Cyrl` | Karachay-Balkar | Kipchak | · | 133 | 15,255 | · | 17 | 246 | 15,651 |
| `sty_Cyrl` | Siberian Tatar | Kipchak | · | · | 570 | · | · | · | 570 |
| `sah_Cyrl` | Sakha (Yakut) | Siberian | 455 | 938 | 7,057 | · | 1,245 | 6,144 | 15,839 |
| `tyv_Cyrl` | Tuvan | Siberian | 1,718 | 21,757 | 3,622 | · | 1,578 | 191,812 | 220,487 |
| `kjh_Cyrl` | Khakas | Siberian | 1,743 | 8,509 | 3,344 | · | · | 202,820 | 216,416 |
| `alt_Cyrl` | Southern Altai | Siberian | 154 | 444 | 3,743 | · | 12 | 1,066 | 5,419 |
| `cjs_Cyrl` | Shor | Siberian | 31 | · | · | · | · | · | 31 |
| `dlg_Cyrl` | Dolgan | Siberian | · | · | 550 | · | · | · | 550 |
| `chv_Cyrl` | Chuvash | Oghur | 144 | 39,709 | 4,993 | · | 133 | 1,371,106 | 1,416,085 |
| `otk_Latn` | Old Turkic (translit.) | Historical | · | 3 | · | · | · | · | 3 |

## Word tables

| File | Rows | What it is | Built from |
|---|---:|---|---|
| `data/words/cognates_wiktionary.parquet` | 2,313 | one row per Proto-Turkic root, one column per language with the reflexes of that root | Wiktionary Proto-Turkic entries and etymology sections |
| `data/words/concepts.parquet` | 26,125 | one row per concept, one column per language with the word for it | Wiktionary translation tables, NorthEuraLex, GATITOS, Unicode CLDR |
| `data/words/cognates_savelyev_transcription.parquet` | 660 | expert cognate classes for 254 basic concepts in 32 Turkic varieties, in scholarly transcription | Savelyev & Robbeets (2020) |
| `data/words/wiki_titles.parquet` | 389,228 | article titles shared by at least two Turkic Wikipedias | Wikidata sitelinks |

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

| Source | Why it is not in this release |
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
| YaTURK-7lang | machine-translated |

The build scripts can regenerate a collection that includes sources you have the right to use.

## Common Turkic Alphabet

[`docs/common-turkic-alphabet.md`](docs/common-turkic-alphabet.md) specifies the 34 letters of the Common Turkic Alphabet (Baku, 11 September 2024) down to Unicode code points, with sources. TPC text is not transliterated into it.

## Credit

TPC is a compilation. If you use it, cite the original datasets you draw on; names, licences and links are in [`LICENSES.md`](LICENSES.md) and [`docs/sources.csv`](docs/sources.csv).

O'zbekcha: [`README.uz.md`](README.uz.md)
