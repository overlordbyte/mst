# Roadmap

Where Modern Standard Turkic is going, how progress is measured, and what is done. Updated 2026-12-12.

## Goal of stage 2: the translator

A program that takes text in any Turkic language, in any script, without being told the language, and returns the same text in MST. "Google Translate level" here means four measurable things, not general translation between unrelated languages:

| # | Measure | What it checks | Now | Target for v1.0 |
|---|---|---|---:|---:|
| T1 | Rule compliance | share of output words that use only the 34 letters and obey the harmony rules | 100% (lookup v0.1) | 100% |
| T2 | Lexicon consistency | a lexicon word always comes out in its lexicon form | not measured | ≥ 99% |
| T3 | Convergence | the same sentence translated from different languages gives the same MST sentence (mean pairwise chrF, 2,009 FLORES-200 sentences, 10 languages) | 31.65 (teacher v2; lookup v0.1: 29.6; transliteration alone: 23.4) | ≥ 40 |
| T4 | Comprehension | speakers of five different Turkic languages understand MST text without training | not measured | ≥ 80% of test questions |
| T5 | Coverage | every input word gets an output; no language tag needed | lookup only | all 41 language–script varieties |

T3 has a ceiling below 100 because the FLORES translations were made independently and choose different words; the closest pair today is Bashkir–Tatar at 44.2. The target will be revised once the first teacher run shows where the ceiling lies. T4 needs volunteers.

## Why there is a teacher and a student

No text exists in MST, so a neural model has nothing to learn from. The plan therefore has two systems. A rule-based **teacher** analyses each word, takes the stem from the MST lexicon and the suffixes from the MST grammar, and writes MST text. A neural **student** is trained on the teacher's output for the whole corpus and then handles what rules cannot: homonyms in context, unknown words, any script, no language tag.

## Milestones

| | Milestone | Deliverable | Done when | Status |
|---|---|---|---|---|
| M0 | Dictionary v0.1 | lexicon, lookup for 7.77 million word forms, standard v0.1, site | published | **done** |
| M1 | Grammar v0.2 | function words (pronouns, postpositions, conjunctions, numerals), noun and verb morphology, each form chosen by the double-majority vote; a table from Apertium morphological tags to MST suffixes | `standard/v0.2/` published; every tag that covers ≥ 0.1% of running words has an MST form | **draft** in [`translator/`](translator/README.md) |
| M2 | Teacher v1 | analyser-based converter for the languages whose analyser covers ≥ 80% of running words; 300 reviewed test sentences | T1 = 100%, T3 measured and above the v0.1 baseline for every language pair | **v2 draft**: T3 = 31.65 |
| M3 | Synthetic corpus v1 | every sentence of the Turkic Parallel Collection paired with its MST version; multi-way rows share one MST sentence chosen by vote | ≥ 10 million pairs; sample of 500 pairs read | **first pass**: word table for tiers A, B, C, E (1.62 million word forms) |
| M4 | Student v1 | byte-level sequence model trained on Kaggle GPUs; weights under an open licence | T1, T2, T3, T5 measured on held-out FLORES devtest; better than the teacher on unknown words | **v1 trained** (2026-12-13, continued from v0 on teacher v2): agreement with the teacher 95.0 chrF, T3 32.46 against the teacher's 32.31 on the same 400 held-out rows; files in [`translator/student/v1/`](translator/student/v1), the site runs it. v0 (2026-12-12): 93.8 chrF, T3 32.30 / 32.15; files in [`translator/student/v0/`](translator/student/v0) |
| M5 | Translator v1.0 | reviewed with native speakers (T4); translator page on the site running in the browser | all five targets met for the ten largest languages | **experimental page online**: [translator](https://overlordbyte.github.io/mst/translator/) runs student v0 in the browser |
| D1 | Hand-written dictionary | every word of the lexicon as an entry written by hand, with its forms in nine languages and the reason for the choice; most used words first ([`dictionary/ai/`](dictionary/ai/)) | all 65,120 words of the queue decided; then a new lexicon version built from it for the translator | **in progress**: 260 entries, queue ranks 1–153 |

## Findings so far

- **Morphological analysers.** The Apertium finite-state analysers distributed with TurkicNLP load with a pure-Python reader. Share of running words they analyse (8,000 most frequent forms per language): tur 90% · uzb 87% · kaz 93% · aze 43% · tat 96% · kir 90% · uig 98% · bak 89% · tuk 59% · crh 68% · kaa 86% · chv 93% · sah 82% · tyv 93% · kjh 32% · alt 31% · gag 69% · kum 70% · nog 57% · krc 77%. The tag set is shared across languages, so one tag-to-suffix table serves all of them. Azerbaijani, Turkmen, Crimean Tatar, Khakas and Altai need another route or a better analyser.
- **Licences.** NLLB weights are CC BY-NC and are not used. Apertium data is GPL-3.0; it is used as a tool to produce training data and is not shipped in the model.
- **Compute.** Training runs on the project owner's Kaggle account (30 GPU hours a week). The account is phone-verified, so GPUs and internet access work in notebooks.

## Files

- [`translator/eval/convergence.py`](translator/eval/convergence.py): the T3 measurement; baseline in `convergence_v0.1.json`.
- [`translator/eval/coverage.py`](translator/eval/coverage.py): analyser coverage; results in `analyser_coverage.json`.
