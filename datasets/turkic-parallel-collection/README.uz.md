# Turkic Parallel Collection (TPC)

Turkiy tillar uchun ko'p tilli parallel gaplar va so'z jadvallari. Ochiq litsenziyali manbalardan yig'ilgan, yagona sxemaga keltirilgan va sifat darajalariga ajratilgan.

`v1.0.0` · yig'ilgan sana 2026-12-12 · 13,483,599 qator · 30 ta turkiy til, yozuv variantlari bilan 41 ustun · tayanch tillar: ingliz, rus

## Darajalar

| Daraja | Nomi | Qatorlar | Mazmuni |
|:---:|---|---:|---|
| **A** | Oltin N-way | 17,373 | Inson tarjimasi, tabiiy id bo'yicha hizalangan: FLORES-200, NTREX-128, X-WMT, Belebele, UDHR, SMOL, OLDI Seed, SUMI. Asosan baholash to'plamlari. |
| **B** | Inson tarjimasi, ko'p tilli | 228,505 | Kamida 2 ta turkiy til: Tatoeba, MASSIVE, Dilmash (qoraqalpoq–o'zbek), Lutfiy (o'zbek lotin–arab yozuvi), bir xil ruscha yoki inglizcha gap orqali birlashtirilgan boshqird, chuvash, xakas, tuva, qoraqalpoq korpuslari. |
| **C** | Interfeys satrlari | 84,951 | GNOME, KDE, Ubuntu, translatewiki, tldr-pages: qisqa satrlar, ko'ngillilar tarjimasi. |
| **D** | Avtomatik topilgan juftliklar | 6,044,772 | NLLB va WikiMatrix: avtomatik topilgan turkiy–turkiy gap juftliklari. Tarjima emas; `score` bo'yicha filtrlang. |
| **E** | Shovqinli hizalanish | 206,180 | Vikipediya Content Translation (OPUS wikimedia): mashina qoralamasi ustidan inson tahriri, gaplar hizalanishi bo'sh. |
| **F** | Ikki tilli | 6,901,818 | Bitta turkiy til va ingliz yoki rus. Boshqird, chuvash, xakas, tuva, qoraqalpoq uchun asosiy hajm shu yerda. |

- Kamida 2 ta turkiy tilli qatorlar: **6,581,781**; shundan inson tarjimasi (A–C): **330,829**.
- So'z jadvallari: **2,313** pra-turkiy kognat to'plami, **26,125** tushuncha, **389,228** Vikipediya sarlavhasi, **660** kognat sinfi (transkripsiyada).

## Jadval siyrak

Inson tarjimasidan iborat, barcha tillarda to'liq katta N-way turkiy korpus mavjud emas. Shuning uchun har qatorda manba qamragan tillar to'ldirilgan, qolganlari bo'sh. Qat'iy N-way kesim `dropna` bilan olinadi va tillar qo'shilgani sari tez kichrayadi (A+B darajalar):

| Tillar soni | To'liq qatorlar | Til to'plami |
|---:|---:|---|
| 2 | 92,133 | uzn kaa |
| 3 | 8,843 | uzn kaz kir |
| 4 | 8,790 | azj uzn kaz kir |
| 5 | 8,606 | tur azj uzn kaz kir |
| 6 | 4,450 | tur azj uzn kaz kir bak |
| 7 | 4,096 | tur azj tuk uzn kaz kir tat |
| 8 | 4,082 | tur azj tuk uzn uig kaz kir tat |
| 9 | 4,042 | tur azj tuk uzn uig kaz kir tat bak |
| 10 | 2,017 | tur azj tuk uzn uig kaz kir tat bak crh |
| 11 | 2,009 | tur azj azb tuk uzn uig kaz kir tat bak crh |
| 12 | 36 | tur azj tuk gag uzn uig kaz kir kaa tat sah tyv |
| 13 | 35 | tur azj tuk gag uzn uig kaz kir kaa tat crh sah tyv |
| 15 | 35 | tur azj tuk gag uzn uig kaz kir kaa tat crh sah tyv kjh alt |

## Ustunlar

`id`, `tier`, `source`, `domain`, `unit` (sentence / phrase / word), `split` (train / benchmark / benchmark_overlap), `n_turkic`, `n_pivot`, `score` (faqat D), `eng_Latn`, `rus_Cyrl` va til ustunlari (`uzn_Latn`, `kaz_Cyrl`, `uig_Arab` …). Matn hech qayerda transliteratsiya qilinmagan.

## Fayllar

Kichik fayllar shu papkada (`data/`), kattalari (D va F qatlamlari, Excel fayllari) shu reponing [`data` tarmog'ida](https://github.com/overlordbyte/mst/tree/data/tpc-v1.0.0) turadi. To'liq ro'yxat va foydalanish misollari: [`README.md`](README.md).

## Litsenziya

Yagona litsenziya yo'q: har qator o'z manbasining litsenziyasida qoladi ([`LICENSES.md`](LICENSES.md)). Bu relizga faqat qayta tarqatishga ochiq litsenziya bilan ruxsat bergan manbalar kirgan. Qur'on va Bibliya tarjimalarining bir qismi, TED/QED, OpenSubtitles, litsenziyasi ko'rsatilmagan korpuslar kiritilmagan; ro'yxati `README.md` da.

## Umumiy turkiy alifbo

[`docs/common-turkic-alphabet.md`](docs/common-turkic-alphabet.md): 34 harf, aniq Unicode belgilari va manbalari.
