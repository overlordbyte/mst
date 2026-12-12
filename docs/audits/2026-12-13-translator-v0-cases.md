# Translator audit, 2026-12-13: all cases

Model: student v0 (8-bit), run through the translator page in a headless browser. Machine-readable copy: [`translator/eval/audit_2026-12-13.json`](../../translator/eval/audit_2026-12-13.json). Findings: [`2026-12-13-translator-v0.md`](2026-12-13-translator-v0.md).

| Group | Language | Input | Output |
|---|---|---|---|
| everyday | uzn_Latn | Men bugun maktabga bordim. | Men bügün mektepke bardım. |
| everyday | uzn_Latn | Onam uyda non yopyapti. | Anam öyde nan yapadı. |
| everyday | uzn_Latn | Sizning ismingiz nima? | Sizniñ isimiñiz ne? |
| everyday | uzn_Latn | Toshkent — Oʻzbekistonning poytaxti. | Taşkent — Özbekistannıñ paytaxtı. |
| everyday | uzn_Latn | Kecha doʻstim bilan bozorga borib, 3 kilo olma oldik. | Keçe dostım belen bazarğa barıp, 3 kilo alma aldıq. |
| everyday | uzn_Cyrl | Мен бугун мактабга бордим. | Men bügün maqtabğa bardım. |
| everyday | uzn_Cyrl | Ўзбекистон — менинг ватаним. | Özbekistan — meniñ vatanım. |
| everyday | tur_Latn | Ben bugün okula gittim. | Men bügün oqulğa kettim. |
| everyday | tur_Latn | Annem evde ekmek pişiriyor. | Annem öyde ekmek pişiredi. |
| everyday | tur_Latn | Adınız ne? | Atıñız ne? |
| everyday | tur_Latn | İstanbul'da üç yıl yaşadım. | İstanbulda üç yıl yaşadım. |
| everyday | tur_Latn | Kitabı okuyorum ama çok zor. | Kitapnı oquydımın amma çoq zor. |
| everyday | azj_Latn | Mən bu gün məktəbə getdim. | Men bu kün mektepe kettim. |
| everyday | azj_Latn | Sənin adın nədir? | Senin atnıñ nədir? |
| everyday | azj_Latn | Bakı Azərbaycanın paytaxtıdır. | Baku Azerbaycanın paytaxtıdır. |
| everyday | kaz_Cyrl | Мен бүгін мектепке бардым. | Men bügün mektepke bardım. |
| everyday | kaz_Cyrl | Сенің атың кім? | Senniñ atıñ kim? |
| everyday | kaz_Cyrl | Алматы — Қазақстанның ең үлкен қаласы. | Almatı — Qazaxstannıñ eñ ülken qalası. |
| everyday | kir_Cyrl | Мен бүгүн мектепке бардым. | Men bügün mektepke bardım. |
| everyday | kir_Cyrl | Сенин атың ким? | Senini atıñ kim? |
| everyday | kir_Cyrl | Бишкек — Кыргызстандын борбору. | Bişkek — Qırğızıstannıñ borborı. |
| everyday | tat_Cyrl | Мин бүген мәктәпкә бардым. | Men bügün mektepke bardım. |
| everyday | tat_Cyrl | Синең исемең ничек? | Senin isimiñ qanday? |
| everyday | tat_Cyrl | Казан — Татарстанның башкаласы. | Qazan — Tatarıstannıñ başqalası. |
| everyday | bak_Cyrl | Мин бөгөн мәктәпкә барҙым. | Men bügün mektepke bardım. |
| everyday | bak_Cyrl | Һинең исемең нисек? | Siniñ isimiñ qanday? |
| everyday | tuk_Latn | Men şu gün mekdebe gitdim. | Men şu kün mektepke kettim. |
| everyday | tuk_Latn | Seniň adyň näme? | Senniñ adıñ ne? |
| everyday | tuk_Latn | Aşgabat Türkmenistanyň paýtagtydyr. | Aşqabad Türkmenistannıñ paytaxtıdır. |
| everyday | uig_Arab | مەن بۈگۈن مەكتەپكە باردىم. | Men bügün mektepke bardım. |
| everyday | uig_Arab | سىزنىڭ ئىسمىڭىز نېمە؟ | Sizniñ isimiñiz ne? |
| everyday | crh_Latn | Men bugün mektepke bardım. | Men bügün mektepke bardım. |
| everyday | crh_Latn | Seniñ adıñ ne? | Senniñ atıñ ne? |
| everyday | kaa_Latn | Men búgin mektepke bardım. | Men bügün mektepke bardım. |
| everyday | chv_Cyrl | Эпӗ паян шкула кайрӑм. | Min bayan şkulğa ketkenmin. |
| everyday | sah_Cyrl | Мин бүгүн оскуолаҕа бардым. | Men bügün oskolağa bardım. |
| everyday | tyv_Cyrl | Мен бөгүн школаже бардым. | Men bügün şkolace bardım. |
| everyday | gag_Latn | Bän büün şkolaya gittim. | Men büün şkolaya kettim. |
| everyday | kum_Cyrl | Мен бугюн школагъа бардым. | Men bügün şqolağa bardım. |
| robustness | uzn_Latn | Men Python dasturlash tilini oʻrganyapman va GitHub'dan foydalanaman. | Men Pithon dasturlaş tilini ögrenemin ve Githubdan faydalanamın. |
| robustness | uzn_Latn | Email: test@example.com, sayt: https://example.com/page?id=5 | Email: test@example.com, sayt: https://example.com/page?id=5 |
| robustness | uzn_Latn | SALOM DUNYO! BU KATTA HARFLAR BILAN YOZILGAN MATN. | SALAM DÜNYA! BU KATTA HARFLAR BELEN YAZILĞAN MATN. |
| robustness | uzn_Latn | Narxi 15 000 soʻm, chegirma 20%. | Narxı 15 000 som, çekirme 20%. |
| robustness | uzn_Latn | 😀 Bugun bayram! 🎉 | 😀 Bügün bayram! 🎉 |
| robustness | - | a | a |
| robustness | - | ? | ? |
| robustness | - |     |  |
| robustness | eng | Hello, how are you today? | Hello, hov are you today? |
| robustness | rus | Привет, как дела? | Privet, qak dela? |
| robustness | kaz_Cyrl | Абай Құнанбайұлы — қазақтың ұлы ақыны. | Habay Qunanbayul — qazaqnıñ ulu aqını. |
| robustness | uzn_Latn | Alisher Navoiy 1441-yilda Hirotda tugʻilgan. | Alişer Navai 1441-yılda Hiratta doğılğan. |
| robustness | kir_Cyrl | «Китеп» (2020) — "жакшы" [1]. | «Ketip» (2020) — "yaxşı" [1]. |
| robustness | mixed | Men бүгін مەكتەپكە bardım. | Men bügün mektepke bardım. |
| robustness | kaz_Cyrl | Мен компьютерде жұмыс істеймін, ал інім университетте оқиды. | Men kompyüterde yumuş işteymin, al inim universitette oqruydı. |
| robustness | tur_Latn | TBMM'de yeni yasa kabul edildi. | Tbmmde yañı yasqa qabul etildi. |
| robustness | uzn_Latn | 1) Birinchi band; 2) ikkinchi band. | 1) Birinçi band; 2) ikinçi band. |
| robustness | uzn_Latn | Soat 14:30 da uchrashamiz, +998 90 123-45-67. | Saat 14:30 de uçreşemiz, +998 90 123-45-67. |
| idempotence | mst | Bügün hava çoq yaxşı. | Bügün hava çoq yaxşı. |
| idempotence | mst | Kitap — bilim bulağı. | Kitap — bilim bolağı. |
| idempotence | mst | Men bügün mektepke bardım. | Men bügün mektepke bardım. |
| long | uzn_Latn | Oʻzbekiston Markaziy Osiyoda joylashgan davlat boʻlib, uning poytaxti Toshkent shahridir. Mamlakat aholisi oʻttiz besh milliondan ortiq. Oʻzbek tili davlat tili hisoblanadi. Samarqand, Buxoro va Xiva kabi qadimiy shaharlar butun dunyoga mashhur. ⏎  ⏎ Har yili minglab sayyohlar bu shaharlarni koʻrish uchun keladi. Bahorda Navroʻz bayrami keng nishonlanadi. | Özbekistan Merkezi Asiyada yaylaşqan dövlet bolıb, onıñ paytaxtı Taşkent şəhridir. Memleket əhalisi otuz beş milliondan artuq. Özbek tili dövlet tili hesaplanadı. Samarqand, Buxara ve Xive kibi qadim şehərler bütün dünyağa meşhur. ⏎  ⏎ Hər yılı miñleb seyyahlar bu şehərlerni görüş üçün keledi. Baharda Navruz bayramı keñ nişanlaydı. |
| long | tur_Latn | Türkiye, Avrupa ile Asya arasında yer alan bir ülkedir ve başkenti Ankara'dır; en büyük şehri ise İstanbul'dur, burada yaklaşık on altı milyon insan yaşamaktadır ve şehir tarih boyunca pek çok medeniyete ev sahipliği yapmıştır, bu yüzden her yıl milyonlarca turist tarafından ziyaret edilmektedir. | Türkiyə, Avropa belen Asiya arasında yer alañ bir ülkedir ve başkantnı Anqaradır; eñ büyük şehərni ise İstanbuldır, burada yaqlaşıq on altı milyen insan yaşamaqtadır ve şehər tarix boyunca bek çoq medeniyetke öy sahiblikni yapqandır, bu yüzden hər yıl milyenlerdey turist tarafından ziyarat etilmektedir. |
| parallel1 | tur_Latn | Kapsül gökyüzünde ilerlerken büyük ölçüde kayan bir yıldıza benzeyecek. | Qapsül köküzüñde ilerlerken büyük ölçüde qayañ bir yuldızğa menzeyecek. |
| parallel1 | azj_Latn | Bu kapsula daha çox səmanı yarıb keçən ulduzu xatırladır. | Bu kapsula tağı çoq semanı yarıb keçen yuldızu xatırladır. |
| parallel1 | uzn_Latn | Kapsula osmonda uchayotgan yulduzga juda ham oʻxshaydi. | Kapsula asmanda uçayatan yuldızğa çoq da oxşaydı. |
| parallel1 | kaz_Cyrl | Капсула аспанда өтетін аққан жұлдыз сияқты көрінеді. | Kapsula asmanda ötetin aqqan yuldız kibi köriledi. |
| parallel1 | kir_Cyrl | Капсула асмандагы учуп бараткан метеорду элестетет. | Kapsula asmandağı uçıp baratxan meteornı elestetet. |
| parallel1 | tat_Cyrl | Капсула күбрәк күктән очып төшкән йолдызга охшаячак. | Kapsula köprek kökten uçıp tüşken yuldızğa oxşayacaq. |
| parallel1 | bak_Cyrl | Капсула күк йөҙөнән осоп барған атылған йондоҙға бик оҡшаш буласаҡ. | Kapsula kök yüzinden uçp barğan atılğan yuldızğa çoq uqşaş bolacaq. |
| parallel1 | uig_Arab | بۇ كاپسۇل ئاسماندا ئۇچۇۋاتقان ئاقار يۇلتۇزغىلا ئوخشايدۇ. | Bu kapsul asmanda uçuvatan aqar yuldızğala oxşaydı. |
| parallel1 | tuk_Latn | Kapsula asmandan geçip barýan süýnýän ýyldyza gaty çalymdaş bolar. | Kapsula asmandan keçip barğan sünyan yuldıza qatı çalımdaş bolar. |
| parallel1 | crh_Latn | Kapsula kök yüzü boylâp uçıp tüşeyatqan bir yıldızğa beñzeycek. | Kapsula kök yüzi boylap uçıp tüşeyətken bir sıldızğa beñzeycek. |
| parallel2 | tur_Latn | Kurulduğundan beri eBay'in yaptığı en büyük şirket satın alımı bu. | Qurılğanıñdan beri ebayin yapqannı eñ büyük şirket satnıñ alımnı bu. |
| parallel2 | azj_Latn | Bu, eBay-ın tarix boyu əldə etdiyi ən böyük mənfəət idi. | Bu, ebay-in tarix boynı elde ettiyi eñ büyük menfəət idi. |
| parallel2 | uzn_Latn | Bu eBay tarixidagi eng yirik xariddir. | Bu ebey tarixindegi eñ iri xəriddir. |
| parallel2 | kaz_Cyrl | Бұл eBay тарихындағы ең үлкен сатып алу. | Bu ebay tarixindegi eñ ülken satıp alma. |
| parallel2 | kir_Cyrl | eBay аркылуу сатылгандардын ичинен бул эң чоң нерсе болуп эсептелет. | ebay arqılı satılğanlarnıñ içinden bu eñ yoñ nərse bolıp eseptelet. |
| parallel2 | tat_Cyrl | Бу eBay тарихында иң зур сатып алу. | Bu ebay tarixinde eñ zor satıp al. |
| parallel2 | bak_Cyrl | Был “eBay” тарихында иң ҙур һатып алыу. | Bu “ebay” tarixinde eñ zor satıp alma. |
| parallel2 | uig_Arab | بۇ eBay تارىخىدىكى ئەڭ چوڭ ئۆتكۈزۈۋېلىش ھېسابلىنىدۇ. | bu ebay tarixindegi eñ çoñ ötküzeveliş hesaplanadı. |
| parallel2 | tuk_Latn | Ol "eBay" kompaniýasynyň taryhyndaky iň uly satyn alyşdyr. | O "ebaı" kompaniyasınıñ tarixindegi eñ ulu satın alıştır. |
| parallel2 | crh_Latn | Bu eBay tarihındaki satın alınğan eñ büyük şeydir. | Bu ebay tarixiñdegi satını alınğan eñ büyük şeydir. |
