# Known issues and backlog

What is wrong or missing today, with evidence and the intended fix. Evidence for the translation items comes mostly from the audit of 2026-12-13 ([`audits/`](audits/2026-12-13-translator-v0.md)). Ordered by how much each item limits the goal (a translator from any Turkic language into MST that speakers of all Turkic languages can read). Update the status when an item is worked on; move finished items to the bottom with the version that fixed them.

Status words: **open**, **in progress**, **blocked** (needs someone other than the developer), **done**.

## A. Things only the owner can do

| # | Item | Status |
|---|---|---|
| A1 | Optional: a GitHub release `tpc-v1.0.0` for people who prefer one download. Tiers D and F are safe on the `data` branch since 2026-12-13, so this no longer blocks anything. | open |
| A2 | Choose a licence for documentation and scripts (the MST forms are CC BY 4.0; data keeps its source licences). There is no `LICENSE` file. | blocked |
| A3 | Find native speakers of at least five Turkic languages for the comprehension test (T4) and for reviewing function words and suffixes. | blocked |
| A4 | Review the voted function words that are most likely to be disputed: `degil` (not `emes`), `sadece`, `idi`, `belen`, `üçün`. The vote is in `FW_SRC` of `translator/teacher/grammar.py`. | partly: reviewed by the hand-written edition (one editor, not native speakers); standard v0.2 has `tegil` and `tek`, keeps `idi`, `belen`, `üçün` (`dictionary/ai/`) |

## B. Translation quality

| # | Problem | Evidence | Intended fix | Status |
|---|---|---|---|---|
| B1 | **Convergence is far from the target.** | T3 = 31.50, target 40. Independent translations choose different words; a word-by-word converter cannot close that gap. | For rows that exist in several languages, choose one shared MST sentence by a vote weighted like the lexicon (languages and speakers), and train the student to produce that sentence from every language. Start with tiers A–C (330,829 human-translated rows with two or more Turkic languages), then add tier D from the `data` branch (B11). First experiment (2026-12-13, decision 23): voting inside aligned columns works but the data is thin (59,059 rows with three or more languages) and gives +0.05 to +0.16 T3 with visible errors, so it is not applied. Next: accept a lexicon variant → primary replacement only when the two words are also seen replacing each other in parallel sentences (the two-language rows give 46,559 such pairs); and resolve homonyms such as `yap` in the lexicon first (C7). | in progress |
| B2 | **The teacher looks at one word at a time.** Ambiguous forms get one analysis regardless of context. | Azerbaijani `ağacı` → `ağaçnı` (read as accusative) in `Qayın ağacı`, where it is possessive; Turkish `başkenti Ankara'dır` → `başkantnı Anqaradır`, `gökyüzünde` → `köküzüñde`. | Score analyses with the neighbouring words (agreement, case government), or let a tagger choose. Teacher v2 prefers the possessive reading for Oghuz `-(s)I`; that fixes `başkenti`, `şehri` but turns a real accusative into a possessive (`Kitabı okuyorum` → `Kitabı oquymın`, was `Kitapnı`). | open |
| B3 | **About a quarter of running words still come from the v0.1 lookup**, whose forms for unanalysed words are guesses of the neural normaliser. | Word table: 24.6% `fallback`. Wrong example: Uzbek `ikkita` → `ikide` (the counting suffix `-ta` was taken for a locative). | Add MST rules for the missing suffixes and clitics, starting with the Uzbek numeral classifier `-ta`; then B4, B5. Teacher v2: `ikkita` → `iki`; fallback share 23.8%. | in progress |
| B4 | **Tags without an MST suffix.** | 2.6% of running words; most frequent: clitics, `prc_irre`, `unk`, `gpr_impf`, `ger_abst`, `ger_pres`, `gpr_aor`, `ger1`, `barb`, `ger2`, `prc`, `ger_aor`, `gpr_fut2`, `advl`. Counts are in `translator/eval/convergence_teacher_v1.json`. | Vote a suffix for each, map it in `gen()` of `teacher.py`. | partly: 22 more suffixes voted in standard v0.2, section 5.1 (possessive, past person, negative, voice, derivation); the remaining tags of the list still have no mapping |
| B5 | **Weak analysers.** | Share of running words analysed: Azerbaijani 43%, Turkmen 59%, Crimean Tatar 68%, Nogai 57%, Khakas 32%, Altai 31% (others 69–98%). Result: Azerbaijani `məktəbə` → `mektepe` (expected `mektepke`), `Sənin adın nədir?` → `Senin atnıñ nədir?`; Gagauz `şkolaya` unchanged. | Use the analyser of the closest language as a second try (Turkish for Azerbaijani and Gagauz), or train a neural analyser on the strong ones. | open |
| B6 | **Lexical transfer is tiny.** | 542 words. A looser table raised T3 to 32.01 but replaced words wrongly (Tatar `da` → `sonran`, Uyghur `bar` → `get`, Kyrgyz `ar` → `nan`). | Transfer only with context, which is what B1 teaches the student. | open |
| B12 | **Turkish `-iyor` forms and several compound loans come out wrong.** | `gidiyorum` → `ketedimin`, `yaşıyorum` → `yaşıarum`, `okuyorum` → `oquydımın`; `Annem` stays `Annem`; Kazakh `кітапханаға` → `kitüpxanağa`; Turkmen `gowy` → `qovu`. | Tag mapping for the Turkish progressive; check loans with `-xana`; transfer for `gowy`. `-iyor` forms are fixed in teacher v2 (`gidiyorum` → `ketemin`); the loans and `Annem` are open. | in progress |
| B7 | **Apostrophe variants.** The tables write Uzbek `gʻ`, `oʻ` with U+02BB; people type `'` or `’`. Those spellings are not found in the word table, and the student has rarely seen them. | `oyogʻim` is in the table, `oyog'im` is not. | Input is normalised since student v0 (`normalise()` in `model.py`, same rule in the page): with a plain apostrophe `O'zbekiston bog'lari juda go'zal` gave `Özbekiston boğlari yuda közel`, normalised it gives `Özbekistan bağları çoq közel`. Still to do: the same normalisation and noise in training. | in progress |
| B8 | **The student copies the teacher.** It cannot be better than the teacher's text except on unseen words. Trained on 1.19 million sentences of tiers A, B, C, E only. | `translator/student/train.py` | B1; B11. | open |
| B9 | **Names, brands and abbreviations** are converted like ordinary words, and capitals inside a word are lost. | `Python` → `Pithon`; `GitHub'dan` → `Githubdan`; `eBay` → `ebay`, `ebey`, `ebaı`; `Абай Құнанбайұлы` → `Habay Qunanbayul`; `TBMM'de` → `Tbmmde`; `Кыргызстандын` → `Qırğızıstannıñ`; `Aşgabat` → `Aşqabad`. | Keep the capital pattern of the source; a list of country and city names; leave Latin-script foreign words unchanged. | open |
| B10 | **Unseen words are only respelled.** A word the model has never seen keeps its own root even if MST prefers another word for that meaning. | By design of a character model. | B1. | open |
| B11 | **Tiers D and F are not used for training.** The teacher word table covers only the 1,620,624 word forms of tiers A, B, C, E; D and F hold most of the 7,771,615 word forms and most of the text of the small languages. | `translator/teacher/build_words.py` filters tiers `ABCE`; `train.py` reads sentences from `main` only. | Run the analysers and `build_words.py` over D and F, store the larger word table on the `data` branch, let `train.py` fetch that branch. | open |
| B13 | **Pronoun forms are irregular and come out in several ways.** | Kazakh `Сенің` → `Senniñ`, Turkmen `Seniň` → `Senniñ`, Bashkir `Һинең` → `Siniñ`, Tatar `Синең` → `Senin`; only `meniñ` is in the lexicon. | A full paradigm table for `men, sen, o, biz, siz, olar` in every case, voted like the function words. | done (teacher v2, student v1) |
| B14 | **The same language in two scripts gives different results.** | Uzbek Latin `maktabga` → `mektepke`, Cyrillic `мактабга` → `maqtabğa`. | Convert Uzbek Cyrillic (and other double-script languages) to the main script before the teacher, so both share one table. | done for Uzbek (teacher v2, student v1); other double-script languages open |
| B18 | **MST text is not stable.** Text that is already MST changes when translated again. | `Kitap — bilim bulağı.` → `Kitap — bilim bolağı.` | Add MST → MST pairs to the training data. Student v1 trains with 6% MST copies. Student v1 was trained with 6% MST copies; `Kitap — bilim bulağı.` still comes back as `…bolağı.`, so that is not enough. | open |
| B19 | **Ordinary words come out wrong in places.** | Kyrgyz `«Китеп»` → `«Ketip»`; Kazakh `оқиды` → `oqruydı`; Turkish `yasa` → `yasqa`; Uzbek `nishonlanadi` → `nişanlaydı` (passive lost); `boʻlib` → `bolıb` while `borib` → `barıp`. | Trace each to its source in the word table (recipe in the handbook); longer training with noise for the model's own slips. | open |
| B20 | **Small and distant languages are handled poorly.** | Chuvash `Эпӗ паян шкула кайрӑм.` → `Min bayan şkulğa ketkenmin.`; Tuvan `школаже` → `şkolace`; Kumyk `школагъа` → `şqolağa`. | Language-specific suffix rules; Chuvash needs its own sound correspondences. | open |
| B21 | **Kyrgyz third-person present keeps its own ending.** | `элестетет` → `elestetet`, `эсептелет` → `eseptelet`. | Map the Kyrgyz `-t` ending to the MST ending in `gen()`. | done (teacher v2, student v1) |
| B22 | **Text that is not Turkic is respelled.** | English `how` → `hov`, Russian `как дела` → `qak dela`. | Detect non-Turkic sentences and leave them unchanged. | open |
| B23 | **A bare word is ambiguous between languages.** With no language tag the model guesses which language a single word is in. | Tatar `күз` 'eye' → `küz` (the Kazakh word for 'autumn'); Kyrgyz `суу` → `susı`, `тоо` → `tavo`; Kazakh `бас` → `bas`. The teacher has `köz`, `su`, `tağ`, `baş`, and in a sentence the model is right. | An optional language choice in the page ("detect" stays the default) and a language token that is present in half of the training examples. | open |
| B24 | **Suffixes the teacher leaves alone.** | Kyrgyz `кызыктуу` → `qızıqluu` (MST `-lı`); Kazakh `жатырсың` → `jatırsın` (stem keeps `j`); Kipchak verbal noun `келу`, `келүү`, `килү` → `kelme` while `gelmek`, `kelmoq` → `kelmek`. | Map the Kyrgyz and Kazakh adjective suffix, normalise auxiliary stems, decide one citation form for verbs. | open |
| B25 | **Question words of direction are not levelled.** | 'Where to': `Nereye`, `Hara` → `Qara` (wrong), `Qayerga`, `Qayda`, `Qaya` stay five different words. | Add the directional and ablative question words to the function-word vote. | done in grammar v0.2: `qayda`, `qayğa`, `qaydan` (standard v0.2, section 5.3); the translator learns them with its next student |

## C. Standard and dictionary

| # | Problem | Evidence | Intended fix | Status |
|---|---|---|---|---|
| C1 | Grammar v0.2 is a draft inside the translator folder, not a published standard. | No `standard/v0.2/`. | Publish when B3–B4 are settled and A4 is reviewed. | done: standard v0.2 (2026-12-15), section 5 |
| C2 | 41.6% of running words in the lookup are neural guesses (classes C and D). | Normaliser accuracy on unseen roots 55.9%. | Larger cognate evidence; the teacher's analysed forms replace guesses in dictionary v0.2. | partly: in dictionary v0.2 the teacher's analyses replace model guesses of classes C and D (step 8c, `teacher_lookup.py`); words without an analysis remain guesses |
| C3 | Speaker numbers are those of the Öztürk program and are old. | `SPK` in `engine.py`. | Replace with dated, sourced figures; rerun the vote; report which forms change. | done: Ethnologue 2019 figures via Wikipedia (standard v0.2, F1); both columns in `MST_languages_weights.csv`; changed forms counted in section 8 |
| C4 | Arabic-script input is approximate: short vowels are not written. | Lookup class E; Uyghur is fully vowelled and unaffected. | Vowel restoration by the model with context. | open |
| C5 | Uzbek and Uyghur vowels do not map one-to-one to common Turkic vowels (`o`/`a`, `i`/`ı`). | Soft votes (`ALT`) in `engine.py`. | Keep soft votes; check loanwords, where `o` should stay `o`. | done: rule F8a of standard v0.2 (loanwords vote with their letters as written) |
| C6 | T2 (a lexicon word always comes out in its lexicon form) is not measured. | | Add the check to `train.py` evaluation and to the teacher. | open |
| C7 | **One MST spelling for two different words.** The vote can give the same form to words of different branches. | `yap` is 'do' in Oghuz and 'close' in Kipchak; replacing Turkish `kapat` by the majority word for 'close' produces `yap`. | Find such pairs in the lexicon (same MST form, glosses without a common word, different branches) and decide each one; until then no automatic replacement onto such a form. | partly: rule E2 marks candidates in the column `homonym` of dictionary v0.2; deciding them is left to the hand-written edition |
| C8 | **Blended forms for inflected words and phrases in the lexicon.** Concept rows that hold an inflected word or a phrase were voted letter by letter across different grammatical forms. The teacher uses lexicon entries before it analyses a word, so these win. | `Білмеймін`, `Bilmiyorum`, `Bilmirəm` → `bilmiyrim`; Kazakh `ертең` → `er`; `қызықты` → `qızıqtlı`. | In the teacher: analyse first when an analysis exists and the lexicon entry is a `variant` or comes from a phrase row. In dictionary v0.2: vote stems and suffixes separately. | partly: dictionary v0.2 has F7a (no blends), F11 (phrases not voted) and stricter evidence pairs; the teacher still uses lexicon entries before analysis |

## D. Evaluation

| # | Problem | Intended fix | Status |
|---|---|---|---|
| D1 | Only ten languages and one text type (FLORES-200: news and encyclopedia) are evaluated. The other 31 language–script columns have no score. | Per-language agreement on NTREX and Tatoeba; a small set of everyday sentences. | open |
| D2 | No human judgement at all (T4). | A3. | blocked |
| D3 | The ceiling of T3 is unknown, so the target of 40 is provisional. | Estimate it from the closest pairs and from B1 on training rows. | open |
| D4 | No automatic tests for the dictionary pipeline. A change in `translit.py` or `engine.py` can silently change forms. For the translator there is a regression set: `translator/eval/audit.py` with 82 inputs. | A test file with fixed inputs and expected outputs for the dictionary; grow the translator set and mark the outputs that are known to be right. | open |

## E. Engineering

| # | Problem | Intended fix | Status |
|---|---|---|---|
| E1 | The published site is about 385 MB of the 1 GB that GitHub Pages allows; every dictionary version adds about 210 MB of lookup files. | Keep the lookup of the latest version only on the site; older versions as release assets. | open |
| E2 | Continuing training from an earlier model is not implemented; every run starts from zero. | `--init` option in `train.py`; attach the earlier notebook output as input. | done (`--init`) |
| E3 | The browser model is 8-bit; one of 67 test sentences and one of 40 audit sentences differ from the full model (`Сенин атың ким?` → `Senini` in the browser, `Senin` with full precision). Runs on one thread because GitHub Pages cannot send the headers that browser threads need. | Compare 8-bit and full on a larger sample; try WebGPU. From v1 the export is signed per-channel 8-bit: all 82 audit inputs identical to the full model. | open |
| E4 | Two GPUs are used through `DataParallel`, which is inefficient. | Distributed training or one GPU with larger batches. | open |
| E5 | The dictionary pipeline needs word lists (`mst_out/vocab`) that are not in the repository. | They are rebuilt by `vocab.py` and `apply_translit.py`; document timing after the next rebuild. | open |

## Done

| # | Item | Fixed in |
|---|---|---|
| | **English and Russian columns took part in the vote** of v0.1 (Russian loans such as *gruzovik* won as words of their own) | rule F10, dictionary v0.2 (2026-12-15) |
| | Russian loans in Uzbek lost their o through the soft vote (*dorojka* → *daracka*) | rule F8a, dictionary v0.2 |
| | Sentences in the concept tables were voted letter by letter (*I don't know* → *bilmiyrim*) | rule F11, dictionary v0.2 |
| | Words that occur only in held-out sentences leaked into training as one-word examples | commit `6fa4dba` |
| | No browser translator | `translator/index.html`, `export_onnx.py` (2026-12-13) |
| | Tiers D and F existed only outside the repository | `data` branch, `tpc-v1.0.0/` (2026-12-13) |
| | Teacher scripts could not run from the repository alone | `translator/setup_workdir.py`, `translator/data/gold/`, `translator/data/an/` (2026-12-13) |
