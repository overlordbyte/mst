# Changelog

All dates are commit dates. Dataset changes are also listed in [`datasets/turkic-parallel-collection/CHANGELOG.md`](datasets/turkic-parallel-collection/CHANGELOG.md).

## 2026-12-15
- **MST Standard and Dictionary v0.2** (`standard/v0.2/`, `dictionary/v0.2/`; `latest/` points to it). Changes against v0.1 (section 11 of the standard): speaker weights from Ethnologue 2019 instead of the Öztürk program (F1); only Turkic languages vote, the English and Russian columns of the source tables had voted in v0.1 (F10); blends that no language has are replaced by the best attested form (F7a, 317 entries); Uzbek loanwords keep their o (F8a); sentence rows are kept as phrases and not voted (F11, 88 rows); stricter evidence pairs; the decisions of the hand-written edition are applied (rule E1, `dictionary/ai/decisions.tsv`); candidate homonyms marked in the column `homonym` (rule E2, 534 forms). 1,585 of 25,730 primary words and stems changed. New section 5, grammar: 51 voted suffixes, the pronoun paradigm and the function words, with `tegil`, `tek`, `soñra`, `üçün`, `burun`, `qayğa`, `qaydan` decided by the hand-written edition. The lookup takes the translator teacher's analyses before model guesses (step 8c): model-only forms fell from 23.3% to 18.9% of running words.
- Grammar (`translator/teacher/grammar.py`) is the source of section 5; the teacher writes ordinals with `-InçI`.
- Wikibase: records of v0.2 for mstdict.wikibase.cloud (`dictionary/v0.2/wikibase/`: 44,047 MST lexemes and 112,792 words of 42 Turkic languages linked to them) and an importer that runs in the browser of the signed-in owner (`dictionary/wikibase/browser_import.js`).
- Main Page of mstdict.wikibase.cloud: the community and YouTube links were removed at the owner's request.

## 2026-12-13
- **Hand-written dictionary** (`dictionary/ai/`): an encyclopedia-style edition written entry by entry, not generated. Part 1: guide and 125 core words with A. Part 2: the work now follows how often a word is used (`queue.tsv`, 65,120 words ranked from the corpus of nine languages; `done.tsv`; `tools/next.py`, `tools/check.py`), 135 more entries for queue ranks 1–153, one file per letter (`01-A.md` … `34-Z.md`). 260 entries in all. Eight entries decide differently from the generated dictionary (`açqıç`, `aşçı`, `ald`, `azay-`, `tegil`, `de-`, `xalq`, `işle-`); the reasons are in the entries and in the guide.
- Check by hand of student v1 on the live page (145 inputs): `docs/audits/2026-12-13-translator-v1-manual-check.md`; new backlog items B23–B25 and C8. A single word from a script without capitals is no longer capitalised.
- **Wikibase import prepared** (`dictionary/wikibase/`): the lexicon as 45,882 lexemes with 57,555 senses for <https://mstdict.wikibase.cloud/>, and a script that the wiki's owner runs with a bot password. Not yet run.
- **Student v1 published**: `translator/student/v1/`; the translator page now runs v1. Audit against v0: 22 of 82 outputs changed, mostly fixes (`docs/audits/2026-12-13-translator-v1.md`). The browser export uses signed per-channel 8-bit weights.
- Experiment: word replacements mined from multi-way rows (`translator/teacher/mine_transfer.py`, `translator/data/transfer_mined.json`); not applied, see decision 23. The word table has a new column `stem`.
- **Student v1 trained** on Kaggle (notebook version 381950642; continued from v0 for two hours on the teacher v2 word table): agreement with the teacher 94.99 chrF (v0 93.82), identical sentences 39.9% (31.6%), T3 32.46 (teacher 32.31). Weights not yet copied into the repository.
- **Teacher v2** (T3 31.65): pronoun case paradigm, next-analysis retry, Turkish person clitics, Uzbek counting suffix and Cyrillic, converbs. Word table rebuilt. `train.py` can continue from an earlier model (`--init`) and adds MST → MST copies so that MST text stays unchanged.
- **Translator audit**: 82 inputs through the page, findings in `docs/audits/`, regression script `translator/eval/audit.py`. Page fixed: theme colours (dark mode was unreadable), copy and clear, translation while typing, language labels. Input handling fixed: links, e-mail addresses and emoji are kept, Arabic punctuation and capitals, sentence splitting. Eleven translation defects recorded in `docs/KNOWN_ISSUES.md` (B13–B22 and more evidence for B2, B5, B9, B12).
- **Student v0 trained and published**: `translator/student/v0/`. Agreement with the teacher 93.82 chrF, T3 32.30 (teacher 32.15 on the same rows).
- **Translator page** on the site (`translator/index.html`): the model runs in the browser (ONNX Runtime Web, 8-bit weights, 27 MB).
- **Tiers D and F of the dataset are in the repository**, on the `data` branch (`tpc-v1.0.0/`): 36 Parquet parts, 12,946,590 rows, with a manifest of checksums; also the two Excel workbooks.
- Documentation for maintainers: [`docs/HANDBOOK.md`](docs/HANDBOOK.md), [`docs/KNOWN_ISSUES.md`](docs/KNOWN_ISSUES.md), [`docs/DECISIONS.md`](docs/DECISIONS.md).
- The teacher can be rebuilt from the repository alone: `translator/setup_workdir.py`, `translator/data/gold/`, `translator/data/an/`. Checked: `teacher.py` in a rebuilt working directory gives T3 = 31.5 with 542 transfer entries, the same as the original run.
- Command-line translator `translator/student/translate.py`.

## 2026-12-12
- **Translator stage started.** Roadmap with five measures (T1–T5) and baselines: transliteration 23.4, dictionary v0.1 lookup 29.58.
- Grammar v0.2 draft: 38 function-word concepts and 29 suffixes chosen by vote.
- Teacher v0 (T3 = 31.29) and teacher v1 (T3 = 31.50): more tag mappings, neural stem fallback, strict lexical transfer.
- Teacher word table for 1,620,624 word forms (`translator/data/words/`).
- Student v0: character-level Transformer, training script, first run on Kaggle (two T4 GPUs, three hours).
- **MST Standard v0.1 and Dictionary v0.1** with the versioned site: 63,529 lexicon entries, lookup for 7,771,615 word forms in 41 language–script columns.
- **Turkic Parallel Collection v1.0.0**: 13,483,599 rows, 30 languages, 41 columns; tiers A, B, C, E in the repository.
