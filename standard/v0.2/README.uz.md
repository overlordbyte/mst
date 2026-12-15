# Modern Standard Turkic (MST) — standart va lug'at, v0.2

2026-12-15 · ikkinchi ishchi qoralama: lug'at va grammatika. To'liq matn: `MST_standard_v0.2.md` (inglizcha). v0.1 dan farqlar shu hujjatning 11-bo'limida.

## MST nima

MST — o'rtalashtirilgan turkiy til. Har bir so'z turkiy tillardagi mavjud so'zlardan qat'iy formula bilan hisoblanadi va faqat Umumiy turkiy alifboning 34 harfi bilan yoziladi. Usul Ortatürk (Karimov, Mutalov, 1992) va Öztürk (Mireev, 2023) sxemasining davomi.

## Asosiy qoidalar

1. **Alifbo.** Faqat `A B C Ç D E Ə F G Ğ H X I İ J K Q L M N Ñ O Ö P R S Ş T U Ū Ü V Y Z`. Kirill, arab yozuvi, milliy harflar, apostrof va digraflar yo'q.
2. **Formula (qo'sh ko'pchilik).** Har bir variant uchun `S = L + P`: L — shu variantni qo'llaydigan tillar ulushi, P — o'sha tillar so'zlashuvchilarining ulushi. Eng katta S g'olib. Formula so'zning har bir tovushiga va o'zak tanlashga qo'llanadi. Faqat turkiy tillar ovoz beradi; so'zlashuvchilar soni Ethnologue (2019) raqamlari.
3. **Tarixiy qatlam.** Til ovozlarining 28% qismi tarixiy tillar va prototurkiy shaklga beriladi (Öztürk dasturidagi ulush).
4. **Singarmonizm.** Turkiy o'zaklarda unlilar bir qatordan; Q, Ğ orqa qator, K, G old qator unlilar bilan. O'zlashma o'zaklar ovoz bergan shaklida qoladi (*kitap*).
5. **Tovush qonunlari.** Turkiy o'zaklarda so'z boshida t-, k-/q-, b-; *č → ç, *š → ş, *ŋ → ñ, unlidan keyingi *d → y.
6. **Grammatika.** 50 ta qo'shimcha, olmoshlar turlanishi va yordamchi so'zlar ovoz bilan tanlangan (standartning 5-bo'limi, `MST_grammar_v0.2.json`). Masalan: kitap + lAr+ImIz+DA = *kitaplarımızda*, öy + DAQI = *öydeki*, kel + mA+DIm = *kelmedim*, yaz + Il+GAn = *yazılğan*, bir + InçI = *birinçi*, köz + sIz = *közsiz*.
7. **Qo'lda yozilgan nashr.** `dictionary/ai/` dagi lug'at har bir so'zni sababi bilan hal qiladi; ovozdan farq qilgan qarorlari (`decisions.tsv`) lug'atga qo'llanadi.

## Raqamlar

- Lug'at yozuvlari: 61,721; noyob MST shakllari: 39,657; prototurkiy o'zaklar: 2,303; kontseptlar uchun asosiy so'zlar: 23,187; iboralar: 88.
- v0.1 bilan solishtirilgan 25,730 ta asosiy so'z va o'zakdan 1,585 tasi o'zgardi.
- Datasetdagi so'z shakllari: 7,771,615 (205,795,758 so'z qo'llanishi). Har biriga MST shakli va ishonch darajasi berilgan:
  - A — lug'atda bor: 0.9% shakl, matnning 25.8% qismi;
  - B — lug'atdagi o'zak + qo'shimchalar yoki tarjimon o'qituvchisining tahlili: 20.4% shakl, matnning 39.2% qismi;
  - C — model natijasi, kamida 3 til bir xil shaklga keladi yoki natija lug'atdagi so'zga teng: 14.3% shakl, matnning 15.8% qismi;
  - D — faqat model: 62.8% shakl, matnning 18.9% qismi;
  - E — arab yozuvli (unlilari to'liq yozilmaydigan) manba: 1.6% shakl.
- Model aniqligi (o'qitishda ko'rilmagan turkiy o'zaklarda MST shaklini aynan topish): 55.9%. Shu sababli C va D darajalari lug'at yozuvi emas, taxmin.

## So'zni qanday topish

`lookup/<til>_<yozuv>.parquet` fayllarida `word` bo'yicha qidiring:

```python
import duckdb
duckdb.sql("SELECT word, cta, mst, mst_primary, gloss_en, conf_class FROM 'dictionary/v0.2/lookup/kaz_Cyrl.parquet' WHERE word = 'жұлдыз'").show()
```

## Hali qilinmagan ishlar

Ona tili sohiblari va turkologlar tekshirmagan; bir xil yozilgan turli so'zlar (E2) belgilangan, lekin hal qilinmagan; so'z tartibi va zamonlarning qo'llanishi hali yozilmagan; arab yozuvli manbalarda unlilar taxminiy.
