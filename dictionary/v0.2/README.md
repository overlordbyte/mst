# MST Dictionary v0.2

2026-12-15 · second working draft · built by [MST Standard v0.2](../../standard/v0.2/MST_standard_v0.2.md) · [open the lookup page](https://overlordbyte.github.io/mst/dictionary/v0.2/) · changes against v0.1: section 11 of the standard

| | |
|---|---:|
| Lexicon entries | 61,721 |
| Distinct MST forms | 39,657 |
| Inherited stems with a Proto-Turkic etymon | 2,303 |
| Entries decided by a vote of two or more languages | 25,157 |
| Entries whose headword is in the hand-written edition | 1,788 |
| Phrases (not voted) | 88 |
| Primary words and stems changed against v0.1 | 1,585 of 25,730 |
| Word forms of the dataset with an MST form | 7,771,615 |

## Files

| File | Contents |
|---|---|
| `MST_lexicon.parquet` | all entries: `mst`, `pos`, `gloss_en`, `gloss_ru`, `proto_turkic`, `kind` (root, concept-primary, concept-variant, phrase), `rank`, `score_S`, `conf`, `n_lang`, `langs`, `harmonic`, `method`, `source`, `forms` (JSON: language → form in the Common Turkic Alphabet), `entry_id`, `edition` (hand: the headword is in the hand-written edition), `homonym` (meaning of another word with the same form, for review) |
| `MST_lexicon_core.csv` | inherited stems, primary concept words decided by a vote, and words of the hand-written edition (17,857 rows) |
| `MST_evidence.parquet` | `lang`, `col`, `orig` (word in its own script), `cta`, `mst`, `entry_id`, `src` |
| `MST_Dictionary_v0.2.xlsx` | the lexicon and the rule tables as a workbook (sheet names and notes in Uzbek) |
| `lookup/<lang>_<script>.parquet` | every word form of the dataset for one language and script, sorted by `word`: `word`, `mst`, `conf_class`, `mst_primary`, `gloss_en`, `cta`, `src` (lexicon, stem, corpus, teacher, model), `freq`, `p_model`, `n_support` |
| `lookup/index.json` | languages, row counts, file sizes and the first word of each 5,000-row block (used by the lookup page) |
| `MST_stats.json` | counts and evaluation figures |
| `index.html`, `data/` | the lookup page and its data |
| `wikibase/` | the lexicon as lexemes for <https://mstdict.wikibase.cloud/> |

The neural normaliser is the one of v0.1 (`../v0.1/MST_tagger_v0.1.pt`).

## Confidence classes

| Class | Meaning | Share of word forms | Share of running words |
|---|---|---:|---:|
| A | the word is in the lexicon | 0.9% | 25.8% |
| B | a lexicon stem plus suffixes, or the analysis of the translator's teacher | 20.4% | 39.2% |
| C | model output on which three or more languages converge, or which equals a lexicon headword | 14.3% | 15.8% |
| D | model output only | 62.8% | 18.9% |
| E | Arabic-script source that does not write all vowels | 1.6% | 0.3% |

The model finds the exact MST form for 55.9% of inherited stems it has not seen, so classes C and D are estimates. Known limits are listed in section 9 of the standard.

## Licence

- **MST word forms and the tables computed from them** (the `mst` and `mst_primary` columns, the lexicon, the grammar tables, the sound laws): **CC0 1.0** (public domain dedication by the project owner, 2026-12-15; until then CC BY 4.0).
- **Evidence** (words of the source languages, glosses, Proto-Turkic reconstructions) keeps the licence of its source: Wiktionary (CC BY-SA 4.0), NorthEuraLex (CC BY 4.0), GATITOS in SMOL (CC BY 4.0), Unicode CLDR (Unicode License), Savelyev & Robbeets 2020 (CC BY 4.0).

This summary is not legal advice.
