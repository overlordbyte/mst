#!/usr/bin/env python3
"""MST · Excel: lug'at va qoidalar jadvallari bitta kitobda."""
import os as _os
TT = _os.environ.get('TPC_ROOT', _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))   # ishchi katalog: public_out/ va mst_out/ shu yerda

import json, pandas as pd, pyarrow.parquet as pq, xlsxwriter
REL = TT + '/mst_out/release'
lex = pq.read_table(f'{REL}/MST_lexicon.parquet').to_pandas(); S = json.load(open(f'{REL}/MST_stats.json'))
ML = ['tur', 'azj', 'tuk', 'uzn', 'uig', 'kaz', 'kir', 'tat', 'bak', 'crh', 'kaa', 'sah', 'tyv', 'kjh', 'alt', 'chv']
def expand(df):
    f = df.forms.map(lambda x: json.loads(x) if isinstance(x, str) else {})
    out = pd.DataFrame({'MST': df.mst, "Ma'no (EN)": df.gloss_en, "Ma'no (RU)": df.gloss_ru, "So'z turkumi": df.pos, 'Prototurkiy': df.proto_turkic, 'Turi': df.kind, "O'rin": df['rank'], 'S (qo\'sh ko\'pchilik)': df.score_S, 'Ishonch': df.conf, 'Tillar soni': df.n_lang, 'Usul': df.method})
    for l in ML: out[l] = f.map(lambda d: d.get(l, ''))
    return out
core = lex[(lex.kind == 'root') | ((lex.kind == 'concept-primary') & (lex.n_lang >= 2) & (lex.method != 'single'))].sort_values(['n_lang', 'conf'], ascending=False)
var = lex[(lex.kind == 'concept-variant') & (lex.n_lang >= 2) & (lex.method != 'single')].sort_values(['gloss_en', 'rank'])
VER, DATE = _os.environ.get('MST_VER', '0.2'), _os.environ.get('MST_DATE', '2026-12-15')
wb = xlsxwriter.Workbook(f'{REL}/MST_Dictionary_v{VER}.xlsx', {'constant_memory': True, 'strings_to_formulas': False, 'strings_to_urls': False, 'nan_inf_to_errors': True})
base = wb.add_format({'font_name': 'Arial', 'font_size': 10}); hdr = wb.add_format({'font_name': 'Arial', 'font_size': 10, 'bold': True, 'bg_color': '#0B7F86', 'font_color': '#FFFFFF', 'border': 1}); bold = wb.add_format({'font_name': 'Arial', 'font_size': 11, 'bold': True})
h1 = wb.add_format({'font_name': 'Arial', 'font_size': 14, 'bold': True}); wrap = wb.add_format({'font_name': 'Arial', 'font_size': 10, 'text_wrap': True, 'valign': 'top'})
def sheet(name, df, widths=None):
    ws = wb.add_worksheet(name); ws.set_column(0, len(df.columns) - 1, 14, base)
    for j, c in enumerate(df.columns): ws.write(0, j, c, hdr)
    for i, row in enumerate(df.itertuples(index=False), 1):
        for j, v in enumerate(row):
            if v is None or (isinstance(v, float) and v != v): continue
            ws.write(i, j, v if isinstance(v, (int, float, str)) else str(v), base)
    ws.freeze_panes(1, 1); ws.autofilter(0, 0, len(df), len(df.columns) - 1)
    for j, w in (widths or {}).items(): ws.set_column(j, j, w, base)
    return ws
ws = wb.add_worksheet('Oqing'); ws.set_column(0, 0, 118, wrap)
lines = [(f"Modern Standard Turkic (MST) lug'ati, v{VER}", h1), (f"{DATE} · lug'at va grammatika", base), ('', base),
 ("MST so'zlari turkiy tillardagi mavjud so'zlardan qo'sh ko'pchilik formulasi bilan hisoblangan: S = L + P (L: variantni qo'llaydigan tillar ulushi, P: ularning so'zlashuvchilari ulushi). Barcha MST shakllari faqat Umumiy turkiy alifboning 34 harfi bilan yozilgan.", wrap), ('', base),
 ('Varaqlar', bold),
 (f"Lugat_asosiy — prototurkiy o'zaklar va kontseptlar uchun asosiy so'zlar ({len(core):,} qator). Til ustunlarida o'sha tildagi so'zning Umumiy turkiy alifbodagi yozuvi.", wrap),
 (f"Variantlar — bir ma'no uchun boshqa o'zakdan bo'lgan, kamroq ball olgan so'zlar ({len(var):,} qator).", wrap),
 ("Qoshimchalar — asosiy qo'shimchalarning MST shakli (orqa va old qator varianti) va ovoz berilgan shakllar.", wrap),
 ("Tovush_qonunlari — prototurkiy tovushlarning MST dagi aksi.", wrap), ("Mosliklar — MST tovushlariga yirik tillarda eng ko'p mos keladigan tovush va uning ulushi.", wrap), ("Tillar — ovoz bergan tillar va ularning vazni (so'zlashuvchilar soni, mln; manba: Öztürk dasturi).", wrap), ('', base),
 ('Ustunlar', bold), ("S (qo'sh ko'pchilik): o'zak tanlovidagi ball, 0 dan 2 gacha. Ishonch: pozitsiyalar bo'yicha g'olib ballning o'rtachasi, 0 dan 1 gacha. Usul: vote — ovoz berish; +laws — tovush qonunlari qo'llangan; medoid — eng ko'p qo'llab-quvvatlangan mavjud shakl olingan.", wrap), ('', base),
 ('Cheklovlar', bold), ("Yozuvlarni ona tili sohiblari va turkologlar tekshirmagan. Kognatlarni guruhlashda taxminan har yigirma juftdan bittasi xato birlashadi. Datasetdagi barcha so'z shakllari uchun MST shakllari alohida faylda: mst_lookup.parquet.", wrap)]
for i, (t, f) in enumerate(lines): ws.write(i, 0, t, f)
sheet('Lugat_asosiy', expand(core), {1: 26, 2: 22, 4: 16}); sheet('Variantlar', expand(var), {1: 26, 2: 22})
sheet('Qoshimchalar', pd.read_csv(f'{REL}/MST_suffixes.csv'), {1: 34}); sheet('Tovush_qonunlari', pd.read_csv(f'{REL}/MST_sound_laws.csv')); sheet('Mosliklar', pd.read_csv(f'{REL}/MST_correspondences.csv')); sheet('Tillar', pd.read_csv(f'{REL}/MST_languages_weights.csv'), {1: 28})
wb.close(); print('excel:', len(core), len(var))
