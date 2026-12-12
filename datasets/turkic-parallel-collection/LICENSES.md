# Licences and attribution

The Turkic Parallel Collection is a compilation. It has no single licence: **each row is covered by the licence of the source named in its `source` column**. Rows merged from several sources (`A+B`) are covered by all of them.

- Licences are quoted as declared by each publisher on 2026-12-12. They were not independently verified.
- Changes made to the source texts: Unicode normalisation, removal of control characters and markup residue, whitespace normalisation, script-specific character fixes, filtering, deduplication and re-alignment into multi-way rows. No text was translated or transliterated.
- Share-alike sources (CC BY-SA) keep their share-alike condition.

## Sentence sources in this release

| Source | Tier | Rows | Licence | Origin | Link |
|---|:---:|---:|---|---|---|
| OLDI-Seed | A | 6,193 | CC BY-SA 4.0 | human translation (crh); LLM draft + human post-edit (kir) | https://huggingface.co/datasets/openlanguagedata/oldi_seed |
| Belebele | A | 4,340 | CC BY-SA 4.0 | human translation (en→X) | https://huggingface.co/datasets/facebook/belebele |
| FLORES-200 | A | 2,009 | CC BY-SA 4.0 | professional human translation (en→X) | https://github.com/facebookresearch/flores |
| NTREX-128 | A | 1,997 | CC BY-SA 4.0 | professional human translation (en→X) | https://github.com/MicrosoftTranslator/NTREX |
| SMOL | A | 1,688 | CC BY 4.0 | professional human translation (en→tyv, ru→kjh) | https://huggingface.co/datasets/google/smol |
| X-WMT | A | 1,000 | MIT (HF card) | professional + volunteer human translation of WMT20 en-ru test | https://github.com/turkic-interlingua/til-mt |
| SUMI-prompts | A | 124 | CC BY 4.0 | human translation (only cells marked as human-written are used) | https://huggingface.co/datasets/averoo/sumi |
| UDHR | A | 31 | Public domain (UN OHCHR; Unicode UDHR project) | official/human translations | https://github.com/unicode-org/udhr |
| alexantonov-chv-rus | B | 1,381,962 | CC0 1.0 | human translations (books, news, laws) | https://huggingface.co/datasets/alexantonov/chuvash_russian_parallel |
| AigizK-bak-rus | B | 1,183,586 | CC BY 4.0 | human translations (books, news, wiki) | https://huggingface.co/datasets/AigizK/bashkir-russian-parallel-corpora |
| ChuBiCo | B | 996,811 | CC0 1.0 | human translations (Chuvash Bilingual Corpus) | https://opus.nlpl.eu/ChuBiCo |
| Tatoeba | B | 679,791 | CC BY 2.0 FR (some sentences CC0) | community human translation | https://tatoeba.org/downloads |
| adeshkin-kjh-rus | B | 211,078 | CC BY 4.0 | human translations (aggregated sources) | https://huggingface.co/datasets/adeshkin/khakas-russian-parallel-corpus |
| Agisight-tyv-rus | B | 205,187 | CC BY 4.0 | human translations + dictionary entries | https://huggingface.co/datasets/Agisight/tyv-rus-200k |
| Dilmash | B | 201,286 | MIT | human translations (Tahrirchi) | https://huggingface.co/datasets/tahrirchi/dilmash |
| alexantonov-chv-eng | B | 180,701 | CC0 1.0 | human translations | https://huggingface.co/datasets/alexantonov/chuvash_english_parallel |
| bekan-kaa-eng | B | 47,972 | MIT | provenance not fully documented | https://huggingface.co/datasets/bekan/english_karakalpak_parallel_corpus_v10 |
| Lutfiy | B | 39,315 | MIT | script conversion uzn_Latn → uzs_Arab (Tahrirchi) | https://huggingface.co/datasets/tahrirchi/lutfiy |
| eBible | B | 30,325 | Uyghur: CC BY-SA; English WEB and Russian Synodal: public domain | published human translations | https://github.com/BibleNLP/ebible |
| Agisight-tyv-rus-50k | B | 29,439 | CC BY-SA 4.0 | human translations | https://huggingface.co/datasets/Agisight/tyvan-russian-parallel-50k |
| MASSIVE | B | 16,221 | CC BY 4.0 | professional human localization (en→X) | https://huggingface.co/datasets/AmazonScience/massive |
| failed09-bak-rus-phrasebooks | B | 2,953 | CDLA-Permissive-2.0 | human (published phrasebooks) | https://huggingface.co/datasets/failed09/bashkir-multilingual-phrasebooks |
| ELRC-wikipedia_health | B | 2,445 | CC BY-SA | human translation | https://opus.nlpl.eu/ELRC-wikipedia_health |
| adeshkin-kjh-rus-phrases | B | 212 | CC BY 4.0 | human | https://huggingface.co/datasets/adeshkin/russian-khakas-base-phrases |
| KDE4 | C | 97,107 | KDE translations (GPL/LGPL family) | volunteer human localization | https://opus.nlpl.eu/KDE4 |
| translatewiki | C | 78,646 | translatewiki.net (CC BY 3.0 / project licenses) | volunteer human localization | https://opus.nlpl.eu/translatewiki |
| GNOME | C | 20,063 | GNOME translations (GPL/LGPL family) | volunteer human localization | https://opus.nlpl.eu/GNOME |
| Ubuntu | C | 13,463 | Ubuntu/Launchpad translations (BSD/GPL family) | volunteer human localization | https://opus.nlpl.eu/Ubuntu |
| tldr-pages | C | 1,868 | CC BY 4.0 | volunteer human localization | https://opus.nlpl.eu/tldr-pages |
| NLLB | D | 5,978,499 | ODC-BY (as released by the publisher); underlying text comes from web pages | automatically mined from web crawl — NOT translations | https://opus.nlpl.eu/NLLB |
| WikiMatrix | D | 66,273 | CC BY-SA | automatically mined from Wikipedia — NOT translations | https://opus.nlpl.eu/WikiMatrix |
| wikimedia | E | 3,254,576 | CC BY-SA | Wikipedia Content Translation (human translation, often post-edited MT) | https://opus.nlpl.eu/wikimedia |

## Word-table sources

| Table | Source | Licence | Link |
|---|---|---|---|
| `cognates_wiktionary`, part of `concepts` | English Wiktionary, via the kaikki.org machine-readable extract | CC BY-SA 4.0 and GFDL | https://kaikki.org/dictionary/rawdata.html |
| part of `concepts` | NorthEuraLex 0.9 (Dellert et al. 2020), CLDF dataset | CC BY 4.0 | https://github.com/lexibank/northeuralex |
| part of `concepts` | GATITOS, in SMOL (Google) | CC BY 4.0 | https://huggingface.co/datasets/google/smol |
| part of `concepts` | Unicode CLDR locale data | Unicode License | https://github.com/unicode-org/cldr-json |
| `cognates_savelyev_transcription` | Savelyev & Robbeets (2020), CLDF dataset | CC BY 4.0 | https://github.com/lexibank/savelyevturkic |
| `wiki_titles` | Wikidata sitelinks | CC0 1.0 | https://dumps.wikimedia.org/wikidatawiki/ |

## Not included

| Source | Why it is not in this release |
|---|---|
| Quran translations (Tanzil, QuranEnc) | non-commercial, no-modification terms |
| eBible: Azerbaijani, Turkish | CC BY-NC and CC BY-ND (the Uyghur text, CC BY-SA, is included) |
| TED2020, NeuLab-TedTalks, QED | CC BY-NC-ND / research-only terms |
| OpenSubtitles | site terms rather than an open licence |
| WMT-News, News-Commentary, GoURMET, ELRC Kazakh legal | research-use or unclear terms |
| *The Little Prince* in Sakha, Bashkir, Tatar, Karachay-Balkar, Chuvash, Altai, Khakas | translations under copyright |
| Tatar–Russian, Sakha–Russian (three corpora), Altai–Russian, Uzbek–Kazakh corpora | publishers state no licence |
| Karachay-Balkar–Russian corpus | CC BY-NC-SA |
| FLORES+ additions (Chuvash, Karakalpak, Khakas, Tuvan, Southern Uzbek), KazParC, QIRIM Crimean Tatar corpus | gated on Hugging Face; add them with your own access |
| TIL Corpus (training part) | contains JW300, withdrawn from OPUS over copyright, with no per-line source labels |
| YaTURK-7lang | machine-translated |

## Documentation and scripts

The documentation and build scripts in this folder were written for this collection. Their licence is set by the repository owner at the repository level.
