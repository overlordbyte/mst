#!/usr/bin/env python3
"""z_public_inputs — ochiq reliz uchun kirishlarni tayyorlaydi: faqat qayta tarqatishga ruxsat berilgan manbalar.

To'liq to'plam qurilgandan keyin ishga tushiriladi (work/blocks, work/pairs mavjud bo'lishi kerak). Natija:
  work/blocks_public/   ruxsat etilgan kalitli bloklar (+ o'zgartirilgan SMOL va eBible), manbalar reyestri
  work/pairs_public/    ruxsat etilgan juftlik korpuslari
Keyin (README.md ga qarang) b03_graph.py misc news va z_assemble.py TPC_* muhit o'zgaruvchilari bilan ishga tushiriladi.
"""
import os, sys, glob, json
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT
B, P = f'{ROOT}/work/blocks', f'{ROOT}/work/pairs'
PB, PP = f'{ROOT}/work/blocks_public', f'{ROOT}/work/pairs_public'
KEYED = ['flores200', 'ntrex128', 'xwmt', 'belebele', 'udhr', 'oldi_seed', 'sumi', 'massive', 'graph_tatoeba', 'graph_l10n', 'graph_wikimedia']
MISC = ['AigizK-bak-rus', 'alexantonov-chv-rus', 'alexantonov-chv-eng', 'ChuBiCo', 'adeshkin-kjh-rus', 'adeshkin-kjh-rus-phrases', 'Agisight-tyv-rus', 'Agisight-tyv-rus-50k',
        'bekan-kaa-eng', 'failed09-bak-rus-phrasebooks', 'Dilmash', 'Lutfiy']
NEWS = ['ELRC-wikipedia_health']
def link(src, dst):
    if not os.path.lexists(dst): os.symlink(src, dst)
for d in (PB, f'{PP}/misc', f'{PP}/news', f'{PP}/mined', f'{ROOT}/work/public_work'): os.makedirs(d, exist_ok=True)
for b in KEYED: link(f'{B}/{b}.parquet', f'{PB}/{b}.parquet')
for grp, names in (('misc', MISC), ('news', NEWS)):
    for s in names:
        for f in glob.glob(f'{P}/{grp}/{s}__*.parquet'): link(f, f'{PP}/{grp}/{os.path.basename(f)}')
for f in glob.glob(f'{P}/mined/*.parquet'): link(f, f'{PP}/mined/{os.path.basename(f)}')
link(f'{ROOT}/work/words', f'{ROOT}/work/public_work/words')
# SMOL: uchinchi tomon qo'shgan chuvash va ruscha kataklarsiz; eBible: faqat uyg'urcha (CC BY-SA) + ingliz/rus
for name, drop in (('smol', ('chv_Cyrl', 'rus_Cyrl')), ('bible', ('azj_Latn', 'tur_Latn'))):
    t = pq.read_table(f'{B}/{name}.parquet'); t = t.drop_columns([c for c in drop if c in t.column_names])
    pq.write_table(t, f'{PB}/{name}.parquet', compression='zstd'); print(name, t.num_rows, t.column_names)
# reyestr: ochiq reliz uchun inglizcha izohlar va aniqlashtirilgan litsenziyalar
r = json.load(open(f'{B}/_registry.json'))
EN = {
 'FLORES-200': dict(note='Evaluation benchmark; if used for training it can no longer serve as a test set. FLORES+ (gated) adds chv, kaa, kjh, tyv, uzs.'),
 'NTREX-128': dict(note='Evaluation benchmark (WMT19 newstest).'),
 'X-WMT': dict(note='Mirzakhalov et al. 2021; partial translations (300–1,000 sentences per language).'),
 'Belebele': dict(note='Only questions and answer options are used; the passages are FLORES sentences.'),
 'UDHR': dict(note='Aligned at article level (30 articles and the preamble).'),
 'SMOL': dict(license='CC BY 4.0', origin='professional human translation (en→tyv, ru→kjh)', note='SmolSent and SmolDoc. Chuvash and Russian cells from third-party additions are not included.'),
 'OLDI-Seed': dict(note='Seed data intended for training.'),
 'SUMI-prompts': dict(origin='human translation (only cells marked as human-written are used)', note='124 short instructions.'),
 'MASSIVE': dict(note='Localization: named entities may be adapted to the locale.'),
 'eBible': dict(license='Uyghur: CC BY-SA; English WEB and Russian Synodal: public domain', note='Only the Uyghur translation (three scripts) with English and Russian pivots; merged verse ranges dropped.'),
 'wikimedia': dict(note='Mix of human translation and post-edited machine drafts; loose sentence alignment.'),
 'ELRC-wikipedia_health': dict(note=''), 'Tatoeba': dict(license='CC BY 2.0 FR (some sentences CC0)', note=''), 'WikiMatrix': dict(note=''),
 'ChuBiCo': dict(note='Overlaps largely with the alexantonov Chuvash corpora.'),
 'Agisight-tyv-rus': dict(note='Largely dictionary entries.'),
 'bekan-kaa-eng': dict(note='Translation method not documented; may include machine translation.'),
 'Dilmash': dict(note='Direct Karakalpak–Uzbek pairs, plus Karakalpak–Russian and Karakalpak–English.'),
 'Lutfiy': dict(note='Not translation: the same Uzbek text in two scripts (Latin and Arabic).'),
 'NLLB': dict(license='ODC-BY (as released by the publisher); underlying text comes from web pages', note='Filter on the score column (suggested threshold 1.06–1.10).'),
}
for c in ('GNOME', 'KDE4', 'Ubuntu', 'translatewiki', 'tldr-pages'): EN[c] = dict(note='Short interface strings; may contain format placeholders.')
for k, v in EN.items(): r[k].update(v)
json.dump(r, open(f'{PB}/_registry.json', 'w'), ensure_ascii=False, indent=1)
print('public inputs ready:', len(os.listdir(PB)), 'blocks;', len(os.listdir(f'{PP}/misc')), 'misc pair files')
