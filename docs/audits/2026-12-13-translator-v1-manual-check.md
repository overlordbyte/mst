# Translator check by hand, student v1 (2026-12-13)

145 fresh inputs were typed into the live page <https://overlordbyte.github.io/mst/translator/> and every output was judged against the rules of MST: twelve everyday words in nine languages, five simple sentences in six languages, seven Uzbek sentences with different grammar. The judgements are the developer's (an AI assistant), not a native speaker's.

## Verdict

| Part | Score (of 5) | Why |
|---|:---:|---|
| Single common words | 4.5 | 97 of 108 come out in the one common form (`taş`, `köz`, `yuldız`, `beş`, `qız`, `yoq` from all nine languages, including Azerbaijani `daş`, Kazakh `жұлдыз`, Bashkir `йондоҙ`) |
| Uzbek sentences | 4.5 | six of seven fully right, including plural + possessive + case, conditional, negation, question particle |
| Kazakh, Kyrgyz, Tatar sentences | 3.5 | mostly right, but single bad errors: Kazakh `ертең` → `er`, `қызықты` → `qızıqtlı`, `жатырсың` → `jatırsın`; Kyrgyz `кызыктуу` → `qızıqluu` |
| Turkish, Azerbaijani sentences | 2.5 | Turkish verbs are converted (`sevemin`, `ketesin`, `kelecekmiz`), Azerbaijani ones are not (`sevirem`, `gedirsen`, `kelecegik`); `Bilmiyorum` → `Bilmiyrim`; `Hara` → `Qara` |
| The same sentence from six languages gives the same MST sentence | 2 | happens for simple sentences only (`Bu kitap çoq …`; `Men anamnı sevemin` from Uzbek and Tatar); question words and verb constructions stay different |

Overall about 3 of 5: a good normaliser of spelling and endings for Uzbek and the Kipchak languages, not yet a translator.

## Causes found

1. **A single word without context can belong to several languages.** Tatar `күз` is 'eye' (MST `köz`), Kazakh `күз` is 'autumn' (MST `küz`); the model answered `küz`. Kyrgyz `суу` → `susı` and `тоо` → `tavo`, Kazakh `бас` → `bas`, although the teacher has `su`, `tağ`, `baş` and the model gets them right inside a sentence (`Суу муздак.` → `Su buzlaq.`). The input has no language tag, so for a bare word the model guesses the language. → KNOWN_ISSUES B23.
2. **The lexicon contains blended forms for inflected words and phrases.** `Білмеймін`, `Bilmiyorum`, `Bilmirəm` all give `bilmiyrim`, Kazakh `ертең` gives `er`, `қызықты` gives `qızıqtlı`: these are lexicon entries in which the letter-by-letter vote mixed different grammatical forms. The teacher takes lexicon entries before analysing a word. → C8.
3. **Azerbaijani words mostly fall back to respelling** (`sevirəm`, `gedirsən`, `gələcəyik`, `hara` all have the source `fallback`). → B5.
4. **Suffixes that the teacher does not regularise**: Kyrgyz `-туу` (`qızıqluu`), Kazakh `жат-` keeps `j`, the Kipchak verbal noun becomes `-me` (`kelme`) while the Oghuz and Karluk infinitive becomes `-mek` (`kelmek`). → B24.
5. **Question words of direction are not in the function-word table** (`nereye`, `hara`, `qayerga`, `кая`). → B25.

## All inputs and outputs

### Words

| Meaning | tur | azj | uzn | kaz | kir | tat | bak | tuk | uig |
|---|---|---|---|---|---|---|---|---|---|
| water | su → su | su → su | suv → su | су → su | суу → susı | су → su | һыу → su | suw → su | سۇ → su |
| eye | göz → köz | göz → köz | koʻz → köz | көз → köz | көз → köz | күз → küz | күҙ → köz | göz → köz | كۆز → köz |
| stone | taş → taş | daş → taş | tosh → taş | тас → taş | таш → taş | таш → taş | таш → taş | daş → taş | تاش → taş |
| mountain | dağ → tağ | dağ → tağ | togʻ → tağ | тау → tağ | тоо → tavo | тау → tağ | тау → tağ | dag → dağ | تاغ → tağ |
| star | yıldız → yuldız | ulduz → yuldız | yulduz → yuldız | жұлдыз → yuldız | жылдыз → yuldız | йолдыз → yuldız | йондоҙ → yuldız | ýyldyz → yuldız | يۇلتۇز → yuldız |
| five | beş → beş | beş → beş | besh → beş | бес → beş | беш → beş | биш → beş | биш → beş | bäş → beş | بەش → beş |
| head | baş → baş | baş → baş | bosh → baş | бас → bas | баш → baş | баш → baş | баш → baş | baş → baş | باش → baş |
| girl | kız → qız | qız → qız | qiz → qız | қыз → qız | кыз → qız | кыз → qız | ҡыҙ → qız | gyz → qız | قىز → qız |
| to come | gelmek → kelmek | gəlmək → kelmek | kelmoq → kelmek | келу → kelme | келүү → kelme | килү → kelme | килеү → kelmek | gelmek → kelmek | كەلمەك → kelmek |
| not exist | yok → yoq | yox → yoq | yoʻq → yoq | жоқ → yoq | жок → yoq | юк → yoq | юҡ → yoq | ýok → yoq | يوق → yoq |
| new | yeni → yañı | yeni → yañı | yangi → yañı | жаңа → yañı | жаңы → yañı | яңа → yañı | яңы → yañı | täze → taza | يېڭى → yañı |
| good | iyi → igi | yaxşı → yaxşı | yaxshi → yaxşı | жақсы → yaxşı | жакшы → yaxşı | яхшы → yaxşı | яҡшы → yaxşı | gowy → qovu | ياخشى → yaxşı |

Uyghur outputs are shown in lower case; when this check was made the page still capitalised a single Uyghur word, which has been corrected.

### Sentences

| Group | Language | Input | Output |
|---|---|---|---|
| I love my mother | tur | Annemi seviyorum. | Annemni sevemin. |
| I love my mother | azj | Mən anamı sevirəm. | Men anamnı sevirem. |
| I love my mother | uzn | Men onamni sevaman. | Men anamnı sevemin. |
| I love my mother | kaz | Мен анамды жақсы көремін. | Men anamnı yaxşı köremin. |
| I love my mother | kir | Мен апамды жакшы көрөм. | Men apamnı yaxşı köremin. |
| I love my mother | tat | Мин әниемне яратам. | Men anamnı sevemin. |
| Where are you going | tur | Nereye gidiyorsun? | Nereye ketesin? |
| Where are you going | azj | Hara gedirsən? | Qara gedirsen? |
| Where are you going | uzn | Qayerga ketyapsan? | Qayerga ketesin? |
| Where are you going | kaz | Қайда бара жатырсың? | Qayda bara jatırsın? |
| Where are you going | kir | Кайда бара жатасың? | Qayda bara yatasın? |
| Where are you going | tat | Кая барасың? | Qaya barasın? |
| This book is very interesting | tur | Bu kitap çok ilginç. | Bu kitap çoq ilginç. |
| This book is very interesting | azj | Bu kitab çox maraqlıdır. | Bu kitap çoq maraqlıdır. |
| This book is very interesting | uzn | Bu kitob juda qiziqarli. | Bu kitap çoq qızıqarlı. |
| This book is very interesting | kaz | Бұл кітап өте қызықты. | Bu kitap çoq qızıqtlı. |
| This book is very interesting | kir | Бул китеп абдан кызыктуу. | Bu kitap çoq qızıqluu. |
| This book is very interesting | tat | Бу китап бик кызыклы. | Bu kitap çoq qızıqlı. |
| We will come tomorrow | tur | Yarın geleceğiz. | Yarın kelecekmiz. |
| We will come tomorrow | azj | Sabah gələcəyik. | Sabah kelecegik. |
| We will come tomorrow | uzn | Biz ertaga kelamiz. | Biz ertege kelemiz. |
| We will come tomorrow | kaz | Біз ертең келеміз. | Biz er kelemiz. |
| We will come tomorrow | kir | Биз эртең келебиз. | Biz erteñ kelemiz. |
| We will come tomorrow | tat | Без иртәгә киләбез. | Biz ertege kelemiz. |
| I don't know | tur | Bilmiyorum. | Bilmiyrim. |
| I don't know | azj | Bilmirəm. | Bilmiyrim. |
| I don't know | uzn | Bilmayman. | Bilmeymin. |
| I don't know | kaz | Білмеймін. | Bilmiyrim. |
| I don't know | kir | Билбейм. | Bilmeymin. |
| I don't know | tat | Белмим. | Bilmeyim. |
| uz grammar | uzn | Kitoblarimizni oldingizmi? | Kitaplarımıznı aldıñız mı? |
| uz grammar | uzn | U uyda emas. | O öyde degil. |
| uz grammar | uzn | Agar yomgʻir yogʻsa, biz bormaymiz. | Eger yağmur yağsa, biz barmaymız. |
| uz grammar | uzn | Men oʻqiyotgan kitob juda qalin. | Men oquyatan kitap çoq qalıñ. |
| uz grammar | uzn | Bolalar bogʻda oʻynayapti. | Balalar bağda oynaydı. |
| uz grammar | uzn | Ertaga havo sovuq boʻladi. | Ertege hava soğuq boladı. |
| uz grammar | uzn | Menga bir piyola choy bering. | Maña bir piyale çay beriñ. |
