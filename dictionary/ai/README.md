# MST Dictionary, hand-written edition

A dictionary of Modern Standard Turkic written entry by entry by an AI assistant (Claude), not produced by the pipeline. The generated dictionary in [`../v0.1/`](../v0.1/) answers "what does the vote give for every word of the data?"; this edition answers "which word should a careful editor put into the standard, and why?". Every entry is a decision with its reasons.

**Status.** In progress: 260 entries in 23 letter files, written in two parts. The words are taken in the order of how often they are used (see [How the work goes on](#how-the-work-goes-on)). Nothing here has been checked by native speakers. The forms of the individual languages are written from the author's knowledge of these languages and can contain mistakes; corrections are welcome.

## The one rule that decides

**A word must be understood by speakers of all Turkic languages.** When the languages disagree, the headword is chosen in this order:

1. **A word that lives in every branch** (Oghuz, Karluk, Kipchak): `su`, `taş`, `ayaq`, `adam`. Most core vocabulary is of this kind, and only its shape has to be chosen.
2. **A word that is transparent to everyone**, even if only some languages use it, because it is built from parts everyone knows: `aşçı` "cook" (`aş` + `-çı`), `açqıç` "key" (`aç-` + `-qıç`).
3. **The double majority** of the MST standard: the word with the larger sum of the share of languages and the share of speakers. Used when no word is common and none is transparent: `arzan` "cheap" against `ucuz`, `köp` "many" against `çoq`.
4. **An international word**, when every language has replaced it by a different word of its own: `adres`.

The other words are not thrown away. A word used by a whole region is an entry of its own with a reference to the main word (`aral` → `ada`, `ev` → `öy`, `emes` → `tegil`), so that nobody's word is missing and the dictionary can be read from either side. A regional word is marked "not recommended" only when it would be misread: `alt` "under" next to `ald` "front", `el` "hand" next to `el` "people".

## The shape of a word

The shape follows the MST standard v0.1 ([`../../standard/v0.1/`](../../standard/v0.1/)):

- Only the 34 letters of the Common Turkic Alphabet: `a b c ç d e ə f g ğ h x ı i j k q l m n ñ o ö p r s ş t u ū ü v y z`.
- Inherited words: Proto-Turkic `*č` is `ç`, `*š` is `ş`, `*ŋ` is `ñ`, `*d` after a vowel is `y` (`ayaq`). Words begin with `t`, `k`/`q`, `b` where only Oghuz has `d`, `g`, `v` (`til`, `kel-`, `bar`); where nearly all languages agree with Oghuz, their sound stays (`de-`).
- `q` and `ğ` stand with back vowels, `k` and `g` with front vowels.
- A word ends in a voiceless consonant: `kitap`, `azat`, `azap`. The one exception so far, `ald`, is explained in its entry.
- Loanwords from Arabic and Persian take the whole shape that the double majority of languages and speakers has (`adalet`, `adet`, `amel`, `amanat`); they are not rebuilt for vowel harmony, and a shape is never blended from two languages. Arabic `خ` is `x`, `ح` and `ه` are `h` (`axır`, `ahmaq`); initial `ع` is not written (`aqıl`, `adil`).
- `e` or `ə`: as in the main entry of the generated dictionary, which counted the vote sound by sound over thirty languages (`hər`, `şehər`, `xabər`, but `kerek`, `eger`).
- Grammar words (pronouns and their cases, the forms of "to be", particles) have the shape of standard v0.2, section 5 ([`../../standard/v0.2/`](../../standard/v0.2/)): `o`, `onıñ`, `idi`, `belen`. The one departure, `tegil`, is explained in its entry.

## How an entry is built

> **ağız** *n.* — mouth; opening, entrance. *uz:* ogʻiz.\
> tr ağız · az ağız · tk agyz · uz ogʻiz · ug éghiz · kk ауыз · ky ооз · tt авыз · ba ауыҙ. PT \*agïz.\
> *Reach:* all.

1. **Headword** in MST, part of speech, meaning in English, meaning in Uzbek. Verbs are given as stems with a hyphen (`al-`).
2. **The word in nine languages**, each in its own current spelling: Turkish (tr), Azerbaijani (az), Turkmen (tk), Uzbek (uz), Uyghur (ug, in Latin transcription), Kazakh (kk), Kyrgyz (ky), Tatar (tt), Bashkir (ba). After a semicolon come the languages that use a different word, with that word. Then the origin: Proto-Turkic (PT) where it is well established, or the source language of a loan.
3. **Reach**: who understands the word. *All* means that the word, or its obvious cognate, is in use in Oghuz, Karluk and Kipchak.
4. **Form** and **Decision**, only where there was something to decide: why this shape, why this word and not the other.

An arrow (→) points to another entry. Some arrows point to entries that are not written yet; `tools/check.py` lists them.

## Order and files

One file per letter, named by the place of the letter in the alphabet: [`01-A.md`](01-A.md), [`02-B.md`](02-B.md), … `34-Z.md`. `13-I.md` holds the words with `ı`, `14-İ.md` those with `i`. A file appears when its letter gets its first entry.

Inside a file the entries stand in the order of the alphabet given above, letter by letter (`aç` after `ac`, `ağ` after `ad`, `ax` after `ah`, `aq` after `ai`, `añ` after `an`, `aş` after `as`). A verb stands after the noun of the same spelling (`aç`, `aç-`); words that are spelled alike and are different words are numbered (`at` (1) "horse", `at` (2) "name").

## How the work goes on

The aim is every word of the generated dictionary and more: 41,373 spellings in the lexicon, 65,120 words in the queue. They are written in parts of about 130 entries, the most used words first, and each part goes into the letter files. Whoever continues (a person or an AI assistant in a new session) needs only this folder.

| File | What it is |
|---|---|
| [`queue.tsv`](queue.tsv) | All words to decide, most used first. `per_million` is the mean share, per million words, in the corpus of the nine languages; `n9` is in how many of the nine the word occurs; `most_frequent_forms` shows the commonest spelling in each language as a hint to the meaning. Built once from the word table of the translator (`translator/data/words/`) and the lookup table (`dictionary/v0.1/lookup/`); words of the lexicon that the corpus does not have stand at the end. The stems in it are those of the generated dictionary, so some are wrong, inflected or not words at all. |
| [`done.tsv`](done.tsv) | One row per queue word that has been decided: `entry` (it has an entry), `form` (an inflected form, covered by the entry named), `variant` (another spelling of the entry named), `skip` (not a word), `later` (put off, with the reason). |
| [`decisions.tsv`](decisions.tsv) | The decisions of this edition that differ from the vote, applied to the generated lexicon by `dictionary/scripts/build_gold.py` (rule E1 of standard v0.2). |
| [`tools/next.py`](tools/next.py) | Prints the next queue words that have no row in `done.tsv`. |
| [`tools/merge.py`](tools/merge.py) | Files entries that were written by hand in one part file into the letter files at their place in the alphabet, and adds their rows to `done.tsv`. It moves text; it does not write or change an entry. |
| [`tools/check.py`](tools/check.py) | Checks letters, order, the three-line shape, arrows and `done.tsv`, and prints the count per letter. |

One part, step by step:

1. `python3 dictionary/ai/tools/next.py 170` shows the next words.
2. For each word: look up what the generated dictionary has for the meaning (`dictionary/v0.1/MST_lexicon.parquet`), decide the headword by the rule above, and **write the entry by hand** into its letter file at its place in the alphabet. The scripts list and check; no script writes or fills an entry.
3. Add a row to `done.tsv` for every queue word looked at, also for those that get no entry.
   When an entry decides otherwise than the generated lexicon (another primary word for a meaning, or another spelling), add a row to [`decisions.tsv`](decisions.tsv): `primary` with the English gloss of the lexicon and the chosen word, or `spell` with the old and the new form, and the reason. The next dictionary build applies it.
4. `python3 dictionary/ai/tools/check.py` must end with `OK`. Update the two tables below and `CHANGELOG.md`, commit, push.

An entry is written only when its forms are known with confidence. A form the author is not sure of is left out; a word whose decision needs more thought gets the status `later`.

## This edition and the generated dictionary

The generated dictionary v0.1 is used as a work of reference: before an entry is written, its vote for that meaning is looked up. In most entries the two agree. Where this edition decides otherwise, the entry says so and gives the reason:

| Meaning | Here | Generated v0.1 | Why |
|---|---|---|---|
| key | `açqıç` | `açar` | four of the nine languages have it, two more have it as "opener" |
| cook | `aşçı` | `aşpaz` | built from `aş` and `-çı`, which everyone knows |
| front | `ald` | `ön` | six of the nine languages |
| to decrease | `azay-` | `azal-` | six of the nine languages |
| is not | `tegil` | `degil` | `t` by the sound law of the standard; the lexicon itself has the root as `tegil` |
| to say | `de-` | `te` (root) | eight of the nine languages have d |
| people | `xalq` | `xalıq` | six of the nine languages have no vowel between l and q |
| to work | `işle-` | `işlə` | the regular suffix `-le` |

Since dictionary v0.2 these decisions are applied to the generated lexicon: they are listed with their reasons in [`decisions.tsv`](decisions.tsv) (rule E1 of standard v0.2). The translator on the site (student v1) was trained before; it learns them with its next version.

## Progress

| Part | Date | Entries | What |
|---|---|---:|---|
| 1 | 2026-12-13 | 125 | sample: core words with A |
| 2 | 2026-12-13 | 135 | queue ranks 1–153: the most used words of all letters |

| Letter | Entries | | Letter | Entries | | Letter | Entries |
|---|---:|---|---|---:|---|---|---:|
| A | 126 | | X | 3 | | Ö | 2 |
| B | 21 | | I | 1 | | S | 8 |
| C | 1 | | İ | 8 | | Ş | 3 |
| Ç | 3 | | K | 13 | | T | 10 |
| D | 4 | | Q | 13 | | Ü | 2 |
| E | 9 | | M | 1 | | V | 2 |
| H | 4 | | N | 2 | | Y | 18 |
| | | | O | 5 | | Z | 1 |

Total 260. Not started: Ə, F, G, Ğ, J, L, Ñ, P, R, U, Ū.

## Abbreviations

*n.* noun · *v.* verb · *adj.* adjective · *adv.* adverb · *num.* numeral · *pron.* pronoun · *conj.* conjunction · *postp.* postposition · PT Proto-Turkic · crh Crimean Tatar
