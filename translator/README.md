# Translator (stage 2, in progress)

Plan and targets: [`../ROADMAP.md`](../ROADMAP.md). This folder holds the working state of milestones M1 (grammar v0.2), M2 (the rule-based teacher) and the first pass through M3 and M4 (teacher output for the corpus, student model). Nothing here is a released version yet.

## Where it stands

| Converter | Convergence (T3) |
|---|---:|
| transliteration only | 23.4 |
| dictionary v0.1 lookup, word by word | 29.58 |
| teacher v0 | 31.29 |
| teacher v1 | 31.50 |
| teacher v2 (this folder) | **31.65** |

Convergence is the mean pairwise chrF between the MST outputs of the same sentence from ten languages (2,009 FLORES-200 sentences). In the teacher v1 run, 11.1% of running words came from the function-word table, 18.4% from the lexicon, 51.8% from morphological analysis (MST stem plus MST suffixes), 0.1% from lexical transfer and 18.6% fell back to the v0.1 lookup. Result file: [`eval/convergence_teacher_v1.json`](eval/convergence_teacher_v1.json).

What changed from v0 to v1: more tags have an MST form (evidential, ability, participles, verbal nouns, copula and question clitics); a lemma missing from the lexicon gets its stem from the neural normaliser instead of sending the whole word to the lookup; a strict lexical transfer table (542 words) replaces a word by the primary MST word of its meaning. A looser transfer table reached 32.01 but replaced words wrongly (Tatar `da`, Uyghur `bar`), so it was rejected.

What changed from v1 to v2 (2026-12-13, after the audit): case forms of the personal pronouns for eleven languages are in the function-word table, voted cell by cell and then levelled into one paradigm (`meniñ, maña, meni; seniñ, saña; onıñ, oña; bizniñ, bizge …`); when the best analysis contains a tag without an MST form, the next analysis is tried before falling back; the Turkish analyser puts the person of a verb into a copula clitic, and that person now goes onto the verb (`gidiyorum` → `ketemin`, was `ketedimin`); the Uzbek counting suffix is dropped (`ikkita` → `iki`, was `ikide`); converb readings win over whole-word readings (`boʻlib` → `bolıp`); Uzbek Cyrillic words take the result of their Latin spelling (`мактабга` → `mektepke`, was `maqtabğa`). In the word table the share of running words that fall back to the v0.1 lookup went from 24.6% to 23.8%. Result file: [`eval/convergence_teacher_v2.json`](eval/convergence_teacher_v2.json).

## How the teacher converts a word

1. Function word → its MST form from the table below.
2. Word in the voted lexicon → its lexicon form.
3. Otherwise the Apertium analyser gives lemma and tags (`gözlerini` → `göz<n><pl><px3sp><acc>`). The lemma is replaced by its MST stem, each tag by its MST suffix, and the word is generated with the rules below (`közlerini`).
4. A lemma that is in neither table gets its stem from the neural normaliser of dictionary v0.1.
5. If a tag has no MST form yet, the v0.1 lookup form is used.

## Grammar v0.2, draft decisions

Generation rules, each the majority pattern of the eleven literary languages:

- **Harmony.** A = a/e and I = ı/i follow the last vowel of the word built so far; Q = q/k and G = ğ/g follow it too.
- **Voicing.** Suffix-initial D and G are voiceless (t, q/k) after a voiceless consonant: *mektepte*, *kitapqa*. L and N do not change: *taşlar*, *kitapnı*.
- **Pronominal n.** After a third-person possessive the dative is -na, the locative -nda, the ablative -ndan: *közinde*.
- **Lenition.** In stems of two or more syllables final p, q, k become b, ğ, g before a vowel-initial suffix: *kitabı*.
- **After a vowel** a vowel-initial suffix loses its vowel (*bala-m*), third-person possessive is -sı, present is -y-.
- **Tenses.** Present-future -a (third person -adı), aorist -ar, definite past -dı, perfect -ğan, definite future -acaq, conditional -sa. Languages tag these differently, so the mapping from tag to tense depends on the branch (`teacher.py`, `cat`).

Function words (score = double-majority score of the winning root):

| Meaning | MST | Score | Forms voted on |
|---|---|---:|---|
| and | **ve** | 1.381 | tur:ve azj:və tuk:ve uzn:va uig:və kaz:jəne kir:cana tat:həm bak:həm crh:ve kaa:həm |
| or | **yaki** | 0.738 | tur:veya azj:ya tuk:ya uzn:yoki uig:yaki kaz:nemese kir:ce tat:yəki bak:yəki crh:ya kaa:yaki |
| but | **amma** | 0.961 | tur:ama azj:amma tuk:emma uzn:lekin uig:lekin kaz:biraq kir:biroq tat:ləkin bak:ləkin crh:amma kaa:biraq |
| because | **çünki** | 1.605 | tur:çünkü azj:çünki tuk:çünki uzn:çunki uig:çünki kaz:öytkeni kir:antkeni tat:çönki bak:sönki crh:çünki kaa:sebebi |
| if | **eger** | 2.0 | tur:eğer azj:əgər tuk:eger uzn:agar uig:əgər kaz:eger kir:eger tat:əgər bak:əgər crh:eger kaa:eger |
| also | **da** | 1.58 | tur:da azj:də tuk:da uzn:ham uig:mu kaz:da kir:da tat:da bak:da crh:da kaa:da |
| not | **degil** | 1.056 | tur:değil azj:deyil tuk:dəl uzn:emas uig:əməs kaz:emes kir:emes tat:tügel bak:tügel crh:degil kaa:emes |
| exists | **bar** | 2.0 | tur:var azj:var tuk:bar uzn:bor uig:bar kaz:bar kir:bar tat:bar bak:bar crh:bar kaa:bar |
| absent | **yoq** | 2.0 | tur:yoq azj:yox tuk:yoq uzn:yöq uig:yoq kaz:joq kir:coq tat:yuq bak:yuq crh:yoq kaa:joq |
| with | **belen** | 1.167 | tur:ile azj:ilə tuk:bilen uzn:bilan uig:bilən kaz:menen kir:menen tat:belən bak:menən crh:ile kaa:menen |
| for | **üçün** | 2.0 | tur:için azj:üçün tuk:üçin uzn:uçun uig:üçün kaz:üşin kir:üçün tat:öçen bak:ösön crh:içün kaa:uşın |
| like | **kibi** | 1.476 | tur:gibi azj:kimi tuk:yalı uzn:kabi uig:kəbi kaz:siyaqtı kir:sıyaqtuu tat:kebek bak:kevek crh:kibi kaa:sıyaqlı |
| after | **sonra** | 1.185 | tur:sonra azj:sonra tuk:soñ uzn:keyin uig:keyin kaz:keyin kir:kiyin tat:soñ bak:huñ crh:soñ kaa:keyin |
| before | **burun** | 0.549 | tur:önce azj:əvvəl tuk:öñ uzn:oldin uig:burun kaz:burın kir:murun tat:elek bak:elek crh:evel kaa:burın |
| until | **qadar** | 1.377 | tur:qadar azj:qədər tuk:çenli uzn:qadar uig:qədər kaz:deyin kir:çeyin tat:qadər bak:tiklem crh:qadar kaa:deyin |
| about | **haqqında** | 1.475 | tur:haqqında azj:haqqında tuk:haqında uzn:haqida uig:həqqidə kaz:turalı kir:cönündö tat:turında bak:turahında crh:aqqında kaa:haqqında |
| this | **bu** | 2.0 | tur:bu azj:bu tuk:bu uzn:bu uig:bu kaz:bul kir:bul tat:bu bak:bıl crh:bu kaa:bul |
| that | **o** | 1.253 | tur:o azj:o tuk:ol uzn:u uig:u kaz:ol kir:al tat:ul bak:ul crh:o kaa:ol |
| I | **men** | 2.0 | tur:ben azj:mən tuk:men uzn:men uig:mən kaz:men kir:men tat:min bak:min crh:men kaa:men |
| thou | **sen** | 2.0 | tur:sen azj:sən tuk:sen uzn:sen uig:sən kaz:sen kir:sen tat:sin bak:hin crh:sen kaa:sen |
| we | **biz** | 2.0 | tur:biz azj:biz tuk:biz uzn:biz uig:biz kaz:biz kir:biz tat:bez bak:bez crh:biz kaa:biz |
| you | **siz** | 1.546 | tur:siz azj:siz tuk:siz uzn:siz uig:silər kaz:sender kir:siler tat:sez bak:hez crh:siz kaa:siz |
| they | **olar** | 2.0 | tur:onlar azj:onlar tuk:olar uzn:ular uig:ular kaz:olar kir:alar tat:alar bak:ular crh:olar kaa:olar |
| who | **kim** | 2.0 | tur:kim azj:kim tuk:kim uzn:kim uig:kim kaz:kim kir:kim tat:kem bak:kem crh:kim kaa:kim |
| what | **ne** | 1.23 | tur:ne azj:nə tuk:nəme uzn:nima uig:nemə kaz:ne kir:emne tat:ni bak:nimə crh:ne kaa:ne |
| where | **qayda** | 2.0 | tur:nerede azj:harada tuk:nirede uzn:qayerda uig:nədə kaz:qayda kir:qayda tat:qayda bak:qayza crh:qayda kaa:qayda |
| when | **qaçan** | 2.0 | tuk:haçan uzn:qaçon uig:qaçan kaz:qaşan kir:qaçan tat:qayçan bak:qasan kaa:qaşan |
| how | **qanday** | 0.815 | tur:nasıl azj:necə tuk:nəhili uzn:qanday uig:qandaq kaz:qalay kir:qantip tat:niçek bak:nisek crh:nasıl kaa:qalay |
| which | **qaysı** | 2.0 | tur:hangi azj:hansı tuk:haysı uzn:qaysi uig:qaysi kaz:qaysı kir:qaysı tat:qaysı bak:qayhı crh:qaysı kaa:qaysı |
| all | **barlıq** | 1.039 | tur:bütün azj:bütün tuk:əhli uzn:barça uig:barliq kaz:barlıq kir:bardıq tat:barlıq bak:barlıq crh:bütün kaa:barlıq |
| every | **hər** | 2.0 | tur:her azj:hər tuk:her uzn:har uig:hər kaz:ər kir:ar tat:hər bak:hər crh:er kaa:hər |
| very | **çoq** | 0.739 | tur:çoq azj:çox tuk:örən uzn:cuda uig:bək kaz:öte kir:abdan tat:bik bak:bik crh:pek kaa:jüdə |
| most | **eñ** | 2.0 | tur:en azj:ən tuk:iñ uzn:eñ uig:əñ kaz:eñ kir:eñ tat:iñ bak:iñ crh:eñ kaa:eñ |
| only | **sadece** | 0.467 | tur:sadece azj:yalnız tuk:diñe uzn:faqat uig:pəqət kaz:tek kir:ğana tat:genə bak:genə crh:tek kaa:tek |
| now | **hazir** | 1.039 | tur:şimdi azj:indi tuk:indi uzn:hozir uig:hazir kaz:qazir kir:azır tat:xəzer bak:xəzer crh:şimdi kaa:həzir |
| today | **bügün** | 2.0 | tur:bugün azj:bugün uzn:bugun uig:bügün kaz:bügin kir:bügün tat:bügen bak:bögön crh:bugün kaa:bügin |
| self | **öz** | 1.533 | tur:kendi azj:öz tuk:öz uzn:öz uig:öz kaz:öz kir:öz tat:üz bak:üz crh:öz kaa:öz |
| was | **idi** | 1.778 | tur:idi azj:idi tuk:edi uzn:edi uig:idi kaz:edi kir:ele tat:ide bak:ine crh:edi kaa:edi |
| evidently | **eken** | 1.261 | tur:imiş azj:imiş tuk:eken uzn:ekan uig:ikən kaz:eken kir:eken tat:ikən bak:ikən crh:eken kaa:eken |

Suffixes (`voted` is the raw result of the vote; `MST` the form used, which differs only where the vote produced a form no language has):

| Tag | Voted | MST | conf | Forms voted on |
|---|---|---|---:|---|
| PL | lar | **-lAr** | 0.978 | tur:lar azj:lar tuk:lar uzn:lar uig:lar kaz:lar kir:lar tat:lar bak:lar crh:lar kaa:lar |
| GEN | nıñ | **-nIñ** | 0.674 | tur:ın azj:ın tuk:ıñ uzn:niñ uig:niñ kaz:nıñ kir:nın tat:nıñ bak:nıñ crh:nıñ kaa:nıñ |
| ACC | nı | **-nI** | 0.727 | tur:ı azj:ı tuk:ı uzn:ni uig:ni kaz:nı kir:nı tat:nı bak:nı crh:nı kaa:nı |
| DAT | ğa | **-GA** | 0.75 | tur:a azj:a tuk:a uzn:ğa uig:ğa kaz:ğa kir:ğa tat:ğa bak:ğa crh:ğa kaa:ğa |
| DAT.PX3 | na | **-nA** | 0.862 | tur:na azj:na tuk:na uzn:ga uig:ğa kaz:na kir:na tat:na bak:na crh:na kaa:na |
| DAT.PX12 | a | **-A** | 0.933 | tur:a azj:a tuk:a uzn:ga uig:ğa kaz:a kir:a tat:a bak:a crh:a kaa:a |
| LOC | da | **-DA** | 0.967 | tur:da azj:da tuk:da uzn:da uig:da kaz:da kir:da tat:da bak:da crh:da kaa:da |
| LOC.PX3 | nda | **-nDA** | 0.908 | tur:nda azj:nda tuk:nda uzn:da uig:da kaz:nda kir:nda tat:nda bak:nda crh:nda kaa:nda |
| ABL | dan | **-DAn** | 0.952 | tur:dan azj:dan tuk:dan uzn:dan uig:din kaz:dan kir:dan tat:dan bak:dan crh:dan kaa:dan |
| ABL.PX3 | ndan | **-nDAn** | 0.834 | tur:ndan azj:ndan tuk:ndan uzn:dan uig:din kaz:nan kir:nan tat:nnan bak:nan crh:ndan kaa:nan |
| PST | dı | **-DI** | 0.944 | tur:dı azj:dı tuk:dı uzn:di uig:di kaz:dı kir:dı tat:dı bak:dı crh:dı kaa:dı |
| PRF | ğan | **-GAn** | 0.587 | tur:mış azj:mış tuk:an uzn:ğan uig:ğan kaz:ğan kir:ğan tat:ğan bak:ğan crh:ğan kaa:ğan |
| PRS | a | **-A** | 0.487 | tur:ıyor azj:ır tuk:yar uzn:a uig:i kaz:a kir:a tat:a bak:a crh:a kaa:a |
| PRS.3 | ıda | **-AdI** | 0.344 | tur:ıyor azj:ır tuk:yar uzn:adi uig:idu kaz:adı kir:at tat:a bak:a crh:a kaa:adı |
| AOR | ar | **-Ar** | 0.911 | tur:ar azj:ar tuk:ar uzn:ar uig:ar kaz:ar kir:ar tat:ır bak:ır crh:ar kaa:ar |
| FUT | acaq | **-AcAQ** | 0.882 | tur:acaq azj:acaq tuk:caq uzn:acaq tat:açaq bak:asaq crh:acaq kaa:ajaq |
| COND | sa | **-sA** | 0.942 | tur:sa azj:sa tuk:sa uzn:sa uig:sa kaz:sa kir:sa tat:sa bak:ha crh:sa kaa:sa |
| CVB | ıp | **-Ip** | 0.809 | tur:ıp azj:ıb tuk:ıp uzn:ib uig:ip kaz:ıp kir:ıp tat:ıp bak:ıp crh:ıp kaa:ıp |
| VN | ma | **-mA** | 0.434 | tur:ma azj:ma tuk:ma uzn:iş uig:iş kaz:uv kir:uu tat:u bak:ıv crh:uv kaa:ıv |
| INF | maq | **-mAQ** | 0.679 | tur:maq azj:maq tuk:maq uzn:moq uig:maq kaz:uv kir:uu tat:ırğa bak:ırğa crh:maq kaa:ıv |
| AGT | ıcı | **-IcI** | 0.628 | tur:ıcı azj:ıcı tuk:ıcı uzn:uvçi uig:ğuçi kaz:uvşı kir:uuçu tat:uçı bak:ıvsı crh:ıcı kaa:ıvşı |
| IMP.2PL | ıñ | **-Iñ** | 0.672 | tur:ın azj:ın tuk:ıñ uzn:iñ uig:iñlar kaz:ıñdar kir:ğıla tat:ığız bak:ığız crh:ıñız kaa:ıñlar |
| IMP.3 | sın | **-sIn** | 0.936 | tur:sın azj:sın tuk:sın uzn:sin uig:sun kaz:sın kir:sın tat:sın bak:hın crh:sın kaa:sın |
| OPT.1SG | ayım | **-AyIm** | 0.714 | tur:ayım azj:ım tuk:ayın uzn:ay uig:ay kaz:ayın kir:ayın tat:ıym bak:ayım crh:ayım kaa:ayın |
| OPT.1PL | alıq | **-AyIQ** | 0.656 | tur:alım azj:aq tuk:alıñ uzn:aylik uig:ayli kaz:ayıq kir:alı tat:ıyq bak:ayıq crh:ayıq kaa:ayıq |
| P1SG | mın | **-mIn** | 0.57 | tur:ım azj:am tuk:ın uzn:man uig:mən kaz:mın kir:mın tat:mın bak:mın crh:ım kaa:man |
| P2SG | sın | **-sIn** | 0.712 | tur:sın azj:san tuk:sıñ uzn:san uig:sən kaz:sıñ kir:sıñ tat:sıñ bak:hıñ crh:sıñ kaa:sañ |
| P1PL | ız | **-mIz** | 0.843 | tur:ız azj:ıq tuk:ıs uzn:miz uig:miz kaz:mız kir:bız tat:bız bak:bız crh:mız kaa:mız |
| P2PL | sıız | **-sIz** | 0.796 | tur:sınız azj:sınız tuk:sıñız uzn:siz uig:silər kaz:sız kir:sıñar tat:sız bak:hığız crh:sız kaa:sız |

## Student v0 (first pass)

The teacher's result for every word form of tiers A, B, C and E is stored in [`data/words/`](data/words) (one Parquet file per language column: `word`, `mst`, `src`; 1,620,624 word forms). By running words, 50.0% come from morphological analysis, 17.7% from the lexicon, 7.6% from function words, 0.2% from transfer and 24.6% from the v0.1 lookup.

[`student/train.py`](student/train.py) builds the training pairs from this repository alone (each sentence of tiers A, B, C, E converted word by word with that table, plus the table itself as one-word examples), holds out the FLORES-200 rows, trains a character-level Transformer ([`student/model.py`](student/model.py); 6+6 layers, width 384, about 25 million parameters, no language tag in the input) and writes `mst_student.pt`, `config.json`, `eval.json` and `samples.txt`. `eval.json` reports rule compliance (T1), agreement with the teacher (chrF and exact match) and convergence (T3) for student and teacher on the same held-out sentences.

The student can only be as good as the teacher's text. What it adds is one model for every language and script, no language tag, and an answer for words the tables have never seen.

### Result of the first run (2026-12-12)

Three hours on two T4 GPUs (33,810 steps, 8 passes over the data, loss per character 4.21 → 1.09; the floor with label smoothing is about 1.04). Evaluated on 400 held-out FLORES-200 rows (4,342 sentences in 11 language–script columns); 18.4% of their running words never occurred in training.

| Measure | Value |
|---|---:|
| Letters inside the MST alphabet (T1) | 99.999% |
| Agreement with the teacher, chrF | 93.82 |
| Sentences identical to the teacher's | 31.6% |
| Convergence (T3), student | 32.30 |
| Convergence (T3), teacher, same rows | 32.15 |

Agreement with the teacher by language: Uzbek 97.4 · Tatar 97.1 · Turkish 96.9 · Azerbaijani 96.4 · Kazakh 95.9 · Bashkir 95.6 · Kyrgyz 94.1 · Crimean Tatar 92.3 · Turkmen 91.0 · Uyghur 89.2 · South Azerbaijani in Arabic script 86.1.

The student reproduces the teacher and is slightly more convergent than it. Its mistakes are therefore mostly the teacher's: Uzbek `ikkita` → `ikide`, Turkish `-iyor` forms (`gidiyorum` → `ketedimin`), Kazakh `кітапханаға` → `kitüpxanağa`. Files: [`student/v0/`](student/v0) (`mst_student.pt`, `config.json`, `eval.json`, `samples.txt`).

### Student v1 (2026-12-13)

Continued from v0 for two hours (21,965 steps) on the word table of teacher v2, with 6% of the sentences added as MST → MST copies. Same 400 held-out rows:

| Measure | v0 | v1 |
|---|---:|---:|
| Agreement with the teacher, chrF | 93.82 | 94.99 |
| Sentences identical to the teacher's | 31.6% | 39.9% |
| Convergence (T3), student | 32.30 | 32.46 |
| Convergence (T3), teacher, same rows | 32.15 | 32.31 |
| Letters inside the MST alphabet (T1) | 99.999% | 99.998% |

Agreement by language: Tatar 98.1 · Uzbek 98.0 · Turkish 97.8 · Azerbaijani 97.4 · Kazakh 97.1 · Bashkir 96.5 · Kyrgyz 96.0 · Crimean Tatar 93.5 · Turkmen 93.1 · Uyghur 91.2 · South Azerbaijani in Arabic script 86.3. (Each version is compared with its own teacher: v0 with teacher v1, v1 with teacher v2.)

Files: [`student/v1/`](student/v1). On the 82 audit inputs 22 outputs changed against v0 ([audit](../docs/audits/2026-12-13-translator-v1.md)): the pronoun forms are right in seven languages (`Seniñ`, `Maña`), Uzbek Cyrillic gives the same result as Latin, Turkish `okuyorum` → `oquymın`, Kyrgyz `элестетет` → `elestetedi`; four outputs got worse. **The site runs v1** since 2026-12-13.

### In the browser

[`index.html`](index.html) is the translator page of the site: <https://overlordbyte.github.io/mst/translator/>. `student/export_onnx.py` turns the model into two ONNX files (an encoder, and a decoder that is called once per character and reuses its earlier work) and checks that decoding with them gives the same text as PyTorch. The page uses the 8-bit version (27 MB instead of 106 MB; for v1, with signed per-channel quantisation, 66 of 70 test sentences and all 82 audit inputs are identical to the full model) with ONNX Runtime Web, which is vendored in `assets/vendor/onnxruntime-web/`. Measured in a headless browser on a two-core machine: 212 characters in 1.2 seconds.

Input written with a plain apostrophe (`bog'lari`) is rewritten to the letter used in the training text (`bogʻlari`) before translation; without that the model translates Uzbek noticeably worse (`O'zbekiston bog'lari juda go'zal` → `Özbekiston boğlari yuda közel` instead of `Özbekistan bağları çoq közel`).

## Not done yet

- Tags without an MST form: about 3% of running words; the most frequent are clitics, `prc_irre`, `gpr_impf`, `ger_abst`, `ger_pres`, `gpr_aor`.
- The teacher works word by word, so an ambiguous form gets one analysis regardless of context (Azerbaijani `ağacı`: accusative or possessive).
- Lexical transfer covers 542 words; most content words keep their own root.
- The Azerbaijani analyser covers 43% of running words, so Azerbaijani leans on the lookup.
- Tiers D and F of the collection are not in this repository yet, so the student trains on about 1.2 million sentences, not on the whole collection.
- Function words and suffix decisions have not been reviewed by native speakers.

## Run

```bash
pip install turkicnlp pyhfst
python3 teacher/analyse.py 50000      # morphological analyses of frequent word forms
python3 teacher/grammar.py            # function words and suffixes by vote
python3 teacher/teacher.py            # converts FLORES and prints convergence
python3 teacher/build_words.py        # teacher output for every word form -> data/words/
python3 student/train.py --hours 2.5 --out out     # GPU; --tiny for a CPU smoke test
```
