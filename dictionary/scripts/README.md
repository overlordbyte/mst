# MST build scripts

Python 3.10+, `pandas pyarrow duckdb torch xlsxwriter`. Set `TPC_ROOT` to the folder that holds `public_out/` of the Turkic Parallel Collection; results go to `$TPC_ROOT/mst_out/`. Code comments are in Uzbek.

| Step | Script | What it does |
|---:|---|---|
| 1 | `translit.py` | any Turkic script → Common Turkic Alphabet (library; run it for a self-test) |
| 2 | `engine.py`, `goldlib.py` | alignment, double-majority vote, sound laws, harmony (library) |
| 3 | `build_gold.py` | lexicon from cognate sets and concept rows |
| 4 | `morph.py` | suffix table |
| 5 | `vocab.py`, `apply_translit.py` | every word form of the dataset, transliterated |
| 6 | `tagger.py train` | neural normaliser, first pass |
| 7 | `bootstrap.py 4`, then `tagger.py train mst_out/boot_train.parquet` | word forms voted in parallel sentences; retrain |
| 8 | `build_lookup.py`, `refine_lookup.py` | MST form and confidence class for every word form |
| 8c | `teacher_lookup.py` | (v0.2) the translator teacher's analyses (`translator/data/words/`) replace model guesses of classes C and D |
| 9 | `build_release.py`, `build_excel.py`, `build_page.py` | standard document, tables, workbook, lookup page data |
| 10 | `build_site.py`, `build_version_pages.py` (v0.2 on; `build_site_pages.py` made the v0.1 pages and must not be rerun: it overwrites the home page) | files of a version in the repository and the GitHub Pages site (`MST_REPO` = repository root, `HYPARQUET_SRC` = `src/` of the hyparquet npm package) |

## Version 0.2

Set `MST_VER=0.2` and `MST_DATE`. Step 3 reads the hand-written edition's decisions from `dictionary/ai/decisions.tsv` (or `MST_AI`), keeps only Turkic voters, and writes `gold_orig.parquet` (every source word in its own script) for the Wikibase records. Step 9 needs the grammar file made by `translator/teacher/grammar.py` (`MST_GRAMMAR`, default `$TPC_ROOT/teacher/grammar_v0.2.json`) and, to count changes, the previous `gold_entries.parquet` (`MST_PREV`). The tagger of v0.1 is reused (steps 6–7 are not rerun). `build_lookup.py` stops after its time budget (first argument, seconds; default 520) and continues where it stopped when run again.
