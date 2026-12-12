# Methodology

How the Turkic Parallel Collection v1.0.0 was built. Script names refer to [`../scripts/`](../scripts/).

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

Benchmark rows: 9,341 in tier A. Rows flagged `benchmark_overlap` across all tiers: 927.
