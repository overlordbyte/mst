# Known issues and backlog

What is wrong or missing today, with evidence and the intended fix. Ordered by how much each item limits the goal (a translator from any Turkic language into MST that speakers of all Turkic languages can read). Update the status when an item is worked on; move finished items to the bottom with the version that fixed them.

Status words: **open**, **in progress**, **blocked** (needs someone other than the developer), **done**.

## A. Things only the owner can do

| # | Item | Status |
|---|---|---|
| A1 | Optional: a GitHub release `tpc-v1.0.0` for people who prefer one download. Tiers D and F are safe on the `data` branch since 2026-12-13, so this no longer blocks anything. | open |
| A2 | Choose a licence for documentation and scripts (the MST forms are CC BY 4.0; data keeps its source licences). There is no `LICENSE` file. | blocked |
| A3 | Find native speakers of at least five Turkic languages for the comprehension test (T4) and for reviewing function words and suffixes. | blocked |
| A4 | Review the voted function words that are most likely to be disputed: `degil` (not `emes`), `sadece`, `idi`, `belen`, `üçün`. The vote is in `FW_SRC` of `translator/teacher/grammar.py`. | blocked |

## B. Translation quality

| # | Problem | Evidence | Intended fix | Status |
|---|---|---|---|---|
| B1 | **Convergence is far from the target.** | T3 = 31.50, target 40. Independent translations choose different words; a word-by-word converter cannot close that gap. | For rows that exist in several languages, choose one shared MST sentence by a vote weighted like the lexicon (languages and speakers), and train the student to produce that sentence from every language. Start with tiers A–C (330,829 human-translated rows with two or more Turkic languages), then add tier D from the `data` branch (B11). | open |
| B2 | **The teacher looks at one word at a time.** Ambiguous forms get one analysis regardless of context. | Azerbaijani `ağacı` → `ağaçnı` (read as accusative) in `Qayın ağacı`, where it is possessive. | Score analyses with the neighbouring words (agreement, case government), or let a tagger choose. | open |
| B3 | **About a quarter of running words still come from the v0.1 lookup**, whose forms for unanalysed words are guesses of the neural normaliser. | Word table: 24.6% `fallback`. Wrong example: Uzbek `ikkita` → `ikide` (the counting suffix `-ta` was taken for a locative). | Add MST rules for the missing suffixes and clitics, starting with the Uzbek numeral classifier `-ta`; then B4, B5. | open |
| B4 | **Tags without an MST suffix.** | 2.6% of running words; most frequent: clitics, `prc_irre`, `unk`, `gpr_impf`, `ger_abst`, `ger_pres`, `gpr_aor`, `ger1`, `barb`, `ger2`, `prc`, `ger_aor`, `gpr_fut2`, `advl`. Counts are in `translator/eval/convergence_teacher_v1.json`. | Vote a suffix for each, map it in `gen()` of `teacher.py`. | open |
| B5 | **Weak analysers.** | Share of running words analysed: Azerbaijani 43%, Turkmen 59%, Crimean Tatar 68%, Nogai 57%, Khakas 32%, Altai 31% (others 69–98%). | Use the analyser of the closest language as a second try (Turkish for Azerbaijani and Gagauz), or train a neural analyser on the strong ones. | open |
| B6 | **Lexical transfer is tiny.** | 542 words. A looser table raised T3 to 32.01 but replaced words wrongly (Tatar `da` → `sonran`, Uyghur `bar` → `get`, Kyrgyz `ar` → `nan`). | Transfer only with context, which is what B1 teaches the student. | open |
| B12 | **Turkish `-iyor` forms and several compound loans come out wrong.** | `gidiyorum` → `ketedimin`, `yaşıyorum` → `yaşıarum`; Kazakh `кітапханаға` → `kitüpxanağa`; Turkmen `gowy` → `qovu`. | Tag mapping for the Turkish progressive; check loans with `-xana`; transfer for `gowy`. | open |
| B7 | **Apostrophe variants.** The tables write Uzbek `gʻ`, `oʻ` with U+02BB; people type `'` or `’`. Those spellings are not found in the word table, and the student has rarely seen them. | `oyogʻim` is in the table, `oyog'im` is not. | Input is normalised since student v0 (`normalise()` in `model.py`, same rule in the page): with a plain apostrophe `Mening ikkita paypog'im bor` gave `paypogim bor`, normalised it gives `paypağım bar`. Still to do: the same normalisation and noise in training. | in progress |
| B8 | **The student copies the teacher.** It cannot be better than the teacher's text except on unseen words. Trained on 1.19 million sentences of tiers A, B, C, E only. | `translator/student/train.py` | B1; B11. | open |
| B9 | **Names, numbers with suffixes, abbreviations and Russian words inside Cyrillic text** are converted like ordinary words. | Not measured. | Measure on a sample; protect names and foreign words. | open |
| B10 | **Unseen words are only respelled.** A word the model has never seen keeps its own root even if MST prefers another word for that meaning. | By design of a character model. | B1. | open |
| B11 | **Tiers D and F are not used for training.** The teacher word table covers only the 1,620,624 word forms of tiers A, B, C, E; D and F hold most of the 7,771,615 word forms and most of the text of the small languages. | `translator/teacher/build_words.py` filters tiers `ABCE`; `train.py` reads sentences from `main` only. | Run the analysers and `build_words.py` over D and F, store the larger word table on the `data` branch, let `train.py` fetch that branch. | open |

## C. Standard and dictionary

| # | Problem | Evidence | Intended fix | Status |
|---|---|---|---|---|
| C1 | Grammar v0.2 is a draft inside the translator folder, not a published standard. | No `standard/v0.2/`. | Publish when B3–B4 are settled and A4 is reviewed. | open |
| C2 | 41.6% of running words in the lookup are neural guesses (classes C and D). | Normaliser accuracy on unseen roots 55.9%. | Larger cognate evidence; the teacher's analysed forms replace guesses in dictionary v0.2. | open |
| C3 | Speaker numbers are those of the Öztürk program and are old. | `SPK` in `engine.py`. | Replace with dated, sourced figures; rerun the vote; report which forms change. | open |
| C4 | Arabic-script input is approximate: short vowels are not written. | Lookup class E; Uyghur is fully vowelled and unaffected. | Vowel restoration by the model with context. | open |
| C5 | Uzbek and Uyghur vowels do not map one-to-one to common Turkic vowels (`o`/`a`, `i`/`ı`). | Soft votes (`ALT`) in `engine.py`. | Keep soft votes; check loanwords, where `o` should stay `o`. | open |
| C6 | T2 (a lexicon word always comes out in its lexicon form) is not measured. | | Add the check to `train.py` evaluation and to the teacher. | open |

## D. Evaluation

| # | Problem | Intended fix | Status |
|---|---|---|---|
| D1 | Only ten languages and one text type (FLORES-200: news and encyclopedia) are evaluated. The other 31 language–script columns have no score. | Per-language agreement on NTREX and Tatoeba; a small set of everyday sentences. | open |
| D2 | No human judgement at all (T4). | A3. | blocked |
| D3 | The ceiling of T3 is unknown, so the target of 40 is provisional. | Estimate it from the closest pairs and from B1 on training rows. | open |
| D4 | No automatic tests. A change in `translit.py` or `engine.py` can silently change forms. | A test file with fixed inputs and expected outputs; run before every release. | open |

## E. Engineering

| # | Problem | Intended fix | Status |
|---|---|---|---|
| E1 | The published site is about 385 MB of the 1 GB that GitHub Pages allows; every dictionary version adds about 210 MB of lookup files. | Keep the lookup of the latest version only on the site; older versions as release assets. | open |
| E2 | Continuing training from an earlier model is not implemented; every run starts from zero. | `--init` option in `train.py`; attach the earlier notebook output as input. | open |
| E3 | The browser model is 8-bit; one of 67 test sentences differs from the full model by a letter. Runs on one thread because GitHub Pages cannot send the headers that browser threads need. | Compare 8-bit and full on a larger sample; try WebGPU. | open |
| E4 | Two GPUs are used through `DataParallel`, which is inefficient. | Distributed training or one GPU with larger batches. | open |
| E5 | The dictionary pipeline needs word lists (`mst_out/vocab`) that are not in the repository. | They are rebuilt by `vocab.py` and `apply_translit.py`; document timing after the next rebuild. | open |

## Done

| # | Item | Fixed in |
|---|---|---|
| | Words that occur only in held-out sentences leaked into training as one-word examples | commit `6fa4dba` |
| | No browser translator | `translator/index.html`, `export_onnx.py` (2026-12-13) |
| | Tiers D and F existed only outside the repository | `data` branch, `tpc-v1.0.0/` (2026-12-13) |
| | Teacher scripts could not run from the repository alone | `translator/setup_workdir.py`, `translator/data/gold/`, `translator/data/an/` (2026-12-13) |
