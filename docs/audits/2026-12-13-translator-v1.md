# Translator audit, student v1 against student v0 (2026-12-13)

The 82 inputs of the [first audit](2026-12-13-translator-v0.md) were run through student v1 (`python translator/eval/audit.py --model translator/student/v1`). 21 outputs changed. Outputs of v1 for all inputs: [`translator/eval/audit_v1.json`](../../translator/eval/audit_v1.json). The 8-bit model in the page gives exactly the same 82 outputs as the full model.

**Better:** the genitive of `sen` is `Seniñ` in Azerbaijani, Kazakh, Kyrgyz, Tatar, Bashkir, Turkmen and Crimean Tatar (was `Senin`, `Senniñ`, `Senini`, `Siniñ`); Uzbek Cyrillic `мактабга` → `mektepke` like the Latin spelling; Turkish `okuyorum` → `oquymın`; possessives in the long Turkish sentence (`başkantı`, `şehəri`, `Qurılğanından`); Kyrgyz `элестетет` → `elestetedi`; Turkmen `ýyldyza` → `yuldızğa`; Kumyk `школагъа` → `şkolağa`; Russian `как` stays `kak`. Outside the audit set: Uzbek `Mening ikkita kitobim bor.` → `Meniñ iki kitabım bar.` (the counting suffix no longer becomes `ikide`).

**Worse:** Turkish `Kitabı okuyorum` → `Kitabı` (a real accusative read as possessive; was `Kitapnı`); Kyrgyz `эсептелет` → `hesefteledi` (wrong stem); Azerbaijani `xatırladır` → `xatırlat` (ending lost); Crimean Tatar `satın` → `satıl`.

**Unchanged defects:** names and brands, Azerbaijani `adın nədir`, Chuvash, `Kitap — bilim bulağı.` → `…bolağı.` (MST text still not stable).

| Language | Input | v0 | v1 |
|---|---|---|---|
| uzn_Cyrl | Мен бугун мактабга бордим. | Men bügün maqtabğa bardım. | Men bügün mektepke bardım. |
| tur_Latn | Kitabı okuyorum ama çok zor. | Kitapnı oquydımın amma çoq zor. | Kitabı oquymın amma çoq zor. |
| azj_Latn | Sənin adın nədir? | Senin atnıñ nədir? | Seniñ atnıñ nədir? |
| kaz_Cyrl | Сенің атың кім? | Senniñ atıñ kim? | Seniñ atıñ kim? |
| kir_Cyrl | Сенин атың ким? | Senini atıñ kim? | Seniñ atıñ kim? |
| tat_Cyrl | Синең исемең ничек? | Senin isimiñ qanday? | Seniñ isimiñ qanday? |
| bak_Cyrl | Һинең исемең нисек? | Siniñ isimiñ qanday? | Seniñ isimiñ qanday? |
| tuk_Latn | Seniň adyň näme? | Senniñ adıñ ne? | Seniñ adıñ ne? |
| crh_Latn | Seniñ adıñ ne? | Senniñ atıñ ne? | Seniñ atıñ ne? |
| kum_Cyrl | Мен бугюн школагъа бардым. | Men bügün şqolağa bardım. | Men bügün şkolağa bardım. |
| rus | Привет, как дела? | Privet, qak dela? | Privet, kak dela? |
| uzn_Latn | Oʻzbekiston Markaziy Osiyoda joylashgan davlat boʻlib, uning poytaxti Toshkent shahridir.  | Özbekistan Merkezi Asiyada yaylaşqan dövlet bolıb, onıñ paytaxtı Taşkent şəhridir. Memleket əhalisi otuz beş m | Özbekistan Merkezi Asiyada yaylaşqan dövlet bolıp, onıñ paytaxtı Taşkent şəhridir. Memleket əhalisi otuz beş m |
| tur_Latn | Türkiye, Avrupa ile Asya arasında yer alan bir ülkedir ve başkenti Ankara'dır; en büyük şe | Türkiyə, Avropa belen Asiya arasında yer alañ bir ülkedir ve başkantnı Anqaradır; eñ büyük şehərni ise İstanbu | Türkiyə, Avropa belen Asiya arasında yer alañ bir ülkedir ve başkantı Anqaradır; eñ büyük şehəri ise İstanbuld |
| azj_Latn | Bu kapsula daha çox səmanı yarıb keçən ulduzu xatırladır. | Bu kapsula tağı çoq semanı yarıb keçen yuldızu xatırladır. | Bu kapsula tağı çoq samanı yarıb keçen yuldızu xatırlat. |
| kir_Cyrl | Капсула асмандагы учуп бараткан метеорду элестетет. | Kapsula asmandağı uçıp baratxan meteornı elestetet. | Kapsula asmandağı uçıp baratxan meteornı elestetedi. |
| tuk_Latn | Kapsula asmandan geçip barýan süýnýän ýyldyza gaty çalymdaş bolar. | Kapsula asmandan keçip barğan sünyan yuldıza qatı çalımdaş bolar. | Kapsula asmandan keçip barğan süngen yuldızğa qatı çalımdaş bolar. |
| crh_Latn | Kapsula kök yüzü boylâp uçıp tüşeyatqan bir yıldızğa beñzeycek. | Kapsula kök yüzi boylap uçıp tüşeyətken bir sıldızğa beñzeycek. | Kapsula kök yüzi boylap uçıp tüşeyetken bir sıldızğa beñzeycek. |
| tur_Latn | Kurulduğundan beri eBay'in yaptığı en büyük şirket satın alımı bu. | Qurılğanıñdan beri ebayin yapqannı eñ büyük şirket satnıñ alımnı bu. | Qurılğanından beri ebayin yapqanı eñ büyük şirket satnıñ alımnı bu. |
| azj_Latn | Bu, eBay-ın tarix boyu əldə etdiyi ən böyük mənfəət idi. | Bu, ebay-in tarix boynı elde ettiyi eñ büyük menfəət idi. | Bu, ebay-in tarix boyı elde ettiyi eñ büyük menfəət idi. |
| kir_Cyrl | eBay аркылуу сатылгандардын ичинен бул эң чоң нерсе болуп эсептелет. | ebay arqılı satılğanlarnıñ içinden bu eñ yoñ nərse bolıp eseptelet. | ebay arqılı satılğanlarnıñ içinden bu eñ yoñ nərse bolıp hesefteledi. |
| crh_Latn | Bu eBay tarihındaki satın alınğan eñ büyük şeydir. | Bu ebay tarixiñdegi satını alınğan eñ büyük şeydir. | Bu ebay tarixiñdegi satıl alınğan eñ büyük şeydir. |
