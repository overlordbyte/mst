#!/usr/bin/env python3
"""Juftlik/graf manbalari uchun metama'lumot (daraja, domen, litsenziya, kelib chiqishi)."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from common import register
O = 'https://opus.nlpl.eu/'
R = register
R('TED2020', tier='B_multiway_human', domain='talks (subtitles)', license='TED Talks Usage Policy (CC BY-NC-ND 4.0)', align='OPUS sentence alignment; multi-way via constrained graph merge', origin='volunteer human translation (TED Translators)', url=O+'TED2020', split='train', note='')
R('QED', tier='B_multiway_human', domain='educational video subtitles', license='QCRI Educational Domain Corpus terms (research use)', align='OPUS sentence alignment; graph merge', origin='volunteer human subtitles (Amara)', url=O+'QED', split='train', note='Sifati notekis; ba\'zi subtitrlar avtomatik bo\'lishi mumkin.')
R('NeuLab-TedTalks', tier='B_multiway_human', domain='talks (subtitles)', license='TED Talks Usage Policy (CC BY-NC-ND 4.0)', align='OPUS sentence alignment; graph merge', origin='volunteer human translation', url=O+'NeuLab-TedTalks', split='train', note='')
R('OpenSubtitles', tier='E_noisy_or_unverified', domain='movie/TV subtitles', license='opensubtitles.org terms (attribution/link required)', align='OPUS time-based alignment; graph merge', origin='community subtitles', url=O+'OpenSubtitles', split='train', note='Erkin tarjima; shovqin darajasi yuqoriroq.')
R('wikimedia', tier='E_noisy_or_unverified', domain='encyclopedic', license='CC BY-SA', align='OPUS sentence alignment; graph merge', origin='Wikipedia Content Translation (human translation, often post-edited MT)', url=O+'wikimedia', split='train', note='MT qoralamasi asosidagi tahrirlar aralash.')
R('WMT-News', tier='B_multiway_human', domain='news', license='WMT shared-task terms (research use)', align='OPUS; graph merge', origin='professional human translation', url=O+'WMT-News', split='train', note='')
R('News-Commentary', tier='B_multiway_human', domain='news commentary', license='see OPUS/CASMACAT (research use)', align='OPUS; graph merge', origin='human translation', url=O+'News-Commentary', split='train', note='')
R('ELRC-wikipedia_health', tier='B_multiway_human', domain='health (wiki)', license='CC BY-SA', align='OPUS; graph merge', origin='human translation', url=O+'ELRC-wikipedia_health', split='train', note='')
R('ELRC-5042-Kazakh_Legal_MT', tier='B_multiway_human', domain='legal', license='see ELRC-SHARE', align='OPUS', origin='human translation', url=O+'ELRC-5042-Kazakh_Legal_MT', split='train', note='')
for c, lic in [('GNOME', 'GNOME translations (GPL/LGPL family)'), ('KDE4', 'KDE translations (GPL/LGPL family)'), ('Ubuntu', 'Ubuntu/Launchpad translations (BSD/GPL family)'),
               ('translatewiki', 'translatewiki.net (CC BY 3.0 / project licenses)'), ('tldr-pages', 'CC BY 4.0')]:
    R(c, tier='C_localization', domain='software UI strings', license=lic, align='OPUS (shared English msgid); graph merge', origin='volunteer human localization', url=O+c, split='train', note='Qisqa interfeys satrlari; formatlash belgilari bo\'lishi mumkin.')
R('Tatoeba', tier='B_multiway_human', domain='general sentences', license='CC BY 2.0 FR (qisman CC0)', align='Tatoeba translation links; graph merge', origin='community human translation', url='https://tatoeba.org/downloads', split='train', note='')
H = 'https://huggingface.co/datasets/'
for s, lic, url, org, dom, note in [
    ('AigizK-bak-rus', 'CC BY 4.0', H+'AigizK/bashkir-russian-parallel-corpora', 'human translations (books, news, wiki)', 'mixed', ''),
    ('AigizK-tat-rus', 'not stated', H+'AigizK/tatar-russian-parallel-corpora', 'human translations', 'mixed', ''),
    ('alexantonov-chv-rus', 'CC0 1.0', H+'alexantonov/chuvash_russian_parallel', 'human translations (books, news, laws)', 'mixed', ''),
    ('alexantonov-chv-eng', 'CC0 1.0', H+'alexantonov/chuvash_english_parallel', 'human translations', 'mixed', ''),
    ('ChuBiCo', 'CC0 1.0', O+'ChuBiCo', 'human translations (Chuvash Bilingual Corpus)', 'mixed', 'alexantonov korpusi bilan katta qismi ustma-ust.'),
    ('adeshkin-kjh-rus', 'CC BY 4.0', H+'adeshkin/khakas-russian-parallel-corpus', 'human translations (aggregated sources)', 'mixed', ''),
    ('adeshkin-kjh-rus-phrases', 'CC BY 4.0', H+'adeshkin/russian-khakas-base-phrases', 'human', 'phrasebook', ''),
    ('Agisight-tyv-rus', 'CC BY 4.0', H+'Agisight/tyv-rus-200k', 'human translations + dictionary entries', 'mixed', "Ko'p qismi lug'at birliklari."),
    ('Agisight-tyv-rus-50k', 'CC BY-SA 4.0', H+'Agisight/tyvan-russian-parallel-50k', 'human translations', 'mixed', ''),
    ('WMT-sah-rus', 'not stated (WMT)', H+'wmt/yakut', 'human translations (news)', 'news', ''),
    ('averoo-sah-rus', 'not stated', H+'averoo/sakha-russian-parallel-corpora-all', 'human translations', 'mixed', ''),
    ('lab-ii-sah-rus', 'not stated', H+'lab-ii/yakut-translate', 'human translations', 'mixed', ''),
    ('TSjB-krc-rus', 'CC BY-NC-SA 4.0', H+'TSjB/qarachay-malqar_russian_parallel_corpora', 'human translations (folklore, fiction, phrasebooks)', 'mixed', ''),
    ('LilGraver-alt-rus', 'not stated', H+'Lil-Graver/small-altai-corpus-plus', 'human (dictionary/phrases)', 'mixed', ''),
    ('bekan-kaa-eng', 'MIT', H+'bekan/english_karakalpak_parallel_corpus_v10', 'provenance not fully documented', 'mixed', "Tarjima usuli hujjatlashtirilmagan (MT aralash bo'lishi mumkin)."),
    ('failed09-bak-rus-phrasebooks', 'CDLA-Permissive-2.0', H+'failed09/bashkir-multilingual-phrasebooks', 'human (published phrasebooks)', 'phrasebook', ''),
    ('Dilmash', 'MIT', H+'tahrirchi/dilmash', 'human translations (Tahrirchi)', 'mixed', 'kaa–uzn to\'g\'ridan-to\'g\'ri juftliklar.'),
    ('Lutfiy', 'MIT', H+'tahrirchi/lutfiy', 'script conversion uzn_Latn → uzs_Arab (Tahrirchi)', 'books', "Bu tarjima emas, bir tilning ikki yozuvi (lotin ↔ arab)."),
    ('GoURMET', 'see OPUS (GoURMET project)', O+'GoURMET', 'crawled + aligned news', 'news', ''),
]:
    R(s, tier='B_multiway_human', domain=dom, license=lic, align='exact normalized pivot sentence (rus/eng) across corpora; graph merge', origin=org, url=url, split='train', note=note)
R('Sanatbek-uzn-kaz', tier='E_noisy_or_unverified', domain='general', license='not stated', align='native line', origin='provenance undocumented (may include MT)', url=H+'Sanatbek/uzbek-kazakh-parallel-corpora', split='train', note="Kelib chiqishi hujjatlashtirilmagan — ehtiyotkorlik bilan ishlating.")
R('NLLB', tier='D_mined', domain='web (mined)', license='ODC-BY (mining metadata); matn — asl veb-sahifalar', align='automatic bitext mining (LASER3 margin score)', origin='automatically mined from web crawl — NOT translations', url=O+'NLLB', split='train', note="`score` ustuni bo'yicha filtrlang (tavsiya: >= 1.06 … 1.10).")
R('WikiMatrix', tier='D_mined', domain='encyclopedic (mined)', license='CC BY-SA', align='automatic bitext mining (LASER)', origin='automatically mined from Wikipedia — NOT translations', url=O+'WikiMatrix', split='train', note='')
print('registered')
