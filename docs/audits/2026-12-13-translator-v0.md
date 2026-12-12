# Translator audit, 2026-12-13 (student v0)

What was checked: the translator page <https://overlordbyte.github.io/mst/translator/> and the model behind it. The page was opened in a headless browser in three views (desktop light, desktop dark, phone dark) and 82 inputs were translated through the page itself: 39 everyday sentences in 17 language–script varieties, 18 awkward inputs (links, numbers, names, capitals, emoji, other languages), 3 sentences already in MST, 2 long texts, and 2 held-out FLORES sentences in 10 languages each. Every input and output is in [`2026-12-13-translator-v0-cases.md`](2026-12-13-translator-v0-cases.md); `python translator/eval/audit.py` reruns them against any model.

Nobody who speaks these languages natively has judged the outputs. The findings below are defects that are visible from the rules of MST itself (a form that contradicts the grammar draft, the same word coming out in two ways, a name that was changed).

## 1. Page: found and fixed the same day

| Finding | Fix |
|---|---|
| In dark mode the input box was white with near-white text and the output box light with light text: unreadable. Buttons and labels had fixed colours too. | All colours now come from the site's theme variables; checked in light and dark. |
| No link to the translator in the page's own navigation. | Added. |
| The output could only be selected by hand; no way to empty the input; no character count. | Copy and Clear buttons, a counter. |
| A translation started only on the button. | Translates 0.7 s after typing stops (can be switched off); the button and Ctrl+Enter still work. |
| Examples did not say which language they are in. | Each example carries its language. |
| Right-to-left input was laid out left-to-right. | The input box takes its direction from the text. |
| The input box had no programmatic label; status changes were not announced. | `label` for the input, `role="status"` on the status line, a named live region for the output. |

## 2. Input handling: found and fixed the same day

These are fixed in the page and in `translate_text()` of `translator/student/model.py`, which do the same steps.

| Input | Before | Now |
|---|---|---|
| `test@example.com`, `https://example.com/page?id=5` | `test@eksample.com`, `xttps://eksample.com/…` | kept as they are |
| `😀 Bugun bayram! 🎉` | emoji lost, a stray `A` at the end | `😀 Bügün bayram! 🎉` |
| Uyghur `سىزنىڭ ئىسمىڭىز نېمە؟` | `sizniñ isimiñiz ne؟` (no capital, Arabic question mark) | `Sizniñ isimiñiz ne?` |
| A full stop inside a link or a number ended the sentence | the link was cut in two | sentences end only at punctuation followed by a space |
| A sentence longer than 200 characters was cut at any space | Turkish `pek çok medeniyete` → `bek çoq çoq medeniyetke` (cut between `pek` and `çok`) | cut at a comma when there is one: `bek çoq medeniyetke` |
| Uzbek typed with a plain apostrophe | `O'zbekiston bog'lari juda go'zal` → `Özbekiston boğlari yuda közel` | `Özbekistan bağları çoq közel` |

## 3. What works

- "I went to school today" from Uzbek, Kazakh, Kyrgyz, Tatar, Bashkir, Uyghur, Crimean Tatar and Karakalpak gives the same sentence: `Men bügün mektepke bardım.` Turkish gives `Men bügün oqulğa kettim.` (another word for school), Turkmen `Men şu kün mektepke kettim.`
- A sentence mixing three scripts, `Men бүгін مەكتەپكە bardım.`, comes out as `Men bügün mektepke bardım.`
- Capitals, numbers, dates, phone numbers, brackets, quotation marks and paragraph breaks are kept.
- Speed in the page: median 4.8 ms per character (two-core test machine); a 300-character paragraph takes 1.5–2 seconds.

## 4. Translation defects, to be fixed in later versions

Each has an entry in [`../KNOWN_ISSUES.md`](../KNOWN_ISSUES.md).

| Issue | Examples (input → output) | Expected |
|---|---|---|
| B13 Pronoun forms | Kazakh `Сенің` → `Senniñ`; Turkmen `Seniň` → `Senniñ`; Bashkir `Һинең` → `Siniñ`; Tatar `Синең` → `Senin` | one form, `Seniñ` |
| B14 One language, two scripts | Uzbek `maktabga` → `mektepke`, but Cyrillic `мактабга` → `maqtabğa` | the same result |
| B5 Weak analysers | Azerbaijani `məktəbə` → `mektepe`; `Sənin adın nədir?` → `Senin atnıñ nədir?`; Gagauz `Bän büün şkolaya gittim.` → `Men büün şkolaya kettim.` | `mektepke`; `Seniñ atıñ ne?` |
| B12 Turkish verb forms, kinship words | `okuyorum` → `oquydımın`; `Annem` unchanged | present tense with the MST endings; `Anam` |
| B2 Possessive taken for accusative | Turkish `başkenti Ankara'dır` → `başkantnı Anqaradır`; `en büyük şehri` → `eñ büyük şehərni`; `gökyüzünde` → `köküzüñde` | possessive forms |
| B9 Names, brands, abbreviations | `Python` → `Pithon`; `GitHub'dan` → `Githubdan`; `eBay` → `ebay`, `ebey`, `ebaı`; `Абай Құнанбайұлы` → `Habay Qunanbayul`; `TBMM'de` → `Tbmmde`; `Кыргызстандын` → `Qırğızıstannıñ`; `Татарстанның` → `Tatarıstannıñ`; `Aşgabat` → `Aşqabad` | names unchanged apart from the alphabet; capitals kept |
| B18 MST text is not stable | `Kitap — bilim bulağı.` fed back in → `Kitap — bilim bolağı.` | unchanged |
| B19 Ordinary words wrong | Kyrgyz `«Китеп»` → `«Ketip»`; Kazakh `оқиды` → `oqruydı`; Turkish `yasa` → `yasqa`; Uzbek `nishonlanadi` → `nişanlaydı` (passive lost); `boʻlib` → `bolıb` but `borib` → `barıp` | `Kitap`; `oquydı`; `yasa`; `nişanlanadı`; `bolıp` |
| B20 Small and distant languages | Chuvash `Эпӗ паян шкула кайрӑм.` → `Min bayan şkulğa ketkenmin.`; Tuvan `школаже` → `şkolace`; Kumyk `школагъа` → `şqolağa` | needs rules for each language |
| B21 Kyrgyz third person | `элестетет` → `elestetet`, `эсептелет` → `eseptelet` | ending `-edi` |
| B22 Text that is not Turkic | English `how` → `hov`; Russian `как дела` → `qak dela` | recognise and leave alone |
| B1 Different words in different languages | the two FLORES sentences give ten different MST sentences each | one shared sentence; this is the main open problem |
| E3 8-bit model | `Сенин атың ким?` → `Senini atıñ kim?` in the browser, `Senin atıñ kim?` with full precision (1 of 40 everyday sentences differs) | no difference |
