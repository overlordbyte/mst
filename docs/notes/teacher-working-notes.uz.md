# Stage 2 working notes (translator) — keep in sync; read first after any context loss

## State on 2026-12-12 (evening, Tashkent)
- Repo `/home/claude/mst` (GitHub overlordbyte/mst, branch main, pushes work; releases/tags/Pages API are blocked for this session).
- Site is live: https://overlordbyte.github.io/mst/ (Pages from main root, `.nojekyll`). Full lookup via HTTP range reads of `dictionary/v0.1/lookup/<col>.parquet` (vendored hyparquet) verified live.
- ROADMAP.md in repo: targets T1–T5, milestones M0–M5. `translator/eval/` has convergence.py + coverage.py and baselines.
- User decisions: follow the order grammar v0.2 → teacher → synthetic corpus → student model; fully open licences (no NLLB weights); I may use his Chrome ("Browser 1 (Windows)", deviceId 0ac40e8a-3924-49ba-87d1-524644c4a914) for Kaggle.
- Kaggle account `abdurakhmon04`: signed in, GPU quota 0/30 h used, **phone NOT verified** (GPU + internet in notebooks need it; only the user can verify). Needed for M4.
- Still pending on the user: dataset release `tpc-v1.0.0` (7 assets), LICENSE for docs/scripts, volunteers for T4.

## Workspace
- `/home/claude/tt/mstd/` MST build scripts (translit.py, engine.py, goldlib.py, build_gold.py, morph.py, tagger.py, refine_lookup.py, build_release.py, build_site*.py …).
- `/home/claude/tt/mst_out/`: gold_entries.parquet, gold_pairs.parquet, tagger.pt, vocab/<col>.parquet (w,c), vocab_cta/, lookup_raw/, lookup_ref/<col>.parquet (final per-col lookup incl. mst, src), mst_lookup.parquet, suffixes.json, release/.
- `/home/claude/tt/teacher/`: coverage.py/json, convergence.py, convergence_v0.1.json, this file.
- Public dataset: `/home/claude/tt/public_out/parquet/{sentences,words}/`.

## Morphological analysers (works!)
- `pip install turkicnlp pyhfst` (the C++ `hfst` binding does not build on Python 3.13; pyhfst is pure Python and reads the files).
- `turkicnlp.download(lang, processors=['morph'])` puts files in `~/.turkicnlp/models/<lang>/<Script>/morph/apertium/`; use `<lang>.automorf.hfst` (not `*guess*`, not `@Script` variants). NEVER let download progress print to the tool output (redirect stdout/stderr) — it floods the context.
- turkicnlp codes: uzb (our uzn), aze (our azj); others equal ours.
- `tr = pyhfst.HfstInputStream(path).read(); tr.lookup(word)` → list of (analysis, weight), e.g. `ev<n><pl><px1pl><loc>`, `kel<v><iv><ifi><p3><sg>`, `koʻz<n><pl><px3sp><acc>`; spurious variants with `+e<cop>…`/`+i<cop>…` exist — drop them when a plain analysis exists. ~8k lookups/s.
- Coverage of running words (top 8k forms): tur 90, uzb 87, kaz 93, aze 43, tat 96, kir 90, uig 98, bak 89, tuk 59, crh 68, kaa 86, chv 93, sah 82, tyv 93, kjh 32, alt 31, gag 69, kum 70, nog 57, krc 77 (%).
- Shared tag set (Apertium Turkic): n v tv iv adj adv num prn pers dem post cnjcoo cnjadv itg ij · pl nom gen dat acc loc abl · px1sg px2sg px3sp px1pl px2pl px3pl · subst attr cop · aor ifi past imp neg pass coop · ger ger_impf ger_aor ger_past ger_inf · prc_perf prc_impf · p1 p2 p3 sg pl.

## Metric T3 (convergence)
- `python3 /home/claude/tt/teacher/convergence.py`: 2,009 FLORES rows, 10 languages, mean pairwise chrF. Baseline: transliteration only 23.4; MST v0.1 lookup 29.58. Best pair bak–tat 44.2; worst tur–uig 24.4.
- `measure(convert, rows)` takes `convert(col, [lowercased words]) -> [MST words]`; reuse it for the teacher.

## Teacher v1 design (M2)
1. analyse word → pick analysis: drop `+…<cop>` variants; prefer lemma that is in the gold lexicon and is frequent as a word in the corpus.
2. MST stem = gold lexicon form of the lemma (see how `refine_lookup.py` builds `gold`); else neural normaliser (`tagger.predict`).
3. MST suffixes = tag sequence → morphemes from the grammar table (M1), generated with R5/R6 harmony; after 3rd-person possessive the cases take pronominal n (dat -na, loc -nda, abl -ndan; acc stays -nı by vote).
4. Any analysis with an unmapped tag → fall back to the v0.1 lookup form.
5. Later: lexical transfer to `mst_primary` where the sense is safe; function-word table reviewed by hand.

## M1 grammar v0.2: decisions already computed by vote (v0.1 suffix table in mst_out/suffixes.json)
-lar/-ler, -nıñ, -ğa/-ge, -nı, -da, -dan, -ım, -ıñ, -ı/-sı, -ımız, -ıñız, -maq/-mek, -ma, -dı, -ğan/-gen, -ar/-er, -sa, -ıp, -çı, -lıq, -lı, -sız, -ıncı, -mı, -raq, 1sg -mın, 2sg -sın, 1pl -ız.
To add by vote: present-future (-a/-e +dı expected), future, imperative/optative persons, passive/causative/reciprocal/reflexive, converbs, participles, verbal nouns, copula forms (edi, eken, emes/degil), personal/demonstrative/interrogative pronouns with case forms, postpositions, conjunctions, numerals.

## Update 2026-12-12 ~21:40 Tashkent — M1 draft + teacher v0 done and pushed (commit 9dd7d67)
- `grammar.py`: FW (function words, 38 concepts, voted) + SUF (29 suffix votes) + `attach(stem, suf)` generator (A/I harmony, D/G voicing after voiceless, AFTER_V variants, lenition p/q/k→b/ğ/g in polysyllabic stems). Output `grammar_v0.2.json`.
  Voted function words: ve, yaki, amma, çünki, eger, da, degil, bar, yoq, belen, üçün, kibi, sonra, burun, qadar, haqqında, bu, o, men, sen, biz, siz, olar, kim, ne, qayda, qaçan, qanday, qaysı, barlıq, hər, çoq, eñ, sadece, hazir, bügün, öz, idi, eken.
- `analyse.py`: analyses of top 50k forms + FLORES words for 20 languages in `teacher/an/<col>.parquet` (word, freq, an = tab-joined analyses).
- `teacher.py`: class Teacher(cols, words); convert(col, word): FW → lexicon exact → analysis (pick by lemma frequency + in-lexicon + closed-class bonus; gen via tag table) → v0.1 lookup. Tense mapping by branch in `cat()`.
- Result: convergence 31.29 (lookup 29.58; translit 23.4). Sources: fw 11.1%, lexicon 18.5%, analysed 49.1%, fallback 21.3%.
- Top unmapped: stem (lemma not in lexicon/lookup) 3.4k, clitic 3.3k, prc_past 1.7k, ger_abst 1.5k, unk, prc_irre, gpr_impf, ger_pres, abil, prc1, gpr_aor, gpr_fut2, evid.
- Repo: `translator/README.md` (tables + rules), `translator/teacher/*.py`, `translator/grammar_v0.2_draft.json`, `translator/eval/*`; ROADMAP statuses updated.

## Next (in order of expected gain)
1. Lexical transfer: content word → `mst_primary` of its concept when safe (entry kind concept-variant with clear primary; skip polysemous). Biggest expected gain on T3.
2. Stem fallback through the neural normaliser for lemmas missing from the lexicon; map remaining frequent tags (prc_past, ger_abst, prc_irre, gpr_impf, ger_pres, abil, evid, clitics).
3. Azerbaijani: analyser covers 43% — try stem+suffix splitting with the Turkish-like suffix inventory or the `guesser` FST.
4. Write `standard/v0.2/` (document + tables) once tags ≥ 0.1% are covered; then M3 corpus generation (run analyses for the full vocabulary: ~7.7M forms at ~7k/s ≈ 20 min).
5. M4 needs the user's Kaggle phone verification.


## 2026-12-12 · teacher v1, so'z jadvali, student v0 (birinchi to'liq aylanish)

- teacher v1: T3 = 31.50 (v0 31.29; lookup 29.58; translit 23.4). Qat'iy leksik transfer (542 so'z), lug'atda yo'q lemma uchun neyron o'zak, ko'proq teg. Bo'sh transfer 32.01 berdi, lekin xato almashtirgani uchun rad etildi.
- `build_words.py` -> `teacher/words/<col>.parquet` (word, mst, src), A/B/C/E qatlamlari, 1,620,624 so'z shakli; repo: `translator/data/words/`.
- Student v0: `translator/student/{model.py, train.py}` — belgi darajasidagi Transformer (6+6, d=384, ~25M), til belgisisiz. Juftliklar repo ichidan quriladi: 1,194,714 gap + ~1.8M bir so'zli misol; FLORES (21,682 gap-katak) va faqat FLORESda uchraydigan so'zlar chetda. Lug'at 1,284 belgi. Korpusni qurish 26 s, kodlash 59 s.
- Kaggle: `abdurakhmon04/mst-student-v0`, Version 1, GPU T4 x2, `--hours 3.0`, 2026-12-12 da ishga tushirildi. Natija: /kaggle/working/{mst_student.pt, config.json, eval.json, samples.txt}.
- Ma'lum cheklov: o'qituvchi so'zma-so'z ishlaydi (az `ağacı` -> `ağaçnı`: tushum/egalik noaniqligi kontekstsiz hal bo'lmaydi).

Keyingi qadamlar: (1) Kaggle natijasini tekshirish: o'qituvchi bilan moslik (chrF, aniq moslik), T3 student vs teacher, ko'rilmagan so'zlar. (2) O'qituvchini yaxshilash: xaritalanmagan teglar (clitic, prc_irre, gpr_impf, ger_abst, ger_pres, gpr_aor), ozarbayjon tahlilchisi, kontekst bo'yicha tahlil tanlash. (3) Ko'p tilli qatorlar uchun ovoz berish bilan yagona MST gap (M3). (4) Brauzerda ishlaydigan tarjimon sahifasi (M5): ONNX yoki so'z jadvali + model.

## 2026-12-13 · student v0 natijasi, brauzer tarjimoni, data tarmog'i

- Kaggle Version 1 tugadi (11,196 s): 33,810 qadam, 8 davr, loss 1.087. 400 ta FLORES qatori (4,342 gap): o'qituvchi bilan moslik chrF 93.82, aniq moslik 31.55%, T3 student 32.30 / teacher 32.15, T1 99.999%, ko'rilmagan so'zlar 18.42%.
- Til bo'yicha moslik: uzn 97.4, tat 97.1, tur 96.9, azj 96.4, kaz 95.9, bak 95.6, kir 94.1, crh 92.3, tuk 91.0, uig 89.2, azb_Arab 86.1.
- Model repoda: translator/student/v0/ (mst_student.pt, config.json, eval.json, samples.txt, encoder.int8.onnx, decoder.int8.onnx). config.json sha256 (Kaggle'dagi asl): fa2bcbcd...9d94; keyin unga version/onnx_bytes/trained maydonlari qo'shildi.
- ONNX: to'liq 106 MB (logit farqi 1e-5, 67/67 bir xil), int8 27 MB (66/67 bir xil, 2.4 ms/belgi). Saytda int8. Jonli sahifa tekshirildi: https://overlordbyte.github.io/mst/translator/
- Apostrof: kirishda [oOgG]dan keyingi ' ’ ‘ ` ʼ -> ʻ (model.py normalise(), sahifada ham). Usiz "O'zbekiston bog'lari juda go'zal" -> "Özbekiston boğlari yuda közel".
- D va F qatlamlari: `data` tarmog'i, tpc-v1.0.0/ (36 parquet bo'lagi, 12,946,590 qator, manifest sha256; yangi klon bilan tekshirildi) + 2 ta Excel.
- Hujjatlar: docs/HANDBOOK.md, KNOWN_ISSUES.md, DECISIONS.md, CHANGELOG.md. translator/setup_workdir.py bilan o'qituvchi repodan qayta tiklanadi (T3 31.5 tasdiqlandi).

Keyingi ish tartibi (KNOWN_ISSUES): B3 (-ta va boshqa qo'shimchalar), B12 (turkcha -iyor), B4 (teglar), B7 (o'qitishda apostrof shovqini), keyin B1 (ko'p tilli qatorlar uchun yagona MST gap) va B11 (D/F so'z jadvali) bilan student v1.

## 2026-12-13 · tarjimon auditi

- Sahifa: qorong'i rejimda ranglar o'qib bo'lmas edi (qattiq yozilgan ranglar) -> sayt o'zgaruvchilari; Copy/Clear, hisoblagich, yozish paytida tarjima, misollarda til nomi. Foydalanuvchining Chrome'ida (qorong'i rejim) tekshirildi.
- Kirish ishlovi (sahifa va model.py translate_text bir xil): havola/email/emoji saqlanadi, arabcha tinish belgilari, bosh harf, gap bo'lish (nuqta havola ichida gapni tugatmaydi), uzun gap vergulda kesiladi.
- 82 ta holat: translator/eval/audit_2026-12-13.json, qayta ishga tushirish: translator/eval/audit.py. Hisobot: docs/audits/.
- Yangi kamchiliklar KNOWN_ISSUES ga yozildi: B13 (olmoshlar), B14 (ikki yozuv), B18 (MST barqaror emas), B19 (oddiy so'z xatolari), B20 (kichik tillar), B21 (qirg'izcha 3-shaxs), B22 (turkiy bo'lmagan matn); B2, B5, B9, B12 ga dalillar qo'shildi.
- Foydalanuvchi "paypoq" misolini olib tashlashni so'radi: sahifa va hujjatlarda "Kitob — bilim bulogʻi." ga almashtirildi.

## 2026-12-13 · teacher v2, student v1 ishga tushdi

- teacher v2: T3 31.65 (v1 31.50). Olmosh paradigmasi (FW ga 30 qator, 11 til, ovoz + tekislash), xaritalanmagan tegda keyingi tahlil, turkcha shaxs klitikasi, -ta sanoq qo'shimchasi, ravishdosh ustunligi, o'zbek kirill -> lotin jadvali, oxirgi b -> p (uzn/uig). So'z jadvali: fallback 23.8%.
- Sinab rad etilgan: so'zning o'zi lemma bo'lgan o'qilishga +1.5 (T3 31.61).
- Ochiq qolganlar: yasa -> yasqa, оқиды -> oqruydı, кітапхана -> kitüpxana (o'zak neyron taxmini), Annem.
- train.py: --init (oldingi modeldan davom), 6% MST -> MST nusxa.
- Kaggle: mst-student-v0 daftari, Version 2 (scriptVersionId=381950642), --init v0 --hours 2.0 --peak_lr 3e-4, commit 83ff8b9. Tugagach: natija -> translator/student/v1/, export_onnx --int8, audit.py --model v1, sahifada standart versiyani v1 ga o'tkazish (index.html: Q.get('v') || 'v0').

## 2026-12-13 · B1 bo'yicha birinchi tajriba (so'z almashtirishlarini parallel matndan topish)

- mine_transfer.py: >=3 tilli qatorlar (59,059), pivot + LCS langarlar, ustunlarda qo'sh ko'pchilik ovozi. Tilga xos 68 almashtirish: T3 31.70; tilsiz 118 ta: 31.81; asos 31.65. Xatolar bor (izle->iste, uig aral->ata, tur qapat->yap) -> qo'llanilmaydi (MINED=1 bilan yoqiladi).
- Birinchi urinish (2 tilli qatorlarda almashinuvlarni sanash + chastota bo'yicha til vazni) yomon chiqdi: şehər->qala (omograflar).
- Xulosa: ko'p tilli ma'lumot kam; keyingi g'oya — lug'atdagi variant->asosiy almashtirishni faqat parallel matnda bir-birining o'rnida ko'rilgan bo'lsa qabul qilish; avval omonimlar (yap) hal qilinsin.
- So'z jadvaliga `stem` ustuni qo'shildi. O'qituvchining standart natijasi o'zgarmagan (T3 31.65).
- Kaggle Version 2 natijasi tekshirilmadi: foydalanuvchining Windows brauzeri oflayn (faqat macOS brauzeri ulangan, u tanlanmagan). Yuklab olishga ruxsat ham hali berilmagan.

## 2026-12-13 · student v1 natijasi (Kaggle Version 2, 381950642)

- 7,629 s; 21,965 qadam, 5 davr, loss 1.0733. Moslik chrF 94.99 (v0 93.82), aniq moslik 39.91% (31.55%), T3 student 32.46 / teacher 32.31, T1 0.99998.
- Til bo'yicha: tat 98.1, uzn 98.0, tur 97.8, azj 97.4, kaz 97.1, bak 96.5, kir 96.0, crh 93.5, tuk 93.1, uig 91.2, azb_Arab 86.3.
- Natija macOS brauzeri orqali o'qildi (foydalanuvchi ruxsat berdi). Vaznlar hali repoda emas: qurilma ko'prigi Windows kompyuterga bog'langan va u oflayn; yuklab olishga aniq ruxsat ham yo'q. Fayllar kelgach: translator/student/v1/, export_onnx --int8, audit.py --model v1, index.html da standart v1.
