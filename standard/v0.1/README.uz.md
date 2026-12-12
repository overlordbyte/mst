# Modern Standard Turkic (MST) — standart va lug'at, v0.1

2026-12-12 · 1-bosqich (lug'at). To'liq matn: `MST_standard_v0.1.md` (inglizcha).

## MST nima

MST — o'rtalashtirilgan turkiy til. Har bir so'z turkiy tillardagi mavjud so'zlardan qat'iy formula bilan hisoblanadi va faqat Umumiy turkiy alifboning 34 harfi bilan yoziladi. Usul Ortatürk (Karimov, Mutalov, 1992) va Öztürk (Mireev, 2023) sxemasining davomi.

## Asosiy qoidalar

1. **Alifbo.** Faqat `A B C Ç D E Ə F G Ğ H X I İ J K Q L M N Ñ O Ö P R S Ş T U Ū Ü V Y Z`. Kirill, arab yozuvi, milliy harflar, apostrof va digraflar yo'q.
2. **Formula (qo'sh ko'pchilik).** Har bir variant uchun `S = L + P`: L — shu variantni qo'llaydigan tillar ulushi, P — o'sha tillar so'zlashuvchilarining ulushi. Eng katta S g'olib. Formula so'zning har bir tovushiga va o'zak tanlashga qo'llanadi.
3. **Tarixiy qatlam.** Til ovozlarining 28% qismi tarixiy tillar va prototurkiy shaklga beriladi (Öztürk dasturidagi ulush).
4. **Singarmonizm.** Turkiy o'zaklarda unlilar bir qatordan; Q, Ğ orqa qator, K, G old qator unlilar bilan. O'zlashma o'zaklar ovoz bergan shaklida qoladi (*kitap*).
5. **Tovush qonunlari.** Turkiy o'zaklarda so'z boshida t-, k-/q-, b-; *č → ç, *š → ş, *ŋ → ñ, unlidan keyingi *d → y.
6. **Qo'shimchalar.** Har biri bitta shaklda (orqa/old varianti bilan): -lar/-ler, -nıñ/-niñ, -ğa/-ge, -nı/-ni, -da/-de, -dan/-den va boshqalar (`MST_suffixes.csv`).

## Raqamlar

- Lug'at yozuvlari: 63,529; noyob MST shakllari: 41,373; prototurkiy o'zaklar: 2,303; kontseptlar uchun asosiy so'zlar: 23,338.
- Datasetdagi so'z shakllari: 7,771,615 (205,795,758 so'z qo'llanishi). Har biriga MST shakli va ishonch darajasi berilgan:
  - A — lug'atda bor: 0.9% shakl, matnning 27.5% qismi;
  - B — lug'atdagi o'zak + model o'girgan qo'shimchalar (singarmonizm va qo'shimcha qoidalari qo'llangan): 18.2% shakl, matnning 30.6% qismi;
  - C — model natijasi, kamida 3 til bir xil shaklga keladi yoki natija lug'atdagi so'zga teng: 14.6% shakl, matnning 18.3% qismi;
  - D — faqat model: 64.6% shakl, matnning 23.3% qismi;
  - E — arab yozuvli (unlilari to'liq yozilmaydigan) manba: 1.6% shakl.
- Model aniqligi (o'qitishda ko'rilmagan turkiy o'zaklarda MST shaklini aynan topish): 55.9%. Shu sababli C va D darajalari lug'at yozuvi emas, taxmin.

## So'zni qanday topish

`mst_lookup.parquet` faylida `col` (til va yozuv, masalan `kaz_Cyrl`) va `word` bo'yicha qidiring:

```python
import duckdb
duckdb.sql("SELECT word, cta, mst, mst_primary, gloss_en, conf_class FROM 'mst_lookup.parquet' WHERE col = 'kaz_Cyrl' AND word = 'жұлдыз'").show()
```

`mst` — so'zning o'zining MST shakli, `mst_primary` — shu ma'no uchun MST dagi asosiy so'z (masalan qozoqcha *үлкен* → ülken, asosiy so'z: ulu).

## Hali qilinmagan ishlar

B darajada so'z morfologik tahlilsiz o'zak va qo'shimchaga bo'linadi, shuning uchun o'zak ba'zan xato tanlanadi va omonimlar ajratilmaydi; ona tili sohiblari va turkologlar tekshirmagan; grammatika (sintaksis, fe'l tizimi) hali yozilmagan; so'zlashuvchilar soni Öztürk dasturidan olingan va eskirgan.
