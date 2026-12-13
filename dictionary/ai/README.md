# MST Dictionary, hand-written edition

A dictionary of Modern Standard Turkic written entry by entry by an AI assistant (Claude), not produced by the pipeline. The generated dictionary in [`../v0.1/`](../v0.1/) answers "what does the vote give for every word of the data?"; this edition answers "which word should a careful editor put into the standard, and why?". Every entry is a decision with its reasons.

**Status.** In progress; letter **A** has its first 125 entries ([`A.md`](A.md)). Nothing here has been checked by native speakers. The forms of the individual languages are written from the author's knowledge of these languages and can contain mistakes; corrections are welcome.

## The one rule that decides

**A word must be understood by speakers of all Turkic languages.** When the languages disagree, the headword is chosen in this order:

1. **A word that lives in every branch** (Oghuz, Karluk, Kipchak): `su`, `taş`, `ayaq`, `adam`. Most core vocabulary is of this kind, and only its shape has to be chosen.
2. **A word that is transparent to everyone**, even if only some languages use it, because it is built from parts everyone knows: `aşçı` "cook" (`aş` + `-çı`), `açqıç` "key" (`aç-` + `-qıç`).
3. **The double majority** of the MST standard: the word with the larger sum of the share of languages and the share of speakers. Used when no word is common and none is transparent: `arzan` "cheap" against `ucuz`.
4. **An international word**, when every language has replaced it by a different word of its own: `adres`.

The other words are not thrown away. A word used by a whole region is an entry of its own with a reference to the main word (`aral` → `ada`), so that nobody's word is missing and the dictionary can be read from either side.

## The shape of a word

The shape follows the MST standard v0.1 ([`../../standard/v0.1/`](../../standard/v0.1/)):

- Only the 34 letters of the Common Turkic Alphabet: `a b c ç d e ə f g ğ h x ı i j k q l m n ñ o ö p r s ş t u ū ü v y z`.
- Inherited words: Proto-Turkic `*č` is `ç`, `*š` is `ş`, `*ŋ` is `ñ`, `*d` after a vowel is `y` (`ayaq`); words begin with `t`, `k`/`q`, `b` where Oghuz has `d`, `g`, and `m`-forms are kept where the majority has them.
- `q` and `ğ` stand with back vowels, `k` and `g` with front vowels.
- A word ends in a voiceless consonant: `kitap`, `azat`, `azap`. The one exception so far, `ald`, is explained in its entry.
- Loanwords from Arabic and Persian take the whole shape that the double majority of languages and speakers has (`adalet`, `adet`, `amel`, `amanat`); they are not rebuilt for vowel harmony, and a shape is never blended from two languages. Arabic `خ` is `x`, `ح` and `ه` are `h` (`axır`, `ahmaq`); initial `ع` is not written (`aqıl`, `adil`).

## How an entry is built

> **ağız** *n.* — mouth; opening, entrance. *uz:* ogʻiz.\
> tr ağız · az ağız · tk agyz · uz ogʻiz · ug éghiz · kk ауыз · ky ооз · tt авыз · ba ауыҙ. PT \*agïz.\
> *Reach:* all.

1. **Headword** in MST, part of speech, meaning in English, meaning in Uzbek. Verbs are given as stems with a hyphen (`al-`).
2. **The word in nine languages**, each in its own current spelling: Turkish (tr), Azerbaijani (az), Turkmen (tk), Uzbek (uz), Uyghur (ug, in Latin transcription), Kazakh (kk), Kyrgyz (ky), Tatar (tt), Bashkir (ba). After a semicolon come the languages that use a different word, with that word. Then the origin: Proto-Turkic (PT) where it is well established, or the source language of a loan.
3. **Reach**: who understands the word. *All* means that the word, or its obvious cognate, is in use in Oghuz, Karluk and Kipchak.
4. **Form** and **Decision**, only where there was something to decide: why this shape, why this word and not the other.

An arrow (→) points to another entry.

## Order

Entries stand in the order of the alphabet given above, letter by letter (`aç` after `ac`, `ağ` after `ad`, `ax` after `ah`, `aq` after `ai`, `añ` after `an`, `aş` after `as`). A verb stands after the noun of the same spelling (`aç`, `aç-`); words that are spelled alike and are different words are numbered (`at` (1) "horse", `at` (2) "name"). One file per letter.

## This edition and the generated dictionary

The generated dictionary v0.1 is used as a work of reference: before an entry is written, its vote for that meaning is looked up. In most entries the two agree. Where this edition decides otherwise, the entry says so and gives the reason. In the first part of letter A that happens four times:

| Meaning | Here | Generated v0.1 | Why |
|---|---|---|---|
| key | `açqıç` | `açar` | four of the nine languages have it, two more have it as "opener" |
| cook | `aşçı` | `aşpaz` | built from `aş` and `-çı`, which everyone knows |
| front | `ald` | `ön` | six of the nine languages |
| to decrease | `azay-` | `azal-` | six of the nine languages |

The translator on the site still uses the generated dictionary. These decisions go into it only when a new version of the lexicon is built from this edition.

## Progress

| Letter | Entries | State |
|---|---:|---|
| A | 125 | first part: the core vocabulary |
| B – Z | | not started |

The generated dictionary has 45,882 words; this edition grows towards that size letter by letter, starting in each letter with the words that are used most.

## Abbreviations

*n.* noun · *v.* verb · *adj.* adjective · *adv.* adverb · *num.* numeral · *conj.* conjunction · PT Proto-Turkic · crh Crimean Tatar
