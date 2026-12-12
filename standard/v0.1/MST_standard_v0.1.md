# Modern Standard Turkic (MST) — Standard and Lexicon, v0.1

Status: first working draft · 2026-12-12 · Stage 1 of 2 (lexicon). Stage 2 is the translator.

MST is an averaged Turkic language. Every word is computed from the words the Turkic languages actually use, by a fixed formula, and written only with the 34 letters of the Common Turkic Alphabet. Nothing in this document was chosen by taste: where a choice had to be made, it is stated as a numbered rule or a parameter with its value.

## 1. Lineage

- **Ortatürk** (B. Karimov, Sh. Mutalov, Tashkent, 1992): an averaged language. For each unit, take the variant used by the majority of Turkic languages.
- **Öztürk** (V. Mireev, 2023; program `AmbientLighter/Ortaturk`): the same idea as a program. Words from up to 50 varieties (36 living, 14 historical) are written in one alphabet and compared letter by letter. A letter's score is the share of languages that have it plus the share of speakers those languages have (the "double majority"). The word's harmony class, back or front, is decided by the summed scores, and letters are brought into that class.
- **MST** keeps the double majority, the historical voters and the harmony rule. It changes five things: the alphabet is the 34-letter Common Turkic Alphabet; words are aligned automatically instead of by hand; all languages in the dataset vote (45 varieties); sound laws keep inherited stems regular; and a neural model extends the lexicon to every word form in the dataset.

## 2. Orthography

**R1. Alphabet.** MST uses exactly these 34 letters and no others:

`A B C Ç D E Ə F G Ğ H X I İ J K Q L M N Ñ O Ö P R S Ş T U Ū Ü V Y Z`

No Cyrillic, no Arabic script, no national letters (ä, ý, ň, ž, w, oʻ, gʻ, sh, ch), no apostrophes, no digraphs. Every MST form in the data files is checked against this set.

**R2. One letter, one sound.** Values follow the Declaration on the Common Turkic Alphabet (Baku, 11 September 2024): C [dʒ], Ç [tʃ], Ə [æ], Ğ [ɣ], X [χ], I [ɯ], İ [i], J [ʒ], Q [q], Ñ [ŋ], Ş [ʃ], Y [j]. Capital of ı is I; capital of i is İ.

**R3. What is not written.** Vowel length; the glottal stop (hamza, ayn, tutuq belgisi); palatalisation. [w] has no letter of its own and is written V. [ts] is written TS.

**R4. Ū.** The letter is part of the alphabet but no MST word in v0.1 contains it: the vowel it stands for in Kazakh corresponds to U in the vote.

**R5. Back and front consonants.** In inherited Turkic stems and in all suffixes, Q and Ğ stand with back vowels (a ı o u) and K and G with front vowels (ə e i ö ü). Loan stems keep the consonants the vote gives them (*gazeta*).

**R6. Vowel harmony.** An inherited stem has vowels of one class only. A suffix has a back form and a front form; the last vowel of the stem selects it. Loan stems keep their voted vowels (*kitap*), and suffixes follow the last vowel (*kitaplar*).

## 3. Formulas

**F1. Weights.** Each language ℓ has n(ℓ) speakers. The values are those of the Öztürk program (table in section 8), so MST results are comparable with it. Historical languages have n = 0. Script variants of one language are one voter; Northern and Southern Azerbaijani are one voter, and so are Northern and Southern Uzbek.

**F2. Score.** For an item attested in the set U of languages, a variant v used by the languages A(v) scores

    S(v) = L(v) + P(v),    L(v) = |A(v)| / |U|,    P(v) = Σ n(ℓ) over A(v)  /  Σ n(ℓ) over U

S runs from 0 to 2. The variant with the highest S wins.

**F3. Choice of sounds.** The words of a cognate set are transliterated into the Common Turkic Alphabet and aligned (Needleman–Wunsch with a sound-similarity table). F2 is applied at every position, with "no sound here" as one of the variants. The alignment is repeated once against the result.

**F4. Choice of root.** When languages use different roots for one meaning, the words are grouped into cognate classes and F2 is applied to the classes. The winning class gives the primary MST word; the others stay in the lexicon as ranked variants.

**F5. Historical layer.** In the Öztürk program 14 of 50 voters are historical languages, 28% of the language vote. MST gives the same 28% of L to history: attested historical languages in the set vote as languages, and the Proto-Turkic reconstruction, when there is one, takes the remainder.

**F6. Harmony preference.** The word's class is back if the summed scores of back sounds (a o u ı q ğ) exceed those of front sounds (ə e ö ü i k g), otherwise front. If the winning vowel at a position is of the other class and a vowel of the word's class is within 0.3 of it, that vowel is taken.

**F7. Attested form.** If the mean winning score is below 0.5 of the maximum and the result occurs in no language, the attested form with the highest similarity-weighted support replaces it (19 entries).

**F8. Uneven orthographies.** Uzbek and Uyghur spelling does not separate some vowels that the vote must separate. Their vote is split: Uzbek o → a 0.75, o 0.25; oʻ → o 0.5, ö 0.5; u → u/ü; i → i/ı; a → a 0.5, e 0.25, ə 0.25. Uyghur i → i 0.6, ı 0.4; ə → ə/e. Languages whose spelling has no q or ğ (Turkish, Kyrgyz, Altai, Tuvan, Nogai, Tatar Cyrillic, Turkmen, Gagauz) have k and g read as q and ğ next to back vowels.

**F9. Confidence.** `conf` of an entry is the mean of S(winner)/2 over its positions. `score_S` is the F2 score of its cognate class.

## 4. Sound laws for inherited stems

Applied after the vote to stems with a Proto-Turkic etymon (309 of 2,303 stems changed). They keep MST regular where a small or Oghuz-heavy cognate set would otherwise give an irregular form.

| Law | Proto-Turkic | MST | Vote result across all stems |
|---|---|---|---|
| SL1 | initial *t- | t-, never d- | t (100% of 314) |
| SL2 | initial *k- | k- / q-, never g- | k (98% of 199) ; q (94% of 279) |
| SL3 | initial *b- | b-, never v- or p- (m- stays where the vote gives it) | b (90% of 266) |
| SL4 | *č | ç | ç (78% of 192) |
| SL5 | *š, *ĺ | ş | ş (96% of 189) |
| SL6 | *ŋ | ñ | ñ (82% of 141) |
| SL7 | *d after a vowel | y | y (64% of 135) |

*ĺ, *ŕ and *ń are read in their Common Turkic values ş, z and y. The full table is `MST_sound_laws.csv`.

How the main languages reflect MST sounds in inherited stems (most frequent reflex and its share):

| MST | tur | azj | tuk | uzn | uig | kaz | kir | tat | bak | crh | kaa | sah | tyv | kjh | alt | chv |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| t- (initial) | d 51% | d 67% | d 57% | t 91% | t 88% | t 93% | t 94% | t 93% | t 95% | t 78% | t 91% | t 94% | d 61% | t 100% | t 99% | t 96% |
| k- (initial) | g 61% | g 52% | g 55% | k 94% | k 91% | k 99% | k 98% | k 98% | k 96% | k 89% | k 87% | k 98% | k 62% | k 100% | k 97% | k 95% |
| q- (initial) | q 94% | q 96% | g 94% | q 97% | q 94% | q 98% | q 100% | q 99% | q 99% | q 95% | q 94% | x 53% | q 65% | x 94% | q 100% | x 78% |
| b- (initial) | b 87% | b 88% | b 89% | b 90% | b 77% | b 88% | b 91% | b 89% | b 94% | b 88% | b 82% | b 95% | b 86% | p 95% | b 90% | p 98% |
| y- (initial) | y 98% | y 91% | y 96% | y 92% | y 96% | j 98% | c 98% | y 78% | y 100% | y 94% | j 93% | s 80% | ç 95% | ç 79% | c 97% | y 46% |
| s- (initial) | s 100% | s 99% | s 100% | s 98% | s 93% | s 95% | s 92% | s 97% | h 91% | s 98% | s 97% | ∅ 65% | s 95% | s 97% | s 91% | s 75% |
| ş | ş 96% | ş 97% | ş 95% | ş 100% | ş 97% | s 88% | ş 97% | ş 95% | ş 94% | ş 100% | s 93% | s 80% | ş 71% | s 72% | ş 64% | ş 44% |
| ç | ç 70% | ç 54% | ç 72% | ç 94% | ç 91% | ş 92% | ç 93% | ç 93% | s 92% | ç 76% | ş 91% | s 67% | ş 37% | s 51% | ç 86% | s 51% |
| ñ | n 95% | n 98% | ñ 96% | ñ 74% | ñ 81% | ñ 92% | ñ 83% | ñ 72% | ñ 76% | ñ 62% | ñ 62% | ñ 88% | ñ 80% | ñ 56% | ñ 89% | n 83% |
| ğ | ğ 65% | ğ 81% | ğ 80% | ğ 81% | ğ 77% | ğ 47% | ğ 60% | ğ 49% | ğ 53% | ğ 72% | v 54% | ∅ 37% | ğ 52% | ğ 58% | ğ 36% | v 37% |
| z | z 98% | z 98% | z 99% | z 96% | z 97% | z 95% | z 96% | z 99% | z 100% | z 100% | z 100% | s 64% | s 70% | s 83% | s 63% | r 68% |
| a | a 95% | a 92% | a 94% | o 56% | a 84% | a 94% | a 84% | a 92% | a 91% | a 98% | a 98% | a 83% | a 89% | a 98% | a 89% | a 48% |
| e | e 95% | ə 73% | e 81% | e 49% | ə 69% | e 85% | e 73% | i 48% | ə 42% | e 91% | e 88% | e 62% | e 92% | i 56% | e 82% | a 43% |
| o | o 93% | o 98% | o 96% | ö 90% | o 95% | o 85% | o 89% | u 88% | u 73% | o 93% | o 93% | o 96% | o 96% | o 98% | o 88% | ı 50% |
| ö | ö 91% | ö 95% | ö 97% | ö 78% | ö 88% | ö 83% | ö 94% | ü 83% | ü 71% | ö 76% | ö 84% | ö 88% | ö 93% | ö 96% | ö 77% | ü 33% |
| u | u 89% | u 90% | u 76% | u 76% | u 89% | u 57% | u 89% | o 46% | o 56% | u 88% | u 58% | u 84% | u 78% | u 62% | u 67% | ı 71% |
| ü | ü 90% | ü 82% | ü 78% | u 79% | ü 84% | ü 58% | ü 86% | ö 55% | ö 72% | ü 74% | ü 63% | ü 81% | ü 73% | ü 67% | ü 75% | i 62% |
| ı | ı 92% | ı 80% | ı 87% | i 90% | i 69% | ı 84% | ı 86% | ı 89% | ı 88% | ı 86% | ı 85% | ı 73% | ı 80% | ı 85% | ı 84% | ı 71% |
| i | i 85% | i 82% | i 76% | i 89% | i 81% | i 82% | i 70% | e 77% | e 78% | i 89% | i 83% | i 81% | i 77% | i 84% | i 69% | i 56% |

Full table: `MST_correspondences.csv`.

## 5. Suffixes

Each suffix was chosen by F2 and F3 from its forms in eleven literary languages. The front form follows from R6.

| Tag | Function | MST | conf | Forms voted on |
|---|---|---|---:|---|
| PL | plural | **-lar / -ler** | 0.978 | tur:lar azj:lar tuk:lar uzn:lar uig:lar kaz:lar kir:lar tat:lar bak:lar crh:lar kaa:lar |
| GEN | genitive | **-nıñ / -niñ** | 0.674 | tur:ın azj:ın tuk:ıñ uzn:niñ uig:niñ kaz:nıñ kir:nın tat:nıñ bak:nıñ crh:nıñ kaa:nıñ |
| DAT | dative | **-ğa / -ge** | 0.75 | tur:a azj:a tuk:a uzn:ğa uig:ğa kaz:ğa kir:ğa tat:ğa bak:ğa crh:ğa kaa:ğa |
| ACC | accusative | **-nı / -ni** | 0.727 | tur:ı azj:ı tuk:ı uzn:ni uig:ni kaz:nı kir:nı tat:nı bak:nı crh:nı kaa:nı |
| LOC | locative | **-da / -de** | 0.967 | tur:da azj:da tuk:da uzn:da uig:da kaz:da kir:da tat:da bak:da crh:da kaa:da |
| ABL | ablative | **-dan / -den** | 0.952 | tur:dan azj:dan tuk:dan uzn:dan uig:din kaz:dan kir:dan tat:dan bak:dan crh:dan kaa:dan |
| POSS.1SG | my | **-ım / -im** | 0.944 | tur:ım azj:ım tuk:ım uzn:im uig:im kaz:ım kir:ım tat:ım bak:ım crh:ım kaa:ım |
| POSS.2SG | your (sg.) | **-ıñ / -iñ** | 0.759 | tur:ın azj:ın tuk:ıñ uzn:iñ uig:iñ kaz:ıñ kir:ıñ tat:ıñ bak:ıñ crh:ıñ kaa:ıñ |
| POSS.3 | his/her/its (after consonant) | **-ı / -i** | 0.887 | tur:ı azj:ı tuk:ı uzn:i uig:i kaz:ı kir:ı tat:ı bak:ı crh:ı kaa:ı |
| POSS.3V | his/her/its (after vowel) | **-sı / -si** | 0.919 | tur:sı azj:sı tuk:sı uzn:si uig:si kaz:sı kir:sı tat:sı bak:hı crh:sı kaa:sı |
| POSS.1PL | our | **-ımız / -imiz** | 0.9 | tur:ımız azj:ımız tuk:ımız uzn:imiz uig:imiz kaz:ımız kir:ıbız tat:ıbız bak:ıbız crh:ımız kaa:ımız |
| POSS.2PL | your (pl.) | **-ıñız / -iñiz** | 0.766 | tur:ınız azj:ınız tuk:ıñız uzn:iñiz uig:iñlar kaz:ıñız kir:ıñar tat:ığız bak:ığız crh:ıñız kaa:ıñız |
| INF | infinitive | **-maq / -mek** | 0.679 | tur:maq azj:maq tuk:maq uzn:moq uig:maq kaz:uv kir:uu tat:u bak:ıv crh:maq kaa:ıv |
| NEG | verbal negation | **-ma / -me** | 0.936 | tur:ma azj:ma tuk:ma uzn:ma uig:ma kaz:ma kir:ba tat:ma bak:ma crh:ma kaa:ma |
| PST | definite past | **-dı / -di** | 0.944 | tur:dı azj:dı tuk:dı uzn:di uig:di kaz:dı kir:dı tat:dı bak:dı crh:dı kaa:dı |
| PTCP.PST | past participle / perfect | **-ğan / -gen** | 0.587 | tur:mış azj:mış tuk:an uzn:ğan uig:ğan kaz:ğan kir:ğan tat:ğan bak:ğan crh:ğan kaa:ğan |
| AOR | aorist | **-ar / -er** | 0.911 | tur:ar azj:ar tuk:ar uzn:ar uig:ar kaz:ar kir:ar tat:ır bak:ır crh:ar kaa:ar |
| COND | conditional | **-sa / -se** | 0.942 | tur:sa azj:sa tuk:sa uzn:sa uig:sa kaz:sa kir:sa tat:sa bak:ha crh:sa kaa:sa |
| CVB | converb | **-ıp / -ip** | 0.809 | tur:ıp azj:ıb tuk:ıp uzn:ib uig:ip kaz:ıp kir:ıp tat:ıp bak:ıp crh:ıp kaa:ıp |
| AGENT | agent noun (-er) | **-çı / -çi** | 0.71 | tur:cı azj:çı tuk:çı uzn:çi uig:çi kaz:şı kir:çı tat:çı bak:sı crh:cı kaa:şı |
| ABSTR | abstract noun (-ness) | **-lıq / -lik** | 0.918 | tur:lıq azj:lıq tuk:lıq uzn:lik uig:liq kaz:lıq kir:lıq tat:lıq bak:lıq crh:lıq kaa:lıq |
| ADJ | adjective "with" | **-lı / -li** | 0.913 | tur:lı azj:lı tuk:lı uzn:li uig:liq kaz:lı kir:luu tat:lı bak:lı crh:lı kaa:lı |
| PRIV | adjective "without" | **-sız / -siz** | 0.946 | tur:sız azj:sız tuk:sız uzn:siz uig:siz kaz:sız kir:sız tat:sız bak:hız crh:sız kaa:sız |
| ORD | ordinal | **-ıncı / -inci** | 0.814 | tur:ıncı azj:ıncı tuk:ıncı uzn:inçi uig:inçi kaz:ınşı kir:ınçı tat:ınçı bak:ınsı crh:ıncı kaa:ınşı |
| Q | question particle | **-mı / -mi** | 0.83 | tur:mı azj:mı tuk:mı uzn:mi uig:mu kaz:ma kir:bı tat:mı bak:mı crh:mı kaa:ma |
| COMP | comparative | **-raq / -rek** | 0.984 | azj:raq tuk:raq uzn:roq uig:raq kaz:ıraq kir:ıraaq tat:raq bak:raq crh:raq kaa:raq |
| 1SG | 1st person singular (predicate) | **-mın / -min** | 0.57 | tur:ım azj:am tuk:ın uzn:man uig:mən kaz:mın kir:mın tat:mın bak:mın crh:ım kaa:man |
| 2SG | 2nd person singular (predicate) | **-sın / -sin** | 0.712 | tur:sın azj:san tuk:sıñ uzn:san uig:sən kaz:sıñ kir:sıñ tat:sıñ bak:hıñ crh:sıñ kaa:sañ |
| 1PL | 1st person plural (predicate) | **-ız / -iz** | 0.843 | tur:ız azj:ıq tuk:ıs uzn:miz uig:miz kaz:mız kir:bız tat:bız bak:bız crh:mız kaa:mız |

MST writes one form per suffix. Assimilated variants such as Kazakh *-dar/-tar* or Kyrgyz *-dor/-tör* are not written. Rounding harmony in suffixes is not part of v0.1.

## 6. The lexicon

| | |
|---|---:|
| Entries | 63,529 |
| Distinct MST forms | 41,373 |
| Inherited stems with a Proto-Turkic etymon | 2,303 |
| Primary words for concepts | 23,338 |
| Ranked variants | 37,634 |
| Entries decided by a vote of two or more languages | 25,326 |
| Entries attested in one language only | 38,203 |
| Word–MST evidence pairs | 152,217 |

Sources: Proto-Turkic cognate sets and translation tables from Wiktionary, NorthEuraLex, GATITOS, Unicode CLDR, and the expert cognate classes of Savelyev & Robbeets (2020), all taken from the Turkic Parallel Collection.

Sample entries (forms shown in the Common Turkic Alphabet):

| Meaning | MST | Proto-Turkic | tur | azj | uzn | kaz | uig | tat | kir | tuk | conf |
|---|---|---|---|---|---|---|---|---|---|---|---:|
| one | **bir** | *bīr | bir | bir | bir | bir | bir | ber | bir | bir | 0.936 |
| two | **iki** | *ẹk(k)i | iki | iki | ikki | eki | ikki | ike | eki | iki | 0.803 |
| three | **üç** | *üč | üç | üç | uç | üş | üç | öç | üç | üç | 0.817 |
| five | **beş** | *bēlᶴ | beş | beş | beş | bes | bəş | biş | beş | bəş | 0.868 |
| ten | **on** | *ōn | on | on | ön | on | on | un | on | on | 0.945 |
| hundred | **yüz** | *yǖŕ | yüz | yüz | yuz | jüz | yüz | yöz | cüz | yüz | 0.825 |
| thousand | **miñ** | *bïŋ | bin | min | miñ | mıñ | miñ | meñ | miñ | müñ | 0.594 |
| water | **su** | *sub | su | su | suv | suv | su | su | suu | suv | 0.911 |
| stone | **taş** | *tālᶴ | taş | daş | toş | tas | taş | taş | taş | daş | 0.868 |
| mountain | **tağ** | *tāg | dağ | dağ | toğ | tav | tağ | tav | too | dağ | 0.745 |
| eye | **köz** | *köŕ | göz | göz | köz | köz | köz | küz | köz | göz | 0.812 |
| head | **baş** | *baĺč | baş | baş | boş | bas | baş | baş | baş | baş | 0.931 |
| hand | **qol** |  | el | əl | qöl | qol | qol | qul | qol |  | 0.659 |
| heart | **yürek** | *yürek | yürek | ürək | yurak | jürek | yürək | yörək | cürök | yürek | 0.829 |
| mother | **ana** | *änä | ana | ana | ona | ana | ana | əni | ene | ene | 0.731 |
| father | **ata** |  | ata | ata | ota | ata | ata | ata | ata |  | 0.931 |
| language | **til** |  | til | dil | til | til | til | tel | til | dil | 0.863 |
| road | **yol** | *yōl | yol | yol | yöl | jol | yol | yul | col | yol | 0.878 |
| star | **yuldız** | *yulduŕ | yıldız | ulduz | yulduz | juldız | yultuz | yoldız | cıldız | yıldız | 0.727 |
| moon | **ay** |  | ay | ay | oy | ay | ay | ay | ay | ay | 0.951 |
| day | **kün** |  | gün | gün | kun | kün | kün | kön | kün | gün | 0.795 |
| night | **keçe** | *kēče | gece | gecə | keça | keşe | keçə | kiçə | keçee | gice | 0.648 |
| year | **yıl** | *yïl | yıl | il | yil | jıl | yil | yıl | cıl | yıl | 0.81 |
| new | **yañı** | *yaŋï | yeni | yeni | yañi | jaña | yeñi | yaña | cañı | yañı | 0.586 |
| black | **qara** | *kara | qara | qara | qora | qara | qara | qara | qara | gara | 0.948 |
| white | **aq** | *āk | aq | ağ | oq | aq | aq | aq | aq | aq | 0.885 |
| green | **yaşıl** | *yāĺïl | yeşil | yaşıl | yaşil | jasıl | yeşil | yəşel | caşıl | yaşıl | 0.761 |
| gold | **altın** | *altun | altın | altun | oltin | altın | altun | altın | altın | altın | 0.91 |
| iron | **temir** |  | demir | dəmir | temir | temir | tömür | timer | temir | demir | 0.807 |
| fish | **balıq** | *bālïk | balıq | balıq | baliq | balıq | beliq | balıq | balıq | balıq | 0.93 |
| bird | **quş** | *kuš | quş | quş | quş | qus | quş | qoş | quş | guş | 0.878 |
| horse | **at** | *at | at | at | ot | at | at | at | at | at | 0.979 |
| book | **kitap** |  | kitap | kitab | kitob | kitap | kitab | kitap | kitep | kitap | 0.905 |
| school | **mektep** |  |  | məktəb | maktab | mektep | məktəp | məktəp | mektep | mekdep | 0.737 |
| world | **dünya** |  | dünya | dünya | dunyo | dünie | dunya | dönyə | düynö | dünyə | 0.805 |
| city | **şehər** |  | şehir | şəhər | şahar | şahar | şəhər | şəhər | şaar | şəher | 0.684 |
| friend | **dost** |  | dost | dost | döst | dos | dost | dus | dos | dost | 0.87 |
| love | **sevgi** |  | sevgi | sevgi | sevgi | süyis |  |  | süyüü | söygi | 0.718 |
| freedom | **azatlıq** |  | azatlıq | azadlıq | ozodlik | erkindik | ərkinlik | azatlıq | erkindik | azatlıq | 0.671 |
| history | **tarix** |  | tarih | tarix | tarix | tarix | tarix | tarix | tarıx | tarıh | 0.873 |
| word | **söz** | *söŕ | söz | söz | söz | söz | söz | süz | söz | söz | 0.926 |
| to come | **kel** | *kel- | gel | gəl | kel | kel | kəl | kil | kel | gel | 0.79 |
| to give | **ber** | *bēr- | ver | ver | ber | ber | bər | bir | ber | ber | 0.832 |
| to see | **kör** | *kör- | gör | gör | kör | kör | kör | kür | kör | gör | 0.826 |
| to know | **bil** | *bil- | bil | bil | bil | bil | bil | bel | bil | bil | 0.939 |

## 7. Covering every word of the dataset

1. **Vocabulary.** All word forms of the 41 Turkic language–script columns of the Turkic Parallel Collection (public release): 7,771,615 forms, 205,795,758 running words.
2. **Transliteration.** Every form is rewritten in the Common Turkic Alphabet by per-language rules (`translit.py`): Cyrillic, Latin and Arabic script.
3. **Parallel sentences.** In multi-way rows of tier A, word forms of different languages that normalise to the same consonant frame are voted on with F2 and F3 (48,106 word-form pairs).
4. **Model.** A character-level bidirectional GRU tagger takes the language and the transliterated word and outputs the MST form. It is trained on 84,630 word–MST pairs from the lexicon and from step 3.
5. **Lookup table.** Each form gets its MST form in this order: (a) the lexicon, if the word is there; (b) a lexicon stem plus the model's output for the rest of the word, where the split is the one whose remainder occurs with the most other words of that language, the remainder is harmonised to the stem (R5, R6), o/ö in it become a/e, and plural and locative/ablative take their single MST form; (c) the model. `mst` is the MST form of the word itself; `mst_primary` is the primary MST word for its meaning when the lexicon knows it (Kazakh *үлкен* → `mst` ülken, `mst_primary` ulu).

| Class | Meaning | Word forms | Share of forms | Share of running words |
|---|---|---:|---:|---:|
| A | the word is in the voted lexicon | 72,572 | 0.9% | 27.5% |
| B | a lexicon stem plus suffixes converted by the model and brought under R5, R6 and section 5 | 1,415,417 | 18.2% | 30.6% |
| C | model output on which three or more languages converge, or which equals a lexicon headword | 1,136,272 | 14.6% | 18.3% |
| D | model output only | 5,021,428 | 64.6% | 23.3% |
| E | Arabic-script abjad source: transliteration is approximate | 125,926 | 1.6% | 0.3% |

## 8. Evaluation

- **Cognate grouping** against the expert classes of Savelyev & Robbeets (254 concepts, 32 varieties): pairwise precision 0.946, recall 0.838 at the threshold used (0.36).
- **Model** on 2,032 word–MST pairs of inherited stems it never saw in training: exact MST form for 55.9% (copying the transliteration unchanged gives 37.6%; before step 3 was added, 54.3%). Chuvash and Sakha are far below the average, the Kipchak and Oghuz languages above it. Classes C and D of the lookup table are therefore estimates, not dictionary entries.
- **Inherited stems:** mean confidence 0.828; 100.0% harmonic.
- No native speaker or Turkologist has reviewed the entries.

Voters and weights (first 34 by weight; full list in `MST_languages_weights.csv`):

| Code | Language | Speakers, million | Historical | Entries voted in |
|---|---|---:|:---:|---:|
| `tur` | Turkish | 60 |  | 13,266 |
| `azj` | Azerbaijani | 29 |  | 12,451 |
| `uzn` | Uzbek | 28 |  | 10,040 |
| `kaz` | Kazakh | 14 |  | 10,048 |
| `uig` | Uyghur | 10 |  | 5,801 |
| `tuk` | Turkmen | 6 |  | 5,743 |
| `tat` | Tatar | 5.3 |  | 5,599 |
| `kir` | Kyrgyz | 5 |  | 8,451 |
| `bak` | Bashkir | 1.4 |  | 8,126 |
| `chv` | Chuvash | 1.3 |  | 3,697 |
| `kaa` | Karakalpak | 0.55 |  | 2,612 |
| `sah` | Sakha | 0.5 |  | 3,366 |
| `kum` | Kumyk | 0.45 |  | 1,292 |
| `crh` | Crimean Tatar | 0.4 |  | 3,747 |
| `kmz` | Khorasani Turkic | 0.4 |  | 7 |
| `nog` | Nogai | 0.4 |  | 1,006 |
| `krc` | Karachay-Balkar | 0.39 |  | 769 |
| `tyv` | Tuvan | 0.28 |  | 2,538 |
| `gag` | Gagauz | 0.23 |  | 1,042 |
| `kjh` | Khakas | 0.07 |  | 855 |
| `alt` | Southern Altai | 0.065 |  | 3,356 |
| `uum` | Urum | 0.06 |  | 183 |
| `slr` | Salar | 0.04 |  | 756 |
| `sty` | Siberian Tatar | 0.009611 |  | 67 |
| `cjs` | Shor | 0.008 |  | 675 |
| `clw` | Chulym | 0.00656 |  | 80 |
| `dlg` | Dolgan | 0.003425 |  | 525 |
| `klj` | Khalaj | 0.002 |  | 548 |
| `kim` | Tofa | 0.0003 |  | 313 |
| `ybe` | Western Yugur | 0.0002 |  | 339 |
| `kdr` | Karaim | 0.0001 |  | 502 |
| `jct` | Krymchak | 1e-05 |  | 59 |
| `atv` | Northern Altai | 0 |  | 1,036 |
| `bgx` | Balkan Gagauz | 0 |  | 1 |

## 9. Known limits of v0.1

- **Inflected forms.** Class B splits a word into a lexicon stem and a remainder without a morphological analyser. It can pick the wrong stem (Kyrgyz *балдар* 'children' is read as *bal* 'honey' + plural) and it cannot tell homonyms apart (Kazakh *бас* 'head' and 'press'). Of the suffix forms in section 5, only plural and locative/ablative are enforced.
- **Words outside inherited stems** have no sound laws applied, so a few Oghuz-only words keep g- or d- (*güzel*).
- **Cognate grouping** merges unrelated look-alikes in about one pair in twenty.
- **Arabic-script sources** other than Uyghur do not write all vowels; their MST forms (class E) are approximate.
- **Speaker numbers** are those of the Öztürk program and are dated; they are a parameter (`engine.py`, `SPK`).
- **Meaning.** Glosses come from the source tables. Senses are not disambiguated, and multi-word expressions are not included.
- **Grammar.** Section 5 lists suffix forms only. Syntax, the verb system and word formation rules are not specified yet.

## 10. Files

In the repository `overlordbyte/mst`:

| Path | Contents |
|---|---|
| `dictionary/v0.1/MST_lexicon.parquet` | all entries: `mst`, `pos`, `gloss_en`, `gloss_ru`, `proto_turkic`, `kind`, `rank`, `score_S`, `conf`, `n_lang`, `langs`, `harmonic`, `method`, `source`, `forms` (JSON: language → form in the Common Turkic Alphabet), `entry_id` |
| `dictionary/v0.1/MST_lexicon_core.csv` | inherited stems and primary concept words decided by a vote (17,834 rows) |
| `dictionary/v0.1/MST_evidence.parquet` | `lang`, `col`, `orig` (word in its own script), `cta`, `mst`, `entry_id`, `src` |
| `dictionary/v0.1/lookup/<lang>_<script>.parquet` | every word form of the dataset, one file per language and script: `word`, `mst`, `conf_class`, `mst_primary`, `gloss_en`, `cta`, `src` (lexicon, stem, model), `freq`, `p_model`, `n_support` |
| `standard/v0.1/` | this document and `MST_suffixes.csv`, `MST_sound_laws.csv`, `MST_correspondences.csv`, `MST_languages_weights.csv` |
| `dictionary/scripts/` | the build pipeline; `README.md` there gives the order |

## References

- B. R. Karimov, Sh. Sh. Mutalov. *Oʻrtaturk tili*. Tashkent, 1992; *Averaged Languages: An Attempt to Solve the World Language Problem*. Tashkent: Fan, 1993, 2nd ed. 2008.
- V. A. Mireev. *Öztürk Tili*. Shymkent, 2023. ISBN 978-601-7678-55-5. Program: https://github.com/AmbientLighter/Ortaturk
- Turkic Academy. *Declaration on Common Turkic Alphabet*. Baku, 11 September 2024.
- A. Savelyev, M. Robbeets. Bayesian phylolinguistics infers the internal structure and the time-depth of the Turkic language family. *Journal of Language Evolution* 5(1), 2020.
