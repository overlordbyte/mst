#!/usr/bin/env python3
"""z_readme — README.md (o'zbekcha) va Excel "Oqing" varag'i uchun matn."""
import sys, os, json
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import *
T = pd.read_csv(f'{OUT}/tiers.csv'); L = pd.read_csv(f'{OUT}/languages.csv'); S = pd.read_csv(f'{OUT}/sources.csv'); C = pd.read_csv(f'{OUT}/nway_curve.csv')
W = json.load(open(f'{OUT}/stats_words.json')); ST = json.load(open(f'{OUT}/stats_sentences.json'))
n = lambda x: f'{int(x):,}'.replace(',', ' ')
tr = {r['tier']: r for _, r in T.iterrows()}
total = int(T['n'].sum()); multi = int(sum(r['n'] for t, r in tr.items() if t[0] in 'ABCDE')); human = int(sum(r['n'] for t, r in tr.items() if t[0] in 'ABC'))
nturk = len([c for c in ST['turkic_columns']]); niso = len({c.split('_')[0] for c in ST['turkic_columns']})
TD = {'A_gold_nway': ("Oltin N-way", "Inson (asosan professional) tarjimasi, tabiiy id bo'yicha hizalangan: FLORES-200, NTREX-128, X-WMT, Belebele, UDHR, SMOL, OLDI Seed, \"Kichkina shahzoda\"."),
      'B_multiway_human': ("Inson tarjimasi, ko'p tilli", "Kamida 2 ta turkiy til. Oyat/id bo'yicha (Qur'on, Bibliya, MASSIVE), havolalar bo'yicha (Tatoeba), yoki rus/ingliz tayanch gapi orqali bir necha korpusdan birlashtirilgan (TED, QED, Dilmash, boshqird/chuvash/tatar/saxa/tuva/xakas/qorachoy/oltoy–rus korpuslari)."),
      'C_localization': ("Dastur interfeysi satrlari", "GNOME, KDE, Ubuntu, translatewiki, tldr — ko'ngillilar lokalizatsiyasi; qisqa satrlar, 20+ tilgacha."),
      'D_mined': ("Avtomatik topilgan juftliklar (mined)", "NLLB va WikiMatrix: veb/Vikipediyadan LASER bilan avtomatik topilgan turkiy–turkiy gap juftliklari. Tarjima EMAS; `score` ustuni bo'yicha filtrlang."),
      'E_noisy_or_unverified': ("Shovqinli yoki tekshirilmagan", "OpenSubtitles (erkin subtitr tarjimasi), wikimedia (Content Translation), Sanatbek uz–kk (kelib chiqishi hujjatlashtirilmagan)."),
      'F_bitext_pivot': ("Ikki tilli (1 turkiy + rus/ingliz)", "Faqat bitta turkiy til va tayanch til. Kam resursli tillar (bak, chv, tat, sah, tyv, kjh, krc, alt, kaa) uchun asosiy hajm shu yerda.")}
PUBLIC = bool(os.environ.get('TPC_PUBLIC'))
if PUBLIC:   # ochiq reliz: faqat qayta tarqatsa bo'ladigan manbalar
    TD['A_gold_nway'] = ("Oltin N-way", "Inson tarjimasi, tabiiy id bo'yicha hizalangan: FLORES-200, NTREX-128, X-WMT, Belebele, UDHR, SMOL, OLDI Seed, SUMI.")
    TD['B_multiway_human'] = ("Inson tarjimasi, ko'p tilli", "Kamida 2 ta turkiy til: Tatoeba, MASSIVE, Dilmash, Lutfiy, bir xil ruscha yoki inglizcha gap orqali birlashtirilgan boshqird, chuvash, xakas, tuva, qoraqalpoq korpuslari.")
    TD['E_noisy_or_unverified'] = ("Shovqinli hizalanish", "Vikipediya Content Translation (OPUS wikimedia): gaplar hizalanishi bo'sh.")
    TD['F_bitext_pivot'] = ("Ikki tilli (1 turkiy + rus/ingliz)", "Faqat bitta turkiy til va tayanch til. Boshqird, chuvash, xakas, tuva, qoraqalpoq uchun asosiy hajm shu yerda.")
md = []
md.append('# Turkic Parallel Collection (TPC) v1.0\n')
md.append(f"Yig'ilgan sana: 2026-12-12. Ochiq manbalardagi turkiy parallel ma'lumotlar yagona sxemaga keltirilgan, tozalangan va sifat darajalariga ajratilgan to'plam.\n")
md.append(f"- **Jami qatorlar:** {n(total)} (gap/ibora/so'z birliklari)\n- **Kamida 2 ta turkiy tilli qatorlar:** {n(multi)}; shundan inson tarjimasi (A+B+C): {n(human)}\n- **Turkiy til ustunlari:** {nturk} ta ({niso} ta til, yozuv variantlari bilan) + 2 ta tayanch (ingliz, rus)\n- **So'z jadvallari:** {n(W['cognates_wiktionary']['rows'])} pra-turkiy kognat to'plami, {n(W['concepts']['rows'])} kontsept, {n(W['wiki_titles']['rows'])} Vikipediya sarlavhasi, {n(W['cognates_savelyev_transcription']['rows'])} kognat to'plami (transkripsiya)\n")
md.append("**Muhim haqiqat:** inson tarjimasidan iborat, barcha tillarda to'liq (bo'sh katagi yo'q) million qatorli N-way turkiy korpus mavjud emas. Shu sababli to'plam siyrak-keng jadval: har qatorda mavjud tillar to'ldirilgan, qolganlari bo'sh. Qat'iy N-way kesimni istalgan til to'plami uchun `dropna` bilan olasiz (pastdagi misol va `nway_curve.csv`).\n")
md.append('## Darajalar\n\n| Daraja | Nomi | Qatorlar | Gap | Ibora | So\'z | Tavsif |\n|---|---|---:|---:|---:|---:|---|')
for t, (nm, ds_) in TD.items():
    if t in tr: r = tr[t]; md.append(f"| `{t}` | {nm} | {n(r['n'])} | {n(r['sent'])} | {n(r['phr'])} | {n(r['wrd'])} | {ds_} |")
md.append("\nSifat tartibi: A > B > C > E > D. F — ko'p tilli emas, lekin kam resursli tillar uchun zarur.\n")
md.append("""## Fayllar

| Fayl | Mazmuni |
|---|---|
| `TPC_sentences_A_gold_nway.parquet` | A daraja |
| `TPC_sentences_B_multiway_human.parquet` | B daraja |
| `TPC_sentences_C_localization.parquet` | C daraja |
| `TPC_sentences_D_mined_part1of2.parquet`, `..._part2of2.parquet` | D daraja (ikki qism) |
| `TPC_sentences_E_noisy_or_unverified.parquet` | E daraja |
| `TPC_sentences_F_bitext_pivot_part1of4.parquet` … `part4of4` | F daraja (to'rt qism) |
| `TPC_words_cognates_wiktionary.parquet` | pra-turkiy ildiz → har tildagi refleks (Wiktionary) |
| `TPC_words_concepts.parquet` | inglizcha tushuncha → har tildagi so'z (Wiktionary tarjimalari, NorthEuraLex, GATITOS, CLDR) |
| `TPC_words_cognates_savelyev_transcription.parquet` | 254 tushuncha × 32 til, kognat sinflari (ilmiy transkripsiya) |
| `TPC_words_wiki_titles.parquet` | turkiy Vikipediyalar maqola sarlavhalari (atamalar, nomlar) |
| `TurkicParallel_Core.xlsx` | A va B gaplar + so'z varaqlari + ma'lumotnoma jadvallari |
| `TurkicParallel_Extended.xlsx` | C va E gaplar + Vikipediya sarlavhalari |
| `TPC_sources.csv`, `TPC_languages.csv`, `TPC_tiers.csv`, `TPC_nway_curve.csv`, `TPC_pair_cooccurrence_human.csv` | ma'lumotnoma jadvallari |
| `TPC_common_turkic_alphabet.md` | Umumiy turkiy alifbo (2024): 34 harfning aniq Unicode belgilari, IPA qiymatlari, manbalari |
| `TPC_pipeline_scripts.zip` | to'liq qayta quriladigan pipeline (Python + DuckDB) |

Bo'lingan fayllar bitta jadvalning qismlari: `pd.read_parquet` ga ro'yxat qilib yoki DuckDB'da `'TPC_sentences_F_*.parquet'` ko'rinishida birga o'qiladi. Excel bir varaqqa 1 048 576 qatordan ortiq sig'dirmaydi, shuning uchun D va F darajalar faqat Parquet'da.
""")
md.append("## Sxema (gaplar)\n\n| Ustun | Ma'nosi |\n|---|---|\n| `id` | barqaror identifikator (`manba:kalit` yoki mazmun xeshi) |\n| `tier` | sifat darajasi (yuqoridagi jadval) |\n| `source` | manba(lar); `+` bilan birlashtirilgan bo'lsa qator bir necha korpusdan yig'ilgan |\n| `domain` | soha |\n| `unit` | `sentence` / `phrase` / `word` |\n| `split` | `train`, `benchmark` (baholash to'plami), `benchmark_overlap` (benchmark gapi bilan kesishadi — test qilsangiz o'qitishdan chiqaring) |\n| `n_turkic`, `n_pivot` | qatordagi turkiy tillar va tayanch tillar soni |\n| `score` | faqat D darajada: mining bahosi |\n| `eng_Latn`, `rus_Cyrl` | tayanch tillar |\n| `xxx_Yyyy` | turkiy til ustuni: ISO 639-3 + yozuv (masalan `uzn_Latn`, `kaz_Cyrl`, `uig_Arab`) |\n")
md.append("## Til qamrovi (to'ldirilgan kataklar soni)\n")
tc = [c for c in L.columns if c[:2] in ('A_', 'B_', 'C_', 'D_', 'E_', 'F_')]
md.append('| Ustun | Til | Guruh | ' + ' | '.join(c[0] for c in tc) + ' | Jami |\n|---|---|---|' + '---:|' * (len(tc) + 1))
for _, r in L.iterrows(): md.append(f"| `{r['column']}` | {r['til']} | {r['branch']} | " + ' | '.join(n(r[c]) for c in tc) + f" | {n(r['total'])} |")
md.append("\n## Tillar soni va to'liq qatorlar muvozanati\n\nHar bir tillar soni (k) uchun to'liq qatorlari eng ko'p bo'lgan til to'plami (beam search). \"To'liq qator\" — tanlangan barcha tillarda bo'sh katagi yo'q qator. Hisob til darajasida: yozuv farqlanmaydi (masalan, o'zbekcha uchun `uzn_Latn` yoki `uzn_Cyrl` dan biri to'ldirilgan bo'lsa yetarli; Qur'on tarjimalarida o'zbekcha kirillda).\n")
for sc in C['scope'].unique():
    d = C[C.scope == sc]; md.append(f"**{sc}**\n\n| Tillar soni | To'liq qatorlar | Eng yaxshi til to'plami |\n|---:|---:|---|")
    for _, r in d.iterrows():
        if r['k_langs'] >= 2: md.append(f"| {r['k_langs']} | {n(r['complete_rows'])} | {r['langs']} |")
    md.append('')
md.append("## Manbalar\n\nTo'liq jadval: `sources.csv` (litsenziya, kelib chiqishi, hizalash usuli, havola).\n\n| Manba | Daraja | Qatorlar | Litsenziya |\n|---|---|---:|---|")
for _, r in S.iterrows(): md.append(f"| {r['source']} | {str(r['base_tier'])[0]} | {n(r['rows_in_collection'])} | {r['license']} |")
md.append("""
## Qanday yig'ilgan

1. **Tozalash:** Unicode NFC; boshqaruv belgilari va HTML qoldiqlari olib tashlangan; bo'shliqlar bir xillashtirilgan; o'zbek lotinida `oʻ gʻ` (U+02BB) va tutuq belgisi (U+02BC) yagona shaklga keltirilgan; arab yozuvida tatweel va presentation forms normalizatsiya qilingan; chuvash matnidagi lotin o'rinbosar harflar (ă ĕ ç ÿ) kirillga almashtirilgan.
2. **Yozuv bo'yicha yo'naltirish:** har bir matnning yozuvi (lotin/kirill/arab) aniqlanib, mos ustunga qo'yilgan. Hech qayerda transliteratsiya qilinmagan: `uzn_Cyrl` va `uzn_Latn` alohida ustunlar.
3. **Ko'p tilli qatorlarni yasash:** tabiiy kalitli manbalar (id, oyat, modda) to'g'ridan-to'g'ri birlashtirilgan. Juftlik korpuslari uchun: tugun = (til, normalizatsiya qilingan gap), qirra = hizalangan juftlik. Qirra faqat ikkala tomondan ko'pchilik (>= 50%) tarjima bo'lsa qoldirilgan; komponentlar cheklangan union-find bilan birlashtirilgan — bitta qatorda har til uchun faqat bitta gap bo'ladi.
4. **Filtrlar:** uzunlik nisbati; tarjima qilinmagan (aynan bir xil) kataklar; mojibake/U+FFFD; 2000 belgidan uzun matnlar; kirill/arab tilli manbalardagi lotincha qoldiqlar.
5. **Dublikatlar:** turkiy kataklarning normalizatsiya qilingan mazmuni bo'yicha; ustunlik yuqori darajaga beriladi.
6. **Benchmark gigiyenasi:** FLORES-200, NTREX-128, X-WMT, Belebele gaplari `split=benchmark`; boshqa darajalardagi ular bilan kesishgan qatorlar `benchmark_overlap`.

## Litsenziya va cheklovlar

Bu to'plam yagona litsenziyaga ega emas: har qator o'z manbasining shartlariga bo'ysunadi (`sources.csv`). Tijorat maqsadida ishlatishdan oldin quyidagilarni chiqarib tashlang yoki shartlarini tekshiring: Qur'on tarjimalari (notijorat), Bibliya (azj: BY-NC, tur: BY-ND), TED/QED (BY-NC-ND / tadqiqot), qorachoy-bolqor korpusi (BY-NC-SA), litsenziyasi ko'rsatilmagan manbalar. CC BY-SA manbalar (FLORES, NTREX, OLDI, Vikipediya) ShareAlike talab qiladi.

## Kiritilmagan manbalar

| Manba | Sabab |
|---|---|
| FLORES+ qo'shimcha tillari (chv, kaa, kjh, tyv, uzs) | Hugging Face'da gated — hisobingiz bilan shartlarni qabul qilib yuklab olishingiz kerak |
| KazParC (qozoq–turk–ingliz–rus, ~372 ming) | gated |
| QIRIM/crh-parallel-corpora | gated |
| TIL Corpus (train) | ichida JW300 bor (mualliflik huquqi sababli OPUS'dan olib tashlangan), manba satr darajasida ajratilmagan |
| CCMatrix, CCAligned, XLEnt | litsenziyasi noaniq / avtomatik; NLLB allaqachon D darajada |
| IBT Rossiya Injil tarjimalari | ochiq litsenziya tasdiqlanmagan |
| YaTURK-7lang | Yandex MT bilan yaratilgan sintetik ma'lumot (ichida FLORES+ ham bor) — sifat talabiga to'g'ri kelmaydi |
| Anadil so'z ro'yxatlari | sifati va litsenziyasi noaniq |
| OpenSubtitles en–tr, ru–tr; NLLB en/ru–X | faqat bitta turkiy til, o'n millionlab qator — bu to'plam maqsadidan tashqarida |

## Foydalanish

```python
import pandas as pd
df = pd.read_parquet('TPC_sentences_B_multiway_human.parquet')
# qat'iy N-way: tanlangan tillarning barchasida to'liq qatorlar
langs = ['tur_Latn', 'azj_Latn', 'kaz_Cyrl', 'tat_Cyrl']
nway = df.dropna(subset=langs)
# o'qitish uchun: benchmark va u bilan kesishgan qatorlarsiz
train = df[df['split'] == 'train']
# bo'lingan darajani birga o'qish
import glob
F = pd.concat(pd.read_parquet(p) for p in sorted(glob.glob('TPC_sentences_F_bitext_pivot_part*.parquet')))
```

```sql
-- DuckDB: barcha darajalar bo'yicha so'rov
SELECT tier, count(*) FROM read_parquet('TPC_sentences_*.parquet', union_by_name=true) WHERE uzn_Latn IS NOT NULL AND kaz_Cyrl IS NOT NULL GROUP BY 1;
```
""")
open(f'{OUT}/README.md', 'w', encoding='utf-8').write('\n'.join(md))
# Excel uchun qisqa matn
def lines(ext):
    out = [('h1', 'Turkic Parallel Collection (TPC) v1.0' + (' — ochiq reliz' if PUBLIC else '')), ('wrap', "Yig'ilgan sana: 2026-12-12. Ochiq manbalardagi turkiy parallel ma'lumotlar yagona sxemada. To'liq hujjat: README.md"), ('wrap', ''),
           ('h2', 'Bu ish kitobida'),]
    if not ext:
        out += [('wrap', "Gaplar_A_oltin — oltin N-way (inson tarjimasi, benchmark sifati)."), ('wrap', "Gaplar_B_inson — inson tarjimasi, kamida 2 ta turkiy til (gap va iboralar)."),
                ('wrap', "Sozlar_kognatlar — pra-turkiy ildiz va uning har bir tildagi refleksi (Wiktionary)."), ('wrap', "Sozlar_kontseptlar — inglizcha tushuncha va har tildagi so'z (Wiktionary tarjimalari, NorthEuraLex, GATITOS, CLDR)."),
                ('wrap', "Kognat_transkripsiya — Savelyev & Robbeets (2020): 254 tushuncha, 32 turkiy til, kognat sinflari; shakllar ilmiy transkripsiyada."),
                ('wrap', "Sozlar_korpusdan — A va B darajalardagi bir so'zli birliklar."), ('wrap', "Tillar, Manbalar, Statistika, Nway_egri_chiziq — ma'lumotnoma jadvallari (pipeline hisoblagan qiymatlar).")]
    else:
        out += [('wrap', "Gaplar_C_lokalizatsiya — dastur interfeysi satrlari (GNOME, KDE, Ubuntu, translatewiki)."), ('wrap', ("Gaplar_E_shovqinli — Vikipediya Content Translation (wikimedia): gaplar hizalanishi shovqinli." if PUBLIC else "Gaplar_E_shovqinli — OpenSubtitles, wikimedia, Sanatbek uz–kk: hizalanishi shovqinli yoki kelib chiqishi tekshirilmagan.")),
                ('wrap', "Atamalar_wiki — turkiy Vikipediyalar maqola sarlavhalari (Wikidata sitelinks), kamida 2 ta turkiy tilda.")]
    out += [('wrap', ''), ('h2', 'Ustunlar'), ('wrap', "id — barqaror identifikator; tier — sifat darajasi; source — manba (+ bilan birlashtirilgan bo'lsa bir necha korpusdan yig'ilgan); unit — sentence / phrase / word;"),
            ('wrap', "split — train / benchmark / benchmark_overlap; n_turkic — qatordagi turkiy tillar soni; til ustunlari — ISO 639-3 + yozuv (uzn_Latn, kaz_Cyrl, uig_Arab ...). Bo'sh katak = bu tilda tarjima yo'q."),
            ('wrap', ''), ('h2', 'Darajalar'),]
    for t, (nm, ds_) in TD.items():
        if t in tr: out.append(('wrap', f"{t} — {nm}: {n(tr[t]['n'])} qator. {ds_}"))
    out += [('wrap', ''), ('h2', 'Excel chegarasi'), ('wrap', "Bir varaqqa 1 048 576 qatordan ortiq sig'maydi. D (mined) va F (ikki tilli) darajalar millionlab qator bo'lgani uchun faqat Parquet fayllarda berilgan."),
            ('wrap', ''), ('h2', 'Litsenziya'), ('wrap', ("Yagona litsenziya yo'q: har qator o'z manbasining litsenziyasida qoladi (Manbalar varag'i, LICENSES.md). Bu ochiq relizga faqat qayta tarqatishga ochiq litsenziya bilan ruxsat bergan manbalar kirgan." if PUBLIC else
             "Yagona litsenziya yo'q: har qator o'z manbasining shartlariga bo'ysunadi (Manbalar varag'i / sources.csv). Notijorat cheklovli manbalar bor (Qur'on, Bibliya, TED, qorachoy-bolqor korpusi)."))]
    return out
json.dump({'core': lines(False), 'ext': lines(True)}, open(f'{OUT}/readme_lines.json', 'w'), ensure_ascii=False)
print(open(f'{OUT}/README.md', encoding='utf-8').read()[:1500])
