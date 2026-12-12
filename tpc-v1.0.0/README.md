# Turkic Parallel Collection v1.0.0 — tiers D and F

The two large tiers of the [Turkic Parallel Collection](https://github.com/overlordbyte/mst/tree/main/datasets/turkic-parallel-collection). Tiers A, B, C and E are on the `main` branch. Schema, sources, licences and method are documented there; the files here have exactly the same columns.

| Tier | What it contains | Files | Rows | Size |
|:---:|---|---:|---:|---:|
| **D** Mined pairs | Turkic–Turkic sentence pairs mined automatically from the web and Wikipedia (NLLB, WikiMatrix). They are not translations of each other; filter on `score`. | 12 | 6,044,772 | 466 MB |
| **F** Bilingual | One Turkic language plus English or Russian. Most of the text for Bashkir, Chuvash, Khakas, Tuvan and Karakalpak is here. | 24 | 6,901,818 | 792 MB |

Each tier is split into parts of at most 45 MB because GitHub does not accept larger files comfortably. Every part is a complete Parquet file (zstd); the parts of a tier, read in order, are the original table row for row. [`manifest.json`](manifest.json) lists rows, bytes and SHA-256 of every part.

## Get the files

```bash
git clone --depth 1 --single-branch --branch data https://github.com/overlordbyte/mst.git mst-data     # about 1.3 GB
```

## Read them

```python
import duckdb
duckdb.sql("SELECT count(*) FROM read_parquet('mst-data/tpc-v1.0.0/sentences/D_mined.part-*.parquet') WHERE score >= 1.06")

import pyarrow.dataset as ds
t = ds.dataset('mst-data/tpc-v1.0.0/sentences', format='parquet')     # both tiers; the column `tier` tells them apart
```

To use them with the project scripts, copy or link the part files into `datasets/turkic-parallel-collection/data/sentences/` of a checkout of `main`. The scripts choose tiers by the first letter of the file name.

## Excel workbooks

`excel/TurkicParallel_Core.xlsx` (50.6 MB) and `excel/TurkicParallel_Extended.xlsx` (91.3 MB) hold the human-translated tiers and the word tables as spreadsheets, for people who do not use Parquet. They are derived from the same build.

## Licence

Every row keeps the licence of its source, named in the column `source`; the list is in [`LICENSES.md`](https://github.com/overlordbyte/mst/blob/main/datasets/turkic-parallel-collection/LICENSES.md) on `main`. Only sources that allow redistribution are included.
