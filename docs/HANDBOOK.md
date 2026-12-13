# Maintainer handbook

Everything needed to continue this project without the conversation in which it was built. Written 2026-12-13.
If this file and the code disagree, the code is right; correct this file in the same commit.

Read in this order: this handbook → [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md) (what is wrong and what to do next) → [`DECISIONS.md`](DECISIONS.md) (why things are the way they are) → [`../ROADMAP.md`](../ROADMAP.md) (targets and milestones).

## 1. The project on one page

Modern Standard Turkic (MST) is a written standard meant to be readable by speakers of all Turkic languages. Its forms are not invented: every letter, stem and suffix is chosen by a fixed voting rule over the living and historical Turkic languages. The project has three products that build on each other.

| Product | Version | Where | State |
|---|---|---|---|
| Turkic Parallel Collection (dataset) | v1.0.0 | [`datasets/turkic-parallel-collection/`](../datasets/turkic-parallel-collection/) | tiers A, B, C, E on `main`; tiers D, F on the [`data` branch](https://github.com/overlordbyte/mst/tree/data/tpc-v1.0.0) |
| MST Standard (alphabet, sound laws, spelling rules) | v0.1 | [`standard/v0.1/`](../standard/v0.1/) | published |
| MST Dictionary (lexicon + lookup for 7,771,615 word forms) | v0.1 | [`dictionary/v0.1/`](../dictionary/v0.1/) and the site | published |
| Grammar (function words, suffixes) | v0.2 draft | [`translator/grammar_v0.2_draft.json`](../translator/grammar_v0.2_draft.json), [`translator/README.md`](../translator/README.md) | draft, not a published standard yet |
| Teacher (rule-based converter) | v2 draft | [`translator/teacher/`](../translator/teacher/) | convergence T3 = 31.65 |
| Student (neural translator) | v1 | [`translator/student/v1/`](../translator/student/v1/) | trained 2026-12-13 from v0 on teacher v2; agreement with the teacher 95.0 chrF (v0: 93.8) |
| Translator page | experimental | [`translator/index.html`](../translator/index.html), <https://overlordbyte.github.io/mst/translator/> | student v1 in the browser (`?v=v0` loads the earlier model) |
| Site | | <https://overlordbyte.github.io/mst/> | GitHub Pages, served from the root of `main` |

Owner: GitHub `overlordbyte`, Kaggle `abdurakhmon04`.

## 2. Rules that must not be broken

1. **Alphabet.** MST output uses only the 34 letters of the Common Turkic Alphabet: `A B C Ç D E Ə F G Ğ H X I İ J K Q L M N Ñ O Ö P R S Ş T U Ū Ü V Y Z`. No Cyrillic, no Arabic script, no national extra letters. `Ū` belongs to the alphabet but v0.1 does not use it. [w] is written `V`, Cyrillic `ц` is written `TS`. Details and sources: [`datasets/turkic-parallel-collection/docs/common-turkic-alphabet.md`](../datasets/turkic-parallel-collection/docs/common-turkic-alphabet.md).
2. **Forms come from the vote, not from taste.** A form changes only because the data or a written rule changed, and the change is recorded in `DECISIONS.md` or the changelog.
3. **Licences.** Public data contains only sources whose licence allows redistribution ([`LICENSES.md`](../datasets/turkic-parallel-collection/LICENSES.md)). NLLB model weights (CC BY-NC) are not used as a model base. Apertium analysers (GPL-3.0) are used as a tool to produce training data and are not shipped inside a model.
4. **No secrets.** No passwords, tokens or API keys in the repository, in notebooks or in documentation.
5. **Published versions do not change.** A mistake in `v0.1` is fixed in `v0.2`, not by editing `v0.1`.
6. **Every claimed improvement is measured** with the metrics of section 7 on the held-out FLORES-200 sentences, and the number goes into the history table.

## 3. Repository map

```
README.md, ROADMAP.md, CHANGELOG.md     project entry points
index.html, assets/, .nojekyll          the site (static; no build step)
docs/                                   this documentation
datasets/turkic-parallel-collection/    the dataset v1.0.0
  data/sentences/*.parquet                tiers A, B, C, E (537,009 rows); tiers D and F are on the `data` branch
  data/words/                             word-level tables
  docs/                                   methodology, alphabet, sources, statistics
  scripts/                                the full build pipeline (see its README)
standard/v0.1/                          the MST standard: Markdown, rendered page, tables
dictionary/
  v0.1/                                   lexicon (Parquet, CSV, XLSX), evidence, lookup/<column>.parquet, the lookup page, the neural normaliser
  scripts/                                build pipeline of standard + dictionary (see its README)
  wikibase/                               import of the lexicon into https://mstdict.wikibase.cloud/ as lexemes (see its README)
  ai/                                     the hand-written edition: README.md (rules, entry format, how to continue), one file per letter (01-A.md ... 34-Z.md), queue.tsv (all words, most used first), done.tsv (what is decided), tools/ (next.py lists, check.py checks); entries are written by hand, never generated
  versions.json, latest/                  version list and redirect used by the site
translator/
  README.md                               state of grammar v0.2, teacher and student
  grammar_v0.2_draft.json                 function words and suffixes chosen by vote
  teacher/                                analyse.py, grammar.py, teacher.py, build_words.py
  student/                                model.py, train.py, translate.py
  eval/                                   convergence.py (T3), coverage.py, result files
  data/words/                             teacher output for 1,620,624 word forms (word, mst, src, stem)
  data/transfer_mined.json                experiment: word replacements mined from multi-way rows; not applied (decision 23)
  data/an/                                morphological analyses of those word forms
  data/gold/                              gold_entries.parquet, gold_pairs.parquet: the voted lexicon with its evidence, as the scripts read it
  setup_workdir.py                        rebuilds the working directory of the scripts from repository files
```

Code comments are mostly in Uzbek; documentation is in English.

## 4. What is not in the repository

| What | Size | Where it is | How to get it back |
|---|---:|---|---|
| Dataset tier D (6,044,772 mined pairs), tier F (6,901,818 bilingual rows), the two Excel workbooks | 1.4 GB | **in the repository, on the `data` branch** (`tpc-v1.0.0/`), not on `main` | `git clone --depth 1 --single-branch --branch data https://github.com/overlordbyte/mst.git` |
| Raw downloads of all sources | 12 GB | build machine only | `dl_small.py`, `dl_opus.py`, `dl_big.sh` download them again |
| Full private build, including sources that may not be redistributed | 3.2 GB | build machine only | rerun the dataset pipeline without the public filter |
| Word lists per language (`mst_out/vocab`, `vocab_cta`) | 174 MB | build machine only | `dictionary/scripts/vocab.py`, `apply_translit.py` |
| Kaggle notebook `mst-student-v0` | | private in the owner's Kaggle account | section 6.4 gives its complete content |

The build machine was a temporary cloud workspace. Treat everything in this table that is marked "build machine only" as lost; all of it can be rebuilt with the scripts.

**Why a separate branch.** GitHub Pages publishes the whole `main` branch as the site and allows 1 GB; `main` is about 385 MB. Large data therefore goes to the `data` branch, in files of at most 45 MB (GitHub refuses files over 100 MB). Never merge `data` into `main`.

## 5. How MST forms are made

Full text: [`standard/v0.1/`](../standard/v0.1/). The constants live in `dictionary/scripts/engine.py`. Summary:

1. **Transliteration.** Every script (Latin, Cyrillic, Arabic) of every language is mapped to the Common Turkic Alphabet by `translit.py`. Arabic-script columns are approximate because short vowels are not written.
2. **Cognate alignment.** Forms of the same word are aligned letter by letter (Needleman–Wunsch with a sound-similarity table). Words are grouped into cognate sets with a similarity threshold of 0.36 (pairwise precision 0.946, recall 0.838 against the expert classes of Savelyev and Robbeets).
3. **Double majority.** At each position the variant `v` with the highest score `S(v) = L(v) + P(v)` wins: `L` is the share of languages that have it, `P` the share of speakers. Speaker numbers (millions) are the ones of the Öztürk program: Turkish 60, Azerbaijani 29, Uzbek 28, Kazakh 14, Uyghur 10, Turkmen 6, Tatar 5.3, Kyrgyz 5, Bashkir 1.4, Chuvash 1.3 and so on; historical languages count 0 speakers.
4. **Historical layer.** The Proto-Turkic form receives 28% of the language vote (`HIST_SHARE = 0.28`).
5. **Harmony.** A harmonic candidate is preferred when scores are within 0.3 (`HARM_DELTA`). If confidence is below 0.5, the medoid of the attested forms is taken instead of a letter-by-letter mix.
6. **Sound laws for inherited stems**: initial `t-`, `k-/q-`, `b-`; `*č → ç`, `*š → ş`, `*ŋ → ñ`, `*d → y` after a vowel. `Q`/`Ğ` stand with back vowels, `K`/`G` with front vowels.
7. **Lookup for every word form** (`refine_lookup.py`). Each of the 7,771,615 word forms of the dataset gets an MST form and a confidence class: A the word is in the lexicon (27.5% of running words), B lexicon stem plus a suffix from the model (30.6%), C neural model, confirmed by agreement (18.3%), D neural model only (23.3%), E Arabic-script approximation (0.3%).
8. **Neural normaliser** (`tagger.py`): a character-level BiGRU that rewrites a transliterated word into MST. On 2,032 Proto-Turkic roots it has never seen it is exactly right in 55.9% of cases (leaving the word unchanged: 37.6%).

## 6. Pipelines

Python 3.10+. Packages: `pandas pyarrow duckdb regex torch xlsxwriter`; for the analysers `turkicnlp pyhfst`; for browser export `onnx onnxruntime`.

### 6.1 Dataset
[`datasets/turkic-parallel-collection/scripts/README.md`](../datasets/turkic-parallel-collection/scripts/README.md) lists every step. Method: [`docs/methodology.md`](../datasets/turkic-parallel-collection/docs/methodology.md). A new source needs: a licence that allows redistribution, an entry in `reg_sources.py`, a rebuild, new statistics, and a new dataset version.

### 6.2 Standard and dictionary
[`dictionary/scripts/README.md`](../dictionary/scripts/README.md) lists the ten steps from transliteration to the site files.

### 6.3 Teacher and word table
```bash
python3 translator/setup_workdir.py work          # links repository files into the layout the scripts expect
export TPC_ROOT=$PWD/work
python3 translator/teacher/teacher.py              # converts FLORES with the teacher, prints T3 (expected: 31.65)
python3 translator/teacher/grammar.py              # rewrites the grammar JSON from the vote tables inside the file
python3 translator/teacher/build_words.py          # teacher output for every word form -> translator/data/words/
python3 translator/teacher/analyse.py 50000        # only when new word forms need analyses; downloads the analysers
```
`teacher.py` reads three switches from the environment: `TRANSFER=0` turns lexical transfer off, `NEURAL=0` turns the neural stem fallback off, `TAG=name` names the result file. `analyse.py` downloads Apertium analysers through `turkicnlp` into `~/.turkicnlp/models` and reads them with `pyhfst` (the C++ `hfst` binding does not build on Python 3.13).

How the teacher converts one word, in this order: function-word table → strict lexical transfer → exact lexicon entry → morphological analysis (lemma replaced by its MST stem, each tag by its MST suffix, joined by the rules of grammar v0.2) → v0.1 lookup. The `src` column of `translator/data/words/<column>.parquet` records which of these produced each form: `fw`, `transfer`, `lexicon`, `analysed`, `fallback`.

### 6.4 Training the student on Kaggle
Free Kaggle accounts get about 30 GPU hours a week and sessions of at most 12 hours; the account must be phone-verified.

1. kaggle.com → Code → New Notebook. Name it (first run: `mst-student-v0`).
2. Settings → Accelerator → **GPU T4 x2**. Settings → internet must be **on**.
3. One code cell:
   ```
   !git clone -q --depth 1 https://github.com/overlordbyte/mst.git /tmp/mst
   !pip install -q regex
   !cd /tmp/mst && git log --oneline | head -1 && nvidia-smi -L
   !python /tmp/mst/translator/student/train.py --hours 3.0 --out /kaggle/working
   ```
4. Save Version → **Save & Run All (Commit)** → Advanced Settings → *Run with GPU for this session* → Save. The run continues after the browser is closed.
5. Progress: the notebook's page → Logs. A line `epoch E step N loss/char X` appears every 500 steps.
6. When it has finished, the Output tab holds `mst_student.pt` (weights, half precision), `config.json` (character list and sizes), `eval.json` (metrics) and `samples.txt` (source, teacher and model output side by side).

What `train.py` does: builds training pairs from the repository alone (every sentence of tiers A, B, C, E converted word by word with `translator/data/words`, plus the word table as one-word examples); holds out all FLORES-200 rows and the words that occur only in them; trains a character-level Transformer (6+6 layers, width 384, 25.5 million parameters, no language tag in the input); evaluates on held-out sentences. First run: 1,194,714 sentences + 1,543,596 one-word examples, 1,271 characters, about 3 steps a second on two T4 GPUs, loss 4.21 → 1.10 in 100 minutes (the floor with label smoothing 0.1 is about 1.04). `--tiny` runs a smoke test on a CPU in under a minute.

### 6.5 Using a trained model
The files of a model live in `translator/student/<version>/`: `mst_student.pt` (weights), `config.json` (character list, sizes), `eval.json`, `samples.txt`, and the browser files `encoder.int8.onnx`, `decoder.int8.onnx`. Kaggle's download of `mst_student.pt` may arrive named `.zip` (a PyTorch file is a zip archive); rename it, do not unpack it. To use a model:
```bash
python translator/student/translate.py "Kitob — bilim bulog'i"
python translator/student/translate.py            # interactive
```
**Browser files.** `python translator/student/export_onnx.py --model translator/student/v0 --int8` writes the ONNX files and prints three checks: the largest difference from the PyTorch logits, how many test sentences come out identical, and the time per character. Commit only the `.int8.onnx` files (27 MB); the full-precision files (106 MB) can be rebuilt at any time. Then add `version` and `onnx_bytes` to `config.json` as in `v0`. The page `translator/index.html` loads `student/v0/` by default and another version with `?v=<folder>`.

**Testing the page.** Serve the repository with `python -m http.server` and open `/translator/`; `window.mstTranslate(text)` returns the translation, which makes a headless-browser test a few lines of Playwright.

### 6.6 Publishing the site
The site is the repository itself: GitHub Pages serves the root of `main`, `.nojekyll` switches the Jekyll build off. A push to `main` publishes. The dictionary lookup page reads `dictionary/<version>/lookup/<column>.parquet` with HTTP range requests (vendored `hyparquet` 1.35.1 in `assets/vendor/`), so those files must stay sorted and keep their 5,000-row groups; `lookup/index.json` holds the first word of each group. A new dictionary version is a new folder plus an entry in `dictionary/versions.json`; `dictionary/latest/` redirects to the newest.

## 7. Metrics

Defined in [`../ROADMAP.md`](../ROADMAP.md). T1 rule compliance, T2 lexicon consistency, T3 convergence, T4 comprehension by speakers, T5 coverage.

T3 is the one measured so far: the same FLORES-200 sentence (2,009 sentences) is converted from ten languages (Turkish, Azerbaijani, Uzbek, Kazakh, Kyrgyz, Tatar, Bashkir, Uyghur, Turkmen, Crimean Tatar) and the outputs are compared pairwise with chrF (character n-grams 1–6, β = 2). Script: `translator/eval/convergence.py`.

| Date | Converter | T3 | Result file |
|---|---|---:|---|
| 2026-12-12 | transliteration only | 23.4 | `eval/convergence_v0.1.json` |
| 2026-12-12 | dictionary v0.1 lookup | 29.58 | `eval/convergence_v0.1.json` |
| 2026-12-12 | teacher v0 | 31.29 | `eval/convergence_teacher_v0.json` |
| 2026-12-12 | teacher v1 | 31.50 | `eval/convergence_teacher_v1.json` |
| 2026-12-13 | teacher v2 | 31.65 | `eval/convergence_teacher_v2.json` |
| 2026-12-13 | student v1, on 400 held-out rows only (teacher v2 on the same rows: 32.31) | 32.46 | `student/v1/eval.json` |
| 2026-12-12 | student v0, on 400 held-out rows only (teacher on the same rows: 32.15) | 32.30 | `student/v0/eval.json` |

The target of 40 is provisional: independent translations choose different words, and the closest pair (Bashkir–Tatar) reaches about 45. Add a row for every new converter or model.

## 8. Recipes

**A word comes out wrong.** Look the word up in `translator/data/words/<column>.parquet` and read `src`.
- `fw`: change the vote table `FW_SRC` in `teacher/grammar.py`.
- `transfer`: the strict transfer table is built in `load_transfer()` of `teacher.py`.
- `lexicon`: the lexicon entry is wrong; that is a dictionary matter and belongs to the next dictionary version (`dictionary/scripts`).
- `analysed`: the stem or a tag mapping is wrong; tag mappings are in `gen()` of `teacher.py`, suffix forms in `SUF_SRC` of `grammar.py`.
- `fallback`: the form comes from the v0.1 lookup because no analysis or mapping exists. Add the missing tag mapping, or accept it until the next dictionary version.
Then rerun `teacher.py` (T3 must not fall), `build_words.py`, and retrain the student.

**A morphological tag has no MST suffix.** `eval/convergence_teacher_v1.json` lists them under `sources` as `unmapped:<tag>` with counts. Decide the MST suffix by the vote (add a row to `SUF_SRC`), map the tag in `gen()`, measure.

**Add a language or a script.** Transliteration table in `translit.py`; speaker number in `SPK` of `engine.py`; analyser code in the list `L` of `analyse.py` if Apertium has one; the dataset must contain a column `<ISO 639-3>_<ISO 15924>`.

**Retrain the student.** Push the new word table, then repeat section 6.4 with a new notebook version. To continue from an existing model instead of starting from zero, add `--init /tmp/mst/translator/student/v0 --peak_lr 3e-4` to the training command; the character list of that model is kept, so characters it does not know stay unknown.

**Release a version.** Update `CHANGELOG.md`, the tables in section 1 and section 7, `ROADMAP.md`; add the version folder; push. GitHub releases and tags are created by the owner in the GitHub interface.

## 9. Verified facts (2026-12-13)

- Lexicon: 63,529 entries (2,303 roots, 23,592 primary words of a concept, 37,634 variants; the published v0.1 statistics say 23,338 primary words because they leave out 254 that come from the Savelyev–Robbeets lists). 25,307 entries were decided by a vote of several languages (308 of them with sound laws applied), 19 are medoids, and 38,203 rest on a single language, where no vote is possible. No form contains a letter outside the alphabet; none contains `ū`.
- Lookup: 7,771,615 rows, no empty form and no form outside the alphabet.
- Site: home page, version list, redirect, standard page and lookups in eight languages were tested in a headless browser; 34 of 34 range requests returned status 206.
- `setup_workdir.py` followed by `teacher.py` reproduces T3 from repository files alone (see the changelog entry of 2026-12-13 for the result).
- The student training script was run end to end from a fresh clone of the public repository before the Kaggle run.

## 10. Continuing with an AI assistant

Give the assistant this repository and say: *"Read `docs/HANDBOOK.md`, `docs/KNOWN_ISSUES.md`, `docs/DECISIONS.md` and `ROADMAP.md`. Run `translator/setup_workdir.py` and `translator/teacher/teacher.py` and confirm that T3 matches the last row of the history table. Then work on the first open item of `KNOWN_ISSUES.md`, measure the effect, and update the documentation in the same commit."* Rules for the assistant are section 2. It must never be given passwords or tokens; work on Kaggle happens in the owner's signed-in browser, and releases, tags and repository settings are done by the owner.
