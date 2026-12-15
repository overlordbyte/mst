# MST Dictionary v0.1

2026-12-12 · first working draft · built by [MST Standard v0.1](../../standard/v0.1/MST_standard_v0.1.md) · [open the lookup page](https://overlordbyte.github.io/mst/dictionary/v0.1/)

| | |
|---|---:|
| Lexicon entries | 63,529 |
| Distinct MST forms | 41,373 |
| Inherited stems with a Proto-Turkic etymon | 2,303 |
| Entries decided by a vote of two or more languages | 25,326 |
| Word forms of the dataset with an MST form | 7,771,615 |

## Files

| File | Contents |
|---|---|
| `MST_lexicon.parquet` | all entries: `mst`, `pos`, `gloss_en`, `gloss_ru`, `proto_turkic`, `kind`, `rank`, `score_S`, `conf`, `n_lang`, `langs`, `harmonic`, `method`, `source`, `forms` (JSON: language → form in the Common Turkic Alphabet), `entry_id` |
| `MST_lexicon_core.csv` | inherited stems and primary concept words decided by a vote (17,834 rows) |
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
| A | the word is in the voted lexicon | 0.9% | 27.5% |
| B | a lexicon stem plus suffixes converted by the model | 18.2% | 30.6% |
| C | model output on which three or more languages converge, or which equals a lexicon headword | 14.6% | 18.3% |
| D | model output only | 64.6% | 23.3% |
| E | Arabic-script source that does not write all vowels | 1.6% | 0.3% |

The model finds the exact MST form for 55.9% of inherited stems it has not seen, so classes C and D are estimates. Class B has not been measured against a human reference. Known limits are listed in section 9 of the standard.

## Example

```python
import duckdb
duckdb.sql("""
    SELECT word, mst, mst_primary, gloss_en, conf_class
    FROM 'dictionary/v0.1/lookup/kaz_Cyrl.parquet'
    WHERE word IN ('жұлдыз', 'тастар', 'үлкен')
""").show()
```

## Licence

- **MST word forms and the tables computed from them** (the `mst` and `mst_primary` columns, the lexicon, the grammar tables, the sound laws): **CC0 1.0** (public domain dedication by the project owner, 2026-12-15; until then CC BY 4.0).
- **Evidence** (words of the source languages, glosses, Proto-Turkic reconstructions) keeps the licence of its source: Wiktionary (CC BY-SA 4.0), NorthEuraLex (CC BY 4.0), GATITOS in SMOL (CC BY 4.0), Unicode CLDR (Unicode License), Savelyev & Robbeets 2020 (CC BY 4.0), and the sentence sources listed in [`LICENSES.md`](../../datasets/turkic-parallel-collection/LICENSES.md) of the Turkic Parallel Collection. Rows taken from Wiktionary stay under its share-alike condition when redistributed.
- `assets/vendor/hyparquet/` used by the lookup page is MIT-licensed (see its `LICENSE`).

This summary is not legal advice.
