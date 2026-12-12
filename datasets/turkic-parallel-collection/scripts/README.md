# Build pipeline

Everything in the Turkic Parallel Collection is produced by these scripts from public downloads. Code comments are in Uzbek.

## Requirements

- Python 3.10+ with `pandas pyarrow duckdb requests xlsxwriter orjson`
- `curl`, `zcat`, `grep` (GNU), about 40 GB of free disk and 8 GB of RAM
- Network access to Hugging Face, OPUS, Tatoeba, Wikimedia dumps, kaikki.org, raw.githubusercontent.com

Set `TPC_ROOT` to a scratch directory; `raw/`, `work/` and `out/` are created there. Without it, the parent directory of `scripts/` is used.

## Order of execution

| Step | Script | What it does |
|---:|---|---|
| 1 | `dl_big.sh` | large downloads: Tatoeba, FLORES-200, Dilmash, Wikidata sitelinks, Wiktionary extract |
| 2 | `dl_opus_catalog.py`, `dl_opus.py` | lists every OPUS corpus with a Turkic language pair, downloads the selected ones |
| 3 | `dl_small.py` | Hugging Face bitexts, Quran editions, eBible, UDHR, CLDR, lexibank, SMOL, X-WMT |
| 4 | `prep_big.sh` | pre-filters the Wiktionary and Wikidata dumps to Turkic languages |
| 5 | `b01_keyed.py` | natively keyed N-way blocks (ids, verses, articles) |
| 6 | `b02_pairs.py` | cleans and filters every pairwise corpus into `work/pairs/<group>/` |
| 7 | `b03_graph.py tatoeba talks subs news l10n wikimedia misc` | merges pairs into multi-way rows |
| 8 | `reg_sources.py` | registers tier, licence and origin for each pairwise source |
| 9 | `w01_words.py`, `w02_wikititles.py`, `z_words.py` | word tables |
| 10 | `z_assemble.py` | cell checks, tiering, deduplication, benchmark flags, Parquet output |
| 11 | `z_stats.py`, `z_alphabet.py`, `z_readme.py`, `z_excel.py core ext` | statistics, alphabet specification, Uzbek README, Excel workbooks |

Steps 1–11 build the **full** collection, including sources that may not be redistributed.

## The public release

The files published in this repository come from a second pass restricted to redistributable sources:

```bash
python3 z_public_inputs.py                       # allowed blocks and pair files, English registry
export TPC_BLOCKS=$TPC_ROOT/work/blocks_public TPC_PAIRS=$TPC_ROOT/work/pairs_public \
       TPC_OUT=$TPC_ROOT/public_out TPC_WORK=$TPC_ROOT/work/public_work TPC_PUBLIC=1
python3 b03_graph.py misc news                   # re-merge the bitext pool without excluded corpora
python3 z_assemble.py
python3 z_words.py && python3 z_stats.py && python3 z_readme.py && python3 z_excel.py core ext
python3 z_release.py <repo folder> <release assets folder>
```

The list of allowed sources is in `z_public_inputs.py`; the reasons for each exclusion are in `../LICENSES.md`.

## Adding a source

Write `work/blocks/<name>.parquet` with the columns `id`, `source` and one column per language–script (see `common.py`), register its metadata with `common.register(...)`, and rerun from step 10. Gated datasets such as FLORES+ and KazParC can be added this way with your own access.
