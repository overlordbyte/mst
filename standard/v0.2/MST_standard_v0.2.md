# Modern Standard Turkic (MST) — Standard and Lexicon, v0.2

Status: second working draft · 2026-12-15 · Stage 1 of 2 (lexicon and grammar). Stage 2 is the translator. Changes against v0.1 are listed in section 11.

MST is an averaged Turkic language. Every word is computed from the words the Turkic languages actually use, by a fixed formula, and written only with the 34 letters of the Common Turkic Alphabet. Where a choice had to be made, it is stated as a numbered rule or a parameter with its value. Where an editor overrode the formula, the override is listed with its reason (rule E1).

## 1. Lineage

- **Ortatürk** (B. Karimov, Sh. Mutalov, Tashkent, 1992): an averaged language. For each unit, take the variant used by the majority of Turkic languages.
- **Öztürk** (V. Mireev, 2023; program `AmbientLighter/Ortaturk`): the same idea as a program. Words from up to 50 varieties (36 living, 14 historical) are written in one alphabet and compared letter by letter. A letter's score is the share of languages that have it plus the share of speakers those languages have (the "double majority"). The word's harmony class, back or front, is decided by the summed scores, and letters are brought into that class.
- **MST** keeps the double majority, the historical voters and the harmony rule. It changes these things: the alphabet is the 34-letter Common Turkic Alphabet; words are aligned automatically instead of by hand; all Turkic languages in the dataset vote (43 varieties); sound laws keep inherited stems regular; a neural model extends the lexicon to every word form in the dataset; a grammar of function words and suffixes is decided by the same vote (section 5); and a hand-written edition reviews the words entry by entry (rule E1).

## 2. Orthography

**R1. Alphabet.** MST uses exactly these 34 letters and no others:

`A B C Ç D E Ə F G Ğ H X I İ J K Q L M N Ñ O Ö P R S Ş T U Ū Ü V Y Z`

No Cyrillic, no Arabic script, no national letters (ä, ý, ň, ž, w, oʻ, gʻ, sh, ch), no apostrophes, no digraphs. Every MST form in the data files is checked against this set.

**R2. One letter, one sound.** Values follow the Declaration on the Common Turkic Alphabet (Baku, 11 September 2024): C [dʒ], Ç [tʃ], Ə [æ], Ğ [ɣ], X [χ], I [ɯ], İ [i], J [ʒ], Q [q], Ñ [ŋ], Ş [ʃ], Y [j]. Capital of ı is I; capital of i is İ.

**R3. What is not written.** Vowel length; the glottal stop (hamza, ayn, tutuq belgisi); palatalisation. [w] has no letter of its own and is written V. [ts] is written TS. Arabic خ is X, ح and ه are H; an initial ع is not written.

**R4. Ū.** The letter is part of the alphabet but no MST word in v0.2 contains it: the vowel it stands for in Kazakh corresponds to U in the vote.

**R5. Back and front consonants.** In inherited Turkic stems and in all suffixes, Q and Ğ stand with back vowels (a ı o u) and K and G with front vowels (ə e i ö ü). Loan stems keep the consonants the vote gives them (*gazeta*).

**R6. Vowel harmony.** An inherited stem has vowels of one class only. A suffix has a back form and a front form; the last vowel of the stem selects it. Loan stems keep their voted vowels (*kitap*), and suffixes follow the last vowel (*kitaplar*).

**R7. Final consonants.** A word ends in a voiceless consonant where the languages differ only in voicing (*kitap*, *azat*, *azap*). Before a suffix that begins with a vowel, a final p, q, k of a stem of two or more syllables becomes b, ğ, g (*kitabımız*).

## 3. Formulas

**F1. Weights.** Each language ℓ has n(ℓ) native speakers. v0.2 uses the Ethnologue figures (2019) as given in the table of Wikipedia's *List of Turkic languages* (retrieved 2026-12-15); v0.1 used the undated figures of the Öztürk program. Both columns are in `MST_languages_weights.csv`. Historical languages have n = 0. Script variants of one language are one voter; Northern and Southern Azerbaijani are one voter, and so are Northern and Southern Uzbek.

**F2. Score.** For an item attested in the set U of languages, a variant v used by the languages A(v) scores

    S(v) = L(v) + P(v),    L(v) = |A(v)| / |U|,    P(v) = Σ n(ℓ) over A(v)  /  Σ n(ℓ) over U

S runs from 0 to 2. The variant with the highest S wins.

**F3. Choice of sounds.** The words of a cognate set are transliterated into the Common Turkic Alphabet and aligned (Needleman–Wunsch with a sound-similarity table). F2 is applied at every position, with "no sound here" as one of the variants. The alignment is repeated once against the result.

**F4. Choice of root.** When languages use different roots for one meaning, the words are grouped into cognate classes and F2 is applied to the classes. The winning class gives the primary MST word; the others stay in the lexicon as ranked variants.

**F5. Historical layer.** In the Öztürk program 14 of 50 voters are historical languages, 28% of the language vote. MST gives the same 28% of L to history: attested historical languages in the set vote as languages, and the Proto-Turkic reconstruction, when there is one, takes the remainder.

**F6. Harmony preference.** The word's class is back if the summed scores of back sounds (a o u ı q ğ) exceed those of front sounds (ə e ö ü i k g), otherwise front. If the winning vowel at a position is of the other class and a vowel of the word's class is within 0.3 of it, that vowel is taken.

**F7. Attested form.** If the mean winning score is below 0.5 of the maximum and the result occurs in no language, the attested form with the highest similarity-weighted support replaces it (29 entries).

**F7a. No blends.** For a meaning with words from two or more languages, a result that occurs in no language and is less than 0.8 similar to every word it was computed from is a blend of different word forms (*semik* from *kemik*, *sümük*, *söñek*). The attested form with the highest similarity-weighted support replaces it (317 entries).

**F8. Uneven orthographies.** Uzbek and Uyghur spelling does not separate some vowels that the vote must separate. Their vote is split: Uzbek o → a 0.75, o 0.25; oʻ → o 0.5, ö 0.5; u → u/ü; i → i/ı; a → a 0.5, e 0.25, ə 0.25. Uyghur i → i 0.6, ı 0.4; ə → ə/e. Languages whose spelling has no q or ğ (Turkish, Kyrgyz, Altai, Tuvan, Nogai, Tatar Cyrillic, Turkmen, Gagauz) have k and g read as q and ğ next to back vowels.

**F8a. Loanwords.** The split of F8 is for inherited Uzbek vowels. An Uzbek word that is at least 0.7 similar to the Russian word of the same row, or has the shape of a Russian or European loan (-iya, -tor, -ka after a consonant, ts, f, initial v), votes with its letters as written: *dorojka* keeps its o.

**F9. Confidence.** `conf` of an entry is the mean of S(winner)/2 over its positions. `score_S` is the F2 score of its cognate class.

**F10. Voters.** Only Turkic languages vote. Columns of other languages in the source tables (English, Russian) are used to find loanwords (F8a) and to give meanings; in v0.1 they took part in the vote.

**F11. Phrases.** A row whose meaning is a sentence or a phrase with a subject (*I don't know*, *you are welcome*) is kept with kind `phrase` (88 entries). Its words are inflected forms of different persons and tenses; it is not voted into a dictionary word, and its words are not used as evidence for word forms.

## 4. Sound laws for inherited stems

Applied after the vote to stems with a Proto-Turkic etymon (319 of 2,303 stems changed). They keep MST regular where a small or Oghuz-heavy cognate set would otherwise give an irregular form.

| Law | Proto-Turkic | MST | Vote result across all stems |
|---|---|---|---|
| SL1 | initial *t- | t-, never d- | t (100% of 314) |
| SL2 | initial *k- | k- / q-, never g- | k (98% of 199) ; q (94% of 279) |
| SL3 | initial *b- | b-, never v- or p- (m- stays where the vote gives it) | b (90% of 266) |
| SL4 | *č | ç | ç (78% of 192) |
| SL5 | *š, *ĺ | ş | ş (96% of 189) |
| SL6 | *ŋ | ñ | ñ (83% of 141) |
| SL7 | *d after a vowel | y | y (64% of 135) |

*ĺ, *ŕ and *ń are read in their Common Turkic values ş, z and y. SL1 does not apply where nearly all languages have d (*de-* "to say": eight of nine). The full table is `MST_sound_laws.csv`.

How the main languages reflect MST sounds in inherited stems (most frequent reflex and its share):

| MST | tur | azj | tuk | uzn | uig | kaz | kir | tat | bak | crh | kaa | sah | tyv | kjh | alt | chv |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| t- (initial) | d 51% | d 66% | d 57% | t 91% | t 88% | t 93% | t 93% | t 93% | t 95% | t 78% | t 91% | t 96% | d 61% | t 100% | t 99% | t 96% |
| k- (initial) | g 61% | g 52% | g 55% | k 94% | k 91% | k 99% | k 98% | k 99% | k 96% | k 89% | k 87% | k 98% | k 63% | k 100% | k 97% | k 94% |
| q- (initial) | q 95% | q 96% | g 95% | q 98% | q 96% | q 98% | q 100% | q 100% | q 99% | q 98% | q 94% | x 55% | q 63% | x 94% | q 100% | x 76% |
| b- (initial) | b 87% | b 88% | b 89% | b 89% | b 77% | b 88% | b 91% | b 88% | b 93% | b 88% | b 82% | b 95% | b 86% | p 95% | b 89% | p 98% |
| y- (initial) | y 98% | y 91% | y 96% | y 92% | y 96% | j 98% | c 99% | y 78% | y 100% | y 94% | j 95% | s 76% | ç 95% | ç 81% | c 97% | y 55% |
| s- (initial) | s 100% | s 99% | s 100% | s 98% | s 92% | s 96% | s 92% | s 97% | h 93% | s 98% | s 97% | ∅ 64% | s 95% | s 97% | s 91% | s 72% |
| ş | ş 96% | ş 97% | ş 95% | ş 100% | ş 97% | s 86% | ş 98% | ş 95% | ş 93% | ş 100% | s 93% | s 84% | ş 71% | s 72% | ş 66% | ş 50% |
| ç | ç 70% | ç 55% | ç 72% | ç 93% | ç 91% | ş 92% | ç 93% | ç 94% | s 92% | ç 76% | ş 91% | s 64% | ş 36% | s 53% | ç 86% | s 53% |
| ñ | n 94% | n 96% | ñ 96% | ñ 73% | ñ 84% | ñ 93% | ñ 81% | ñ 72% | ñ 76% | ñ 62% | ñ 62% | ñ 87% | ñ 77% | ñ 59% | ñ 87% | n 83% |
| ğ | ğ 67% | ğ 82% | ğ 80% | ğ 78% | ğ 77% | ğ 47% | ğ 65% | ğ 49% | ğ 52% | ğ 72% | v 56% | ∅ 36% | ğ 55% | ğ 63% | ğ 41% | x 44% |
| z | z 98% | z 98% | z 99% | z 96% | z 97% | z 95% | z 96% | z 99% | z 100% | z 100% | z 100% | s 68% | s 72% | s 82% | s 65% | r 64% |
| a | a 95% | a 93% | a 94% | o 56% | a 85% | a 95% | a 87% | a 92% | a 92% | a 98% | a 98% | a 87% | a 90% | a 98% | a 91% | a 52% |
| e | e 95% | ə 73% | e 81% | e 50% | ə 69% | e 88% | e 74% | i 48% | ə 42% | e 92% | e 89% | e 63% | e 93% | i 55% | e 82% | a 41% |
| o | o 94% | o 98% | o 96% | ö 90% | o 95% | o 85% | o 89% | u 89% | u 74% | o 93% | o 93% | o 96% | o 96% | o 98% | o 91% | ı 44% |
| ö | ö 93% | ö 92% | ö 96% | ö 79% | ö 90% | ö 85% | ö 94% | ü 84% | ü 72% | ö 79% | ö 84% | ö 88% | ö 95% | ö 100% | ö 78% | ü 37% |
| u | u 90% | u 89% | u 76% | u 77% | u 89% | u 57% | u 89% | o 46% | o 57% | u 88% | u 57% | u 85% | u 77% | u 66% | u 68% | ı 73% |
| ü | ü 91% | ü 82% | ü 78% | u 79% | ü 83% | ü 59% | ü 86% | ö 57% | ö 72% | ü 74% | ü 63% | ü 77% | ü 75% | ü 68% | ü 79% | i 67% |
| ı | ı 93% | ı 79% | ı 87% | i 90% | i 68% | ı 84% | ı 87% | ı 89% | ı 88% | ı 85% | ı 85% | ı 79% | ı 85% | ı 90% | ı 87% | ı 74% |
| i | i 86% | i 81% | i 75% | i 89% | i 82% | i 85% | i 70% | e 78% | e 78% | i 89% | i 84% | i 81% | i 79% | i 82% | i 70% | i 56% |

Full table: `MST_correspondences.csv`.

## 5. Grammar

Each function word and each suffix was chosen by F2 and F3 from its forms in eleven literary languages (Turkish, Azerbaijani, Turkmen, Uzbek, Uyghur, Kazakh, Kyrgyz, Tatar, Bashkir, Crimean Tatar, Karakalpak). Where the chosen form differs from the voted one, the voted form is shown and the reason is in rule E1 or below.

**G1. Writing suffixes.** A suffix is written with capitals for its alternating sounds: A = a/e, I = ı/i, D = d/t (t after a voiceless consonant), G = ğ/g (q/k after a voiceless consonant), Q = q/k. After a vowel, a suffix loses its first vowel (*-Im* → *-m*), a possessive *-I* becomes *-sI*, and a suffix in *A* or *Ip* takes *y* or loses the vowel as listed in `MST_grammar_v0.2.json`. Rule R7 applies before a vowel. Examples: kitap + lAr+ImIz+DA = *kitaplarımızda*, öy + DAQI = *öydeki*, kel + mA+DIm = *kelmedim*, yaz + Il+GAn = *yazılğan*, bir + InçI = *birinçi*, köz + sIz = *közsiz*.

**G2. One form per suffix.** MST writes one form per suffix. Assimilated variants such as Kazakh *-dar/-tar* or Kyrgyz *-dor/-tör* are not written. Rounding harmony in suffixes is not part of v0.2.

### 5.1 Suffixes

| Tag | Function | Archiphoneme | MST (back / front) | Voted | Forms voted on |
|---|---|---|---|---|---|
| PL | plural | `lAr` | **-lar / -ler** | lar | tur:lar azj:lar tuk:lar uzn:lar uig:lar kaz:lar kir:lar tat:lar bak:lar crh:lar kaa:lar |
| GEN | genitive | `nIñ` | **-nıñ / -niñ** | nıñ | tur:ın azj:ın tuk:ıñ uzn:niñ uig:niñ kaz:nıñ kir:nın tat:nıñ bak:nıñ crh:nıñ kaa:nıñ |
| ACC | accusative | `nI` | **-nı / -ni** | nı | tur:ı azj:ı tuk:ı uzn:ni uig:ni kaz:nı kir:nı tat:nı bak:nı crh:nı kaa:nı |
| DAT | dative | `GA` | **-ğa / -ge** | ğa | tur:a azj:a tuk:a uzn:ğa uig:ğa kaz:ğa kir:ğa tat:ğa bak:ğa crh:ğa kaa:ğa |
| DAT.PX3 | dative after 3rd person possessive | `nA` | **-na / -ne** | na | tur:na azj:na tuk:na uzn:ga uig:ğa kaz:na kir:na tat:na bak:na crh:na kaa:na |
| DAT.PX12 | dative after 1st/2nd person possessive | `A` | **-a / -e** | a | tur:a azj:a tuk:a uzn:ga uig:ğa kaz:a kir:a tat:a bak:a crh:a kaa:a |
| LOC | locative | `DA` | **-da / -de** | da | tur:da azj:da tuk:da uzn:da uig:da kaz:da kir:da tat:da bak:da crh:da kaa:da |
| LOC.PX3 | locative after 3rd person possessive | `nDA` | **-nda / -nde** | nda | tur:nda azj:nda tuk:nda uzn:da uig:da kaz:nda kir:nda tat:nda bak:nda crh:nda kaa:nda |
| ABL | ablative | `DAn` | **-dan / -den** | dan | tur:dan azj:dan tuk:dan uzn:dan uig:din kaz:dan kir:dan tat:dan bak:dan crh:dan kaa:dan |
| ABL.PX3 | ablative after 3rd person possessive | `nDAn` | **-ndan / -nden** | ndan | tur:ndan azj:ndan tuk:ndan uzn:dan uig:din kaz:nan kir:nan tat:nnan bak:nan crh:ndan kaa:nan |
| PST | past | `DI` | **-dı / -di** | dı | tur:dı azj:dı tuk:dı uzn:di uig:di kaz:dı kir:dı tat:dı bak:dı crh:dı kaa:dı |
| PRF | perfect participle | `GAn` | **-ğan / -gen** | ğan | tur:mış azj:mış tuk:an uzn:ğan uig:ğan kaz:ğan kir:ğan tat:ğan bak:ğan crh:ğan kaa:ğan |
| PRS | present (converb stem) | `A` | **-a / -e** | a | tur:ıyor azj:ır tuk:yar uzn:a uig:i kaz:a kir:a tat:a bak:a crh:a kaa:a |
| PRS.3 | present, 3rd person | `AdI` | **-adı / -edi** | ıdo | tur:ıyor azj:ır tuk:yar uzn:adi uig:idu kaz:adı kir:at tat:a bak:a crh:a kaa:adı |
| AOR | aorist | `Ar` | **-ar / -er** | ar | tur:ar azj:ar tuk:ar uzn:ar uig:ar kaz:ar kir:ar tat:ır bak:ır crh:ar kaa:ar |
| FUT | future | `AcAQ` | **-acaq / -ecek** | acaq | tur:acaq azj:acaq tuk:caq uzn:acaq tat:açaq bak:asaq crh:acaq kaa:ajaq |
| COND | conditional | `sA` | **-sa / -se** | sa | tur:sa azj:sa tuk:sa uzn:sa uig:sa kaz:sa kir:sa tat:sa bak:ha crh:sa kaa:sa |
| CVB | converb -Ip | `Ip` | **-ıp / -ip** | ıp | tur:ıp azj:ıb tuk:ıp uzn:ib uig:ip kaz:ıp kir:ıp tat:ıp bak:ıp crh:ıp kaa:ıp |
| VN | verbal noun | `mA` | **-ma / -me** | ma | tur:ma azj:ma tuk:ma uzn:iş uig:iş kaz:uv kir:uu tat:u bak:ıv crh:uv kaa:ıv |
| INF | infinitive | `mAQ` | **-maq / -mek** | maq | tur:maq azj:maq tuk:maq uzn:moq uig:maq kaz:uv kir:uu tat:ırğa bak:ırğa crh:maq kaa:ıv |
| AGT | agent noun | `IcI` | **-ıcı / -ici** | ıcı | tur:ıcı azj:ıcı tuk:ıcı uzn:uvçi uig:ğuçi kaz:uvşı kir:uuçu tat:uçı bak:ıvsı crh:ıcı kaa:ıvşı |
| IMP.2PL | imperative 2nd plural | `Iñ` | **-ıñ / -iñ** | ıñ | tur:ın azj:ın tuk:ıñ uzn:iñ uig:iñlar kaz:ıñdar kir:ğıla tat:ığız bak:ığız crh:ıñız kaa:ıñlar |
| IMP.3 | imperative 3rd person | `sIn` | **-sın / -sin** | sın | tur:sın azj:sın tuk:sın uzn:sin uig:sun kaz:sın kir:sın tat:sın bak:hın crh:sın kaa:sın |
| OPT.1SG | optative 1st singular | `AyIm` | **-ayım / -eyim** | ayım | tur:ayım azj:ım tuk:ayın uzn:ay uig:ay kaz:ayın kir:ayın tat:ıym bak:ayım crh:ayım kaa:ayın |
| OPT.1PL | optative 1st plural | `AyIQ` | **-ayıq / -eyik** | alıq | tur:alım azj:aq tuk:alıñ uzn:aylik uig:ayli kaz:ayıq kir:alı tat:ıyq bak:ayıq crh:ayıq kaa:ayıq |
| P1SG | predicative 1st singular | `mIn` | **-mın / -min** | mın | tur:ım azj:am tuk:ın uzn:man uig:mən kaz:mın kir:mın tat:mın bak:mın crh:ım kaa:man |
| P2SG | predicative 2nd singular | `sIn` | **-sın / -sin** | sın | tur:sın azj:san tuk:sıñ uzn:san uig:sən kaz:sıñ kir:sıñ tat:sıñ bak:hıñ crh:sıñ kaa:sañ |
| P1PL | predicative 1st plural | `mIz` | **-mız / -miz** | ız | tur:ız azj:ıq tuk:ıs uzn:miz uig:miz kaz:mız kir:bız tat:bız bak:bız crh:mız kaa:mız |
| P2PL | predicative 2nd plural | `sIz` | **-sız / -siz** | sınız | tur:sınız azj:sınız tuk:sıñız uzn:siz uig:silər kaz:sız kir:sıñar tat:sız bak:hığız crh:sız kaa:sız |
| PX1SG | possessive 1st singular | `Im` | **-ım / -im** | ım | tur:ım azj:ım tuk:ım uzn:im uig:im kaz:ım kir:ım tat:ım bak:ım crh:ım kaa:ım |
| PX2SG | possessive 2nd singular | `Iñ` | **-ıñ / -iñ** | ıñ | tur:ın azj:ın tuk:ıñ uzn:iñ uig:iñ kaz:ıñ kir:ıñ tat:ıñ bak:ıñ crh:ıñ kaa:ıñ |
| PX3 | possessive 3rd person | `I` | **-ı / -i** | ı | tur:ı azj:ı tuk:ı uzn:i uig:i kaz:ı kir:ı tat:ı bak:ı crh:ı kaa:ı |
| PX1PL | possessive 1st plural | `ImIz` | **-ımız / -imiz** | ımız | tur:ımız azj:ımız tuk:ımız uzn:imiz uig:imiz kaz:ımız kir:ıbız tat:ıbız bak:ıbız crh:ımız kaa:ımız |
| PX2PL | possessive 2nd plural | `IñIz` | **-ıñız / -iñiz** | ıñız | tur:ınız azj:ınız tuk:ıñız uzn:iñiz uig:iñiz kaz:ıñız kir:ıñız tat:ıgız bak:ıgız crh:ıñız kaa:ıñız |
| PST.1SG | past 1st singular | `DIm` | **-dım / -dim** | dım | tur:dım azj:dım tuk:dım uzn:dim uig:dim kaz:dım kir:dım tat:dım bak:dım crh:dım kaa:dım |
| PST.2SG | past 2nd singular | `DIñ` | **-dıñ / -diñ** | dıñ | tur:dın azj:dın tuk:dıñ uzn:diñ uig:diñ kaz:dıñ kir:dıñ tat:dıñ bak:dıñ crh:dıñ kaa:dıñ |
| PST.1PL | past 1st plural | `DIQ` | **-dıq / -dik** | dıq | tur:dık azj:dıq tuk:dık uzn:dik uig:duq kaz:dıq kir:dıq tat:dıq bak:dıq crh:dıq kaa:dıq |
| PST.2PL | past 2nd plural | `DIñIz` | **-dıñız / -diñiz** | dıñız | tur:dınız azj:dınız tuk:dıñız uzn:diñiz uig:diñiz kaz:dıñız kir:dıñız tat:dıgız bak:dıgız crh:dıñız kaa:dıñız |
| NEG | negative (verb) | `mA` | **-ma / -me** | ma | tur:ma azj:ma tuk:ma uzn:ma uig:ma kaz:ma kir:ba tat:ma bak:ma crh:ma kaa:ma |
| PASS | passive | `Il` | **-ıl / -il** | ıl | tur:ıl azj:ıl tuk:ıl uzn:il uig:il kaz:ıl kir:ıl tat:ıl bak:ıl crh:ıl kaa:ıl |
| CAUS | causative | `DIr` | **-dır / -dir** | dır | tur:dır azj:dır tuk:dır uzn:dir uig:dür kaz:dır kir:dır tat:dır bak:dır crh:dır kaa:dır |
| RECIP | reciprocal | `Iş` | **-ış / -iş** | ış | tur:ış azj:ış tuk:ış uzn:iş uig:iş kaz:ıs kir:ış tat:ış bak:ış crh:ış kaa:ıs |
| REFL | reflexive | `In` | **-ın / -in** | ın | tur:ın azj:ın tuk:ın uzn:in uig:in kaz:ın kir:ın tat:ın bak:ın crh:ın kaa:ın |
| EQU | equative | `çA` | **-ça / -çe** | ca | tur:ca azj:cə tuk:ça uzn:çə uig:çə kaz:şa kir:ça tat:ça bak:sa crh:ca kaa:şa |
| ABE | privative ("without") | `sIz` | **-sız / -siz** | sız | tur:sız azj:sız tuk:sız uzn:siz uig:siz kaz:sız kir:sız tat:sız bak:hız crh:sız kaa:sız |
| COM | having, with | `lI` | **-lı / -li** | lı | tur:lı azj:lı tuk:lı uzn:li uig:lik kaz:lı kir:lu tat:lı bak:lı crh:lı kaa:lı |
| ABST | abstract noun | `lIQ` | **-lıq / -lik** | lık | tur:lık azj:lıq tuk:lık uzn:lik uig:lik kaz:lık kir:lık tat:lık bak:lıq crh:lıq kaa:lıq |
| ORD | ordinal | `InçI` | **-ınçı / -inçi** | ıncı | tur:ıncı azj:ıncı tuk:ınçı uzn:inçi uig:inçi kaz:ınşı kir:ınçı tat:ınçı bak:ınsı crh:ıncı kaa:ınşı |
| LOC.ADJ | locative adjective ("which is in") | `DAQI` | **-daqı / -deki** | dakı | tur:daki azj:dakı tuk:dakı uzn:dagi uig:diki kaz:dağı kir:dağı tat:dağı bak:dağı crh:dakı kaa:dağı |
| VN2 | action noun | `Iş` | **-ış / -iş** | ış | tur:ış azj:ış tuk:ış uzn:iş uig:iş kaz:ıs kir:ış tat:ış bak:ış crh:ış kaa:ıs |

The chosen form differs from the vote where the vote is a blend of different suffixes (PRS.3 *-ıdo*, PRF *-mış/-ğan*: the Karluk and Kipchak participle is the one all branches understand) or where the hand-written edition decided (ORD *-InçI*: five of nine languages have ç, entry *birinçi*).

### 5.2 Personal pronouns

| | genitive | dative | accusative | locative | ablative |
|---|---|---|---|---|---|
| I | meniñ | maña | meni | mende | menden |
| thou | seniñ | saña | seni | sende | senden |
| he | onıñ | oña | onı | onda | ondan |
| we | bizniñ | bizge | bizni | bizde | bizden |
| you | sizniñ | sizge | sizni | sizde | sizden |
| they | olarnıñ | olarğa | olarnı | olarda | olardan |

The nominative forms are *men, sen, o, biz, siz, olar*. The voted case forms were levelled to one paradigm; the Oghuz short forms (*bizi*, *olara*) are not written.

### 5.3 Function words

| Meaning | MST | Voted | Forms voted on |
|---|---|---|---|
| and | **ve** |  | tur:ve azj:və tuk:ve uzn:va uig:və kaz:jəne kir:cana tat:həm bak:həm crh:ve kaa:həm |
| or | **yaki** |  | tur:veya azj:ya tuk:ya uzn:yoki uig:yaki kaz:nemese kir:ce tat:yəki bak:yəki crh:ya kaa:yaki |
| but | **amma** |  | tur:ama azj:amma tuk:emma uzn:lekin uig:lekin kaz:biraq kir:biroq tat:ləkin bak:ləkin crh:amma kaa:biraq |
| because | **çünki** |  | tur:çünkü azj:çünki tuk:çünki uzn:çunki uig:çünki kaz:öytkeni kir:antkeni tat:çönki bak:sönki crh:çünki kaa:sebebi |
| if | **eger** |  | tur:eğer azj:əgər tuk:eger uzn:agar uig:əgər kaz:eger kir:eger tat:əgər bak:əgər crh:eger kaa:eger |
| also | **da** |  | tur:da azj:də tuk:da uzn:ham uig:mu kaz:da kir:da tat:da bak:da crh:da kaa:da |
| not | **tegil** | degil | tur:değil azj:deyil tuk:dəl uzn:emas uig:əməs kaz:emes kir:emes tat:tügel bak:tügel crh:degil kaa:emes |
| exists | **bar** |  | tur:var azj:var tuk:bar uzn:bor uig:bar kaz:bar kir:bar tat:bar bak:bar crh:bar kaa:bar |
| absent | **yoq** |  | tur:yoq azj:yox tuk:yoq uzn:yöq uig:yoq kaz:joq kir:coq tat:yuq bak:yuq crh:yoq kaa:joq |
| with | **belen** |  | tur:ile azj:ilə tuk:bilen uzn:bilan uig:bilən kaz:menen kir:menen tat:belən bak:menən crh:ile kaa:menen |
| for | **üçün** | üçin | tur:için azj:üçün tuk:üçin uzn:uçun uig:üçün kaz:üşin kir:üçün tat:öçen bak:ösön crh:içün kaa:uşın |
| like | **kibi** |  | tur:gibi azj:kimi tuk:yalı uzn:kabi uig:kəbi kaz:siyaqtı kir:sıyaqtuu tat:kebek bak:kevek crh:kibi kaa:sıyaqlı |
| after | **soñra** | sonra | tur:sonra azj:sonra tuk:soñ uzn:keyin uig:keyin kaz:keyin kir:kiyin tat:soñ bak:huñ crh:soñ kaa:keyin |
| before | **burun** | burın | tur:önce azj:əvvəl tuk:öñ uzn:oldin uig:burun kaz:burın kir:murun tat:elek bak:elek crh:evel kaa:burın |
| until | **qadar** |  | tur:qadar azj:qədər tuk:çenli uzn:qadar uig:qədər kaz:deyin kir:çeyin tat:qadər bak:tiklem crh:qadar kaa:deyin |
| about | **haqqında** |  | tur:haqqında azj:haqqında tuk:haqında uzn:haqida uig:həqqidə kaz:turalı kir:cönündö tat:turında bak:turahında crh:aqqında kaa:haqqında |
| this | **bu** |  | tur:bu azj:bu tuk:bu uzn:bu uig:bu kaz:bul kir:bul tat:bu bak:bıl crh:bu kaa:bul |
| that | **o** |  | tur:o azj:o tuk:ol uzn:u uig:u kaz:ol kir:al tat:ul bak:ul crh:o kaa:ol |
| I | **men** |  | tur:ben azj:mən tuk:men uzn:men uig:mən kaz:men kir:men tat:min bak:min crh:men kaa:men |
| thou | **sen** |  | tur:sen azj:sən tuk:sen uzn:sen uig:sən kaz:sen kir:sen tat:sin bak:hin crh:sen kaa:sen |
| we | **biz** |  | tur:biz azj:biz tuk:biz uzn:biz uig:biz kaz:biz kir:biz tat:bez bak:bez crh:biz kaa:biz |
| you | **siz** |  | tur:siz azj:siz tuk:siz uzn:siz uig:silər kaz:sender kir:siler tat:sez bak:hez crh:siz kaa:siz |
| they | **olar** |  | tur:onlar azj:onlar tuk:olar uzn:ular uig:ular kaz:olar kir:alar tat:alar bak:ular crh:olar kaa:olar |
| who | **kim** |  | tur:kim azj:kim tuk:kim uzn:kim uig:kim kaz:kim kir:kim tat:kem bak:kem crh:kim kaa:kim |
| what | **ne** |  | tur:ne azj:nə tuk:nəme uzn:nima uig:nemə kaz:ne kir:emne tat:ni bak:nimə crh:ne kaa:ne |
| where | **qayda** |  | tur:nerede azj:harada tuk:nirede uzn:qayerda uig:nədə kaz:qayda kir:qayda tat:qayda bak:qayza crh:qayda kaa:qayda |
| when | **qaçan** |  | tuk:haçan uzn:qaçon uig:qaçan kaz:qaşan kir:qaçan tat:qayçan bak:qasan kaa:qaşan |
| how | **qanday** |  | tur:nasıl azj:necə tuk:nəhili uzn:qanday uig:qandaq kaz:qalay kir:qantip tat:niçek bak:nisek crh:nasıl kaa:qalay |
| which | **qaysı** |  | tur:hangi azj:hansı tuk:haysı uzn:qaysi uig:qaysi kaz:qaysı kir:qaysı tat:qaysı bak:qayhı crh:qaysı kaa:qaysı |
| all | **barlıq** |  | tur:bütün azj:bütün tuk:əhli uzn:barça uig:barliq kaz:barlıq kir:bardıq tat:barlıq bak:barlıq crh:bütün kaa:barlıq |
| every | **hər** |  | tur:her azj:hər tuk:her uzn:har uig:hər kaz:ər kir:ar tat:hər bak:hər crh:er kaa:hər |
| very | **çoq** |  | tur:çoq azj:çox tuk:örən uzn:cuda uig:bək kaz:öte kir:abdan tat:bik bak:bik crh:pek kaa:jüdə |
| most | **eñ** |  | tur:en azj:ən tuk:iñ uzn:eñ uig:əñ kaz:eñ kir:eñ tat:iñ bak:iñ crh:eñ kaa:eñ |
| only | **tek** | sadece | tur:sadece azj:yalnız tuk:diñe uzn:faqat uig:pəqət kaz:tek kir:ğana tat:genə bak:genə crh:tek kaa:tek |
| now | **hazir** |  | tur:şimdi azj:indi tuk:indi uzn:hozir uig:hazir kaz:qazir kir:azır tat:xəzer bak:xəzer crh:şimdi kaa:həzir |
| today | **bügün** |  | tur:bugün azj:bugün uzn:bugun uig:bügün kaz:bügin kir:bügün tat:bügen bak:bögön crh:bugün kaa:bügin |
| self | **öz** |  | tur:kendi azj:öz tuk:öz uzn:öz uig:öz kaz:öz kir:öz tat:üz bak:üz crh:öz kaa:öz |
| was | **idi** |  | tur:idi azj:idi tuk:edi uzn:edi uig:idi kaz:edi kir:ele tat:ide bak:ine crh:edi kaa:edi |
| evidently | **eken** |  | tur:imiş azj:imiş tuk:eken uzn:ekan uig:ikən kaz:eken kir:eken tat:ikən bak:ikən crh:eken kaa:eken |
| where.to | **qayğa** | qaya | tur:nereye azj:haraya tuk:nirä uzn:qayerga uig:nege kaz:qayda kir:qayda tat:qaya bak:qayza crh:nereye kaa:qayaqqa |
| where.from | **qaydan** | naredan | tur:nereden azj:haradan tuk:nireden uzn:qayerdan uig:nedin kaz:qaydan kir:qaydan tat:qaydan bak:qayzan crh:nereden kaa:qaydan |
| question | **mı** |  | tur:mı azj:mı tuk:mı uzn:mi uig:mu kaz:ma kir:bı tat:mı bak:mı crh:mı kaa:ma |

## 6. The lexicon

| | |
|---|---:|
| Entries | 61,721 |
| Distinct MST forms | 39,657 |
| Inherited stems with a Proto-Turkic etymon | 2,303 |
| Primary words for concepts | 23,187 |
| Ranked variants | 35,892 |
| Phrases (F11) | 88 |
| Entries decided by a vote of two or more languages | 25,157 |
| Entries attested in one language only | 36,564 |
| Entries whose headword is in the hand-written edition (`edition` = hand) | 1,788 |
| Entries changed by a decision of rule E1 | 87 |
| Forms marked for a homonym check (rule E2) | 534 |
| Word–MST evidence pairs | 145,206 |

Sources: Proto-Turkic cognate sets and translation tables from Wiktionary, NorthEuraLex, GATITOS, Unicode CLDR, and the expert cognate classes of Savelyev & Robbeets (2020), all taken from the Turkic Parallel Collection.

**E1. The hand-written edition.** The dictionary `dictionary/ai/` is written entry by entry, with the forms in nine languages and the reason for every choice, starting with the most used words. Its one rule is that a word must be understood by speakers of all Turkic languages; when the languages disagree it takes, in this order, a word that lives in every branch, a word built transparently from parts everyone knows, the double majority, and an international word. Where it decides otherwise than the vote, the decision is listed in `dictionary/ai/decisions.tsv` with its reason and is applied to the lexicon: a `primary` rule makes the named word the primary word for a meaning, a `spell` rule corrects a form. Such entries have `+hand` in `method`.

**E2. One spelling, two words.** The vote can give the same form to different words of different branches (*yap* is "do" in Oghuz and "close, cover" in Kipchak). An entry is marked in `homonym` (with the meaning of the other word) when another primary entry has the same form, the two are attested in no common language, and their meanings share no word. The mark is a list for review, not a decision: the hand-written edition decides each case. A program that replaces words automatically must not replace a word by a marked form.

Sample entries (forms shown in the Common Turkic Alphabet):

| Meaning | MST | Proto-Turkic | tur | azj | uzn | kaz | uig | tat | kir | tuk | conf |
|---|---|---|---|---|---|---|---|---|---|---|---:|
| one | **bir** | *bīr | bir | bir | bir | bir | bir | ber | bir | bir | 0.938 |
| two | **iki** | *ẹk(k)i | iki | iki | ikki | eki | ikki | ike | eki | iki | 0.806 |
| three | **üç** | *üč | üç | üç | uç | üş | üç | öç | üç | üç | 0.82 |
| five | **beş** | *bēlᶴ | beş | beş | beş | bes | bəş | biş | beş | bəş | 0.869 |
| ten | **on** | *ōn | on | on | ön | on | on | un | on | on | 0.949 |
| hundred | **yüz** | *yǖŕ | yüz | yüz | yuz | jüz | yüz | yöz | cüz | yüz | 0.828 |
| thousand | **miñ** | *bïŋ | bin | min | miñ | mıñ | miñ | meñ | miñ | müñ | 0.585 |
| water | **su** | *sub | su | su | suv | suv | su | su | suu | suv | 0.914 |
| stone | **taş** | *tālᶴ | taş | daş | toş | tas | taş | taş | taş | daş | 0.874 |
| mountain | **tağ** | *tāg | dağ | dağ | toğ | tav | tağ | tav | too | dağ | 0.746 |
| eye | **köz** | *köŕ | göz | göz | köz | köz | köz | küz | köz | göz | 0.813 |
| head | **baş** | *baĺč | baş | baş | boş | bas | baş | baş | baş | baş | 0.93 |
| hand | **qol** |  | el | əl | qöl | qol | qol | qul | qol |  | 0.656 |
| heart | **yürek** | *yürek | yürek | ürək | yurak | jürek | yürək | yörək | cürök | yürek | 0.839 |
| mother | **ana** | *änä | ana | ana | ona | ana | ana | əni | ene | ene | 0.738 |
| father | **ata** |  | ata | ata | ota | ata | ata | ata | ata |  | 0.933 |
| language | **til** |  | til | dil | til | til | til | tel | til | dil | 0.87 |
| road | **yol** | *yōl | yol | yol | yöl | jol | yol | yul | col | yol | 0.881 |
| star | **yuldız** | *yulduŕ | yıldız | ulduz | yulduz | juldız | yultuz | yoldız | cıldız | yıldız | 0.731 |
| moon | **ay** |  | ay | ay | oy | ay | ay | ay | ay | ay | 0.952 |
| day | **kün** |  | gün | gün | kun | kün | kün | kön | kün | gün | 0.795 |
| night | **keçe** | *kēče | gece | gecə | keça | keşe | keçə | kiçə | keçee | gice | 0.65 |
| year | **yıl** | *yïl | yıl | il | yil | jıl | yil | yıl | cıl | yıl | 0.821 |
| new | **yañı** | *yaŋï | yeni | yeni | yañi | jaña | yeñi | yaña | cañı | yañı | 0.58 |
| black | **qara** | *kara | qara | qara | qora | qara | qara | qara | qara | gara | 0.95 |
| white | **aq** | *āk | aq | ağ | oq | aq | aq | aq | aq | aq | 0.894 |
| green | **yaşıl** | *yāĺïl | yeşil | yaşıl | yaşil | jasıl | yeşil | yəşel | caşıl | yaşıl | 0.753 |
| gold | **altın** | *altun | altın | altun | oltin | altın | altun | altın | altın | altın | 0.913 |
| iron | **temir** |  | demir | dəmir | temir | temir | tömür | timer | temir | demir | 0.81 |
| fish | **balıq** | *bālïk | balıq | balıq | baliq | balıq | beliq | balıq | balıq | balıq | 0.931 |
| bird | **quş** | *kuš | quş | quş | quş | qus | quş | qoş | quş | guş | 0.879 |
| horse | **at** | *at | at | at | ot | at | at | at | at | at | 0.98 |
| book | **kitap** |  | kitap | kitab | kitob | kitap | kitab | kitap | kitep | kitap | 0.911 |
| school | **mektep** |  |  | məktəb | maktab | mektep | məktəp | məktəp | mektep | mekdep | 0.744 |
| world | **dünya** |  | dünya | dünya | dunyo | dünie | dunya | dönyə | düynö | dünyə | 0.807 |
| city | **şehir** |  | şehir | şəhər | şahar | şahar | şəhər | şəhər | şaar | şəher | 0.687 |
| friend | **dost** |  | dost | dost | döst | dos | dost | dus | dos | dost | 0.872 |
| love | **sevgi** |  | sevgi | sevgi | sevgi | süyis |  |  | süyüü | söygi | 0.72 |
| freedom | **azatlıq** |  | azatlıq | azadlıq | ozodlik | erkindik | ərkinlik | azatlıq | erkindik | azatlıq | 0.673 |
| history | **tarix** |  | tarih | tarix | tarix | tarix | tarix | tarix | tarıx | tarıh | 0.871 |
| word | **söz** | *söŕ | söz | söz | söz | söz | söz | süz | söz | söz | 0.928 |
| to come | **kel** | *kel- | gel | gəl | kel | kel | kəl | kil | kel | gel | 0.793 |
| to give | **ber** | *bēr- | ver | ver | ber | ber | bər | bir | ber | ber | 0.83 |
| to see | **kör** | *kör- | gör | gör | kör | kör | kör | kür | kör | gör | 0.825 |
| to know | **bil** | *bil- | bil | bil | bil | bil | bil | bel | bil | bil | 0.941 |

## 7. Covering every word of the dataset

1. **Vocabulary.** All word forms of the 41 Turkic language–script columns of the Turkic Parallel Collection (public release): 7,771,615 forms, 205,795,758 running words.
2. **Transliteration.** Every form is rewritten in the Common Turkic Alphabet by per-language rules (`translit.py`): Cyrillic, Latin and Arabic script.
3. **Parallel sentences.** In multi-way rows of tier A, word forms of different languages that normalise to the same consonant frame are voted on with F2 and F3 (48,106 word-form pairs).
4. **Model.** A character-level bidirectional GRU tagger takes the language and the transliterated word and outputs the MST form. It is trained on 84,630 word–MST pairs from the lexicon of v0.1 and from step 3; v0.2 reuses it.
5. **Lookup table.** Each form gets its MST form in this order: (a) the lexicon, if the word is there; (b) a lexicon stem plus the model's output for the rest of the word, where the split is the one whose remainder occurs with the most other words of that language, the remainder is harmonised to the stem (R5, R6), o/ö in it become a/e, and plural and locative/ablative take their single MST form; (c) the analysis of the translator's teacher (lemma → MST stem, morphological tags → the suffixes of section 5), where the teacher has one; (d) the model. `mst` is the MST form of the word itself; `mst_primary` is the primary MST word for its meaning when the lexicon knows it (Kazakh *үлкен* → `mst` ülken, `mst_primary` the primary word for "big").

| Class | Meaning | Word forms | Share of forms | Share of running words |
|---|---|---:|---:|---:|
| A | the word is in the voted lexicon | 70,546 | 0.9% | 25.8% |
| B | a lexicon stem plus suffixes converted by the model and brought under R5, R6 and section 5 | 1,582,018 | 20.4% | 39.2% |
| C | model output on which three or more languages converge, or which equals a lexicon headword | 1,113,912 | 14.3% | 15.8% |
| D | model output only | 4,879,213 | 62.8% | 18.9% |
| E | Arabic-script abjad source: transliteration is approximate | 125,926 | 1.6% | 0.3% |

## 8. Evaluation

- **Cognate grouping** against the expert classes of Savelyev & Robbeets (254 concepts, 32 varieties): pairwise precision 0.946, recall 0.838 at the threshold used (0.36).
- **Model** on 2,032 word–MST pairs of inherited stems it never saw in training: exact MST form for 55.9% (copying the transliteration unchanged gives 37.6%; before step 3 was added, 54.3%). Chuvash and Sakha are far below the average, the Kipchak and Oghuz languages above it. Classes C and D of the lookup table are therefore estimates, not dictionary entries.
- **Inherited stems:** mean confidence 0.83; 100.0% harmonic.
- **Against v0.1:** of 25,730 primary words and stems present in both versions, 1,585 changed (new weights F1, voters F10, F7a, F8a and rule E1).
- No native speaker or Turkologist has reviewed the entries. The hand-written edition is the review of one editor, an AI assistant.

Voters and weights (first 34 by weight; full list in `MST_languages_weights.csv`):

| Code | Language | Speakers, million | Historical | Entries voted in |
|---|---|---:|:---:|---:|
| `tur` | Turkish | 83 |  | 13,239 |
| `uzn` | Uzbek | 32 |  | 10,007 |
| `azj` | Azerbaijani | 30 |  | 12,459 |
| `kaz` | Kazakh | 19 |  | 10,039 |
| `uig` | Uyghur | 13 |  | 5,793 |
| `tuk` | Turkmen | 7 |  | 5,751 |
| `tat` | Tatar | 5.5 |  | 5,598 |
| `kir` | Kyrgyz | 5 |  | 8,456 |
| `bak` | Bashkir | 1.5 |  | 8,113 |
| `chv` | Chuvash | 1.2 |  | 3,676 |
| `kmz` | Khorasani Turkic | 1 |  | 7 |
| `kaa` | Karakalpak | 0.65 |  | 2,615 |
| `crh` | Crimean Tatar | 0.6 |  | 3,747 |
| `kum` | Kumyk | 0.45 |  | 1,292 |
| `krc` | Karachay-Balkar | 0.4 |  | 770 |
| `sah` | Sakha | 0.4 |  | 3,313 |
| `tyv` | Tuvan | 0.3 |  | 2,535 |
| `uum` | Urum | 0.2 |  | 184 |
| `gag` | Gagauz | 0.15 |  | 1,043 |
| `nog` | Nogai | 0.1 |  | 1,006 |
| `sty` | Siberian Tatar | 0.1 |  | 67 |
| `slr` | Salar | 0.07 |  | 756 |
| `alt` | Southern Altai | 0.06 |  | 3,358 |
| `kjh` | Khakas | 0.05 |  | 855 |
| `klj` | Khalaj | 0.02 |  | 548 |
| `ybe` | Western Yugur | 0.005 |  | 339 |
| `cjs` | Shor | 0.003 |  | 676 |
| `dlg` | Dolgan | 0.001 |  | 525 |
| `jct` | Krymchak | 0.0002 |  | 59 |
| `kdr` | Karaim | 0.0001 |  | 502 |
| `kim` | Tofa | 0.0001 |  | 313 |
| `clw` | Chulym | 5e-05 |  | 80 |
| `atv` | Northern Altai | 0 |  | 1,036 |
| `bgx` | Balkan Gagauz | 0 |  | 1 |

## 9. Known limits of v0.2

- **Inflected forms.** Class B splits a word into a lexicon stem and a remainder without a morphological analyser where the teacher has no analysis. It can pick the wrong stem and it cannot tell homonyms apart (Kazakh *бас* 'head' and 'press').
- **Words outside inherited stems** have no sound laws applied, so a few Oghuz-only words keep g- or d- (*güzel*).
- **Cognate grouping** merges unrelated look-alikes in about one pair in twenty.
- **Arabic-script sources** other than Uyghur do not write all vowels; their MST forms (class E) are approximate.
- **Homonyms** (E2) are marked, not decided, except where the hand-written edition has an entry.
- **Meaning.** Glosses come from the source tables. Senses are not disambiguated.
- **Grammar.** Section 5 gives function words and suffixes. Word order, agreement and the use of the tenses are not specified yet.
- **Review.** No native speakers have checked the vote, the function words or the hand-written decisions.

## 10. Files

In the repository `overlordbyte/mst`:

| Path | Contents |
|---|---|
| `dictionary/v0.2/MST_lexicon.parquet` | all entries: `mst`, `pos`, `gloss_en`, `gloss_ru`, `proto_turkic`, `kind` (root, concept-primary, concept-variant, phrase), `rank`, `score_S`, `conf`, `n_lang`, `langs`, `harmonic`, `method`, `source`, `forms` (JSON: language → form in the Common Turkic Alphabet), `entry_id`, `edition`, `homonym` |
| `dictionary/v0.2/MST_lexicon_core.csv` | inherited stems, primary concept words decided by a vote, and words of the hand-written edition (17,857 rows) |
| `dictionary/v0.2/MST_evidence.parquet` | `lang`, `col`, `orig` (word in its own script), `cta`, `mst`, `entry_id`, `src` |
| `dictionary/v0.2/lookup/<lang>_<script>.parquet` | every word form of the dataset, one file per language and script: `word`, `mst`, `conf_class`, `mst_primary`, `gloss_en`, `cta`, `src` (lexicon, stem, teacher, model), `freq`, `p_model`, `n_support` |
| `standard/v0.2/` | this document, `MST_grammar_v0.2.json`, `MST_suffixes.csv`, `MST_function_words.csv`, `MST_sound_laws.csv`, `MST_correspondences.csv`, `MST_languages_weights.csv` |
| `dictionary/ai/` | the hand-written edition and `decisions.tsv` (rule E1) |
| `dictionary/scripts/` | the build pipeline; `README.md` there gives the order |

## 11. Changes against v0.1

| Item | v0.1 | v0.2 |
|---|---|---|
| Speaker weights (F1) | Öztürk program, undated | Ethnologue 2019 via Wikipedia |
| Voters (F10) | English and Russian columns voted with the Turkic languages | Turkic languages only |
| Blends (F7a) | kept when the mean score was high | replaced by the best attested form when less than 0.8 similar to every source word |
| Uzbek loans (F8a) | soft vote turned o into a (*dorojka* → *daracka*) | written as they are |
| Phrases (F11) | voted letter by letter (*I don't know* → *bilmiyrim*) | kind `phrase`, not voted, not used as evidence |
| Evidence pairs | word and MST form at least 0.45 similar, length difference up to 3 (Kazakh *ертең* → *er*) | at least 0.5 similar, length difference up to 2 |
| Grammar | draft inside the translator folder | section 5: 50 suffixes, pronoun paradigm, 42 function words |
| Editorial review | none | hand-written edition and rule E1; homonym list E2 |
| Lookup | lexicon, stem split, model | the teacher's analysis before the model |

## References

- B. R. Karimov, Sh. Sh. Mutalov. *Oʻrtaturk tili*. Tashkent, 1992; *Averaged Languages: An Attempt to Solve the World Language Problem*. Tashkent: Fan, 1993, 2nd ed. 2008.
- V. A. Mireev. *Öztürk Tili*. Shymkent, 2023. ISBN 978-601-7678-55-5. Program: https://github.com/AmbientLighter/Ortaturk
- Turkic Academy. *Declaration on Common Turkic Alphabet*. Baku, 11 September 2024.
- A. Savelyev, M. Robbeets. Bayesian phylolinguistics infers the internal structure and the time-depth of the Turkic language family. *Journal of Language Evolution* 5(1), 2020.
- Wikipedia. *List of Turkic languages*, table "Turkic languages by the number of speakers" (figures of 2019, citing Ethnologue, "Turkic", retrieved 18 August 2022). https://en.wikipedia.org/wiki/List_of_Turkic_languages
