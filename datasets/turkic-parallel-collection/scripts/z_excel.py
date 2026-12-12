#!/usr/bin/env python3
"""z_excel — Excel ish kitoblari (gaplar va so'zlar alohida varaqlarda). xlsxwriter, constant_memory rejimi."""
import sys, os, json, time
import pandas as pd, numpy as np, pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc, pyarrow.dataset as ds
import xlsxwriter
sys.path.insert(0, os.path.dirname(__file__))
from common import *
PQS, PQW, XL = f'{OUT}/parquet/sentences', f'{OUT}/parquet/words', f'{OUT}/excel'
os.makedirs(XL, exist_ok=True)
XL_MAX = 1_048_575
NAME = {c: uz for c, en, uz, br in LANG_META}; NAME.update({'eng_Latn': 'Ingliz (tayanch)', 'rus_Cyrl': 'Rus (tayanch)'})

def book(path):
    wb = xlsxwriter.Workbook(path, {'constant_memory': True, 'strings_to_formulas': False, 'strings_to_urls': False, 'strings_to_numbers': False})
    F = {'base': wb.add_format({'font_name': 'Arial', 'font_size': 10, 'valign': 'top'}),
         'rtl': wb.add_format({'font_name': 'Arial', 'font_size': 11, 'valign': 'top', 'reading_order': 2, 'align': 'right'}),
         'head': wb.add_format({'font_name': 'Arial', 'font_size': 10, 'bold': True, 'bg_color': '#1F3A5F', 'font_color': '#FFFFFF', 'valign': 'vcenter', 'text_wrap': True, 'border': 1}),
         'sub': wb.add_format({'font_name': 'Arial', 'font_size': 9, 'italic': True, 'font_color': '#555555', 'bg_color': '#EEF2F7', 'valign': 'top', 'text_wrap': True}),
         'h1': wb.add_format({'font_name': 'Arial', 'font_size': 16, 'bold': True, 'font_color': '#1F3A5F'}),
         'h2': wb.add_format({'font_name': 'Arial', 'font_size': 12, 'bold': True, 'font_color': '#1F3A5F'}),
         'wrap': wb.add_format({'font_name': 'Arial', 'font_size': 10, 'valign': 'top', 'text_wrap': True}),
         'int': wb.add_format({'font_name': 'Arial', 'font_size': 10, 'num_format': '#,##0', 'valign': 'top'}),
         'bold': wb.add_format({'font_name': 'Arial', 'font_size': 10, 'bold': True, 'valign': 'top'})}
    return wb, F

def table_sheet(wb, F, name, batches, columns, widths=None, freeze_cols=1, sub=None):
    """batches: pyarrow RecordBatch iteratori. Bo'sh kataklar yozilmaydi. Qatorlar soni qaytariladi."""
    ws = wb.add_worksheet(name[:31]); widths = widths or {}
    for j, c in enumerate(columns):
        is_text = len(c) == 8 and c[3] == '_'
        ws.set_column(j, j, widths.get(c, 46 if is_text else 14), F['rtl'] if c.endswith('_Arab') else F['base'])
    ws.set_row(0, 30)
    for j, c in enumerate(columns): ws.write_string(0, j, c, F['head'])
    r0 = 1
    if sub:
        for j, c in enumerate(columns): ws.write_string(1, j, sub.get(c, ''), F['sub'])
        ws.set_row(1, 26); r0 = 2
    ws.freeze_panes(r0, freeze_cols)
    r = r0
    for b in batches:
        cols = [b.column(c).to_pylist() if c in b.schema.names else [None] * b.num_rows for c in columns]
        for i in range(b.num_rows):
            if r > XL_MAX: break
            for j in range(len(columns)):
                v = cols[j][i]
                if v is None: continue
                if isinstance(v, str): ws.write_string(r, j, v if len(v) <= 32000 else v[:32000])
                elif isinstance(v, float):
                    if v == v: ws.write_number(r, j, round(v, 4))
                else: ws.write_number(r, j, v)
            r += 1
        if r > XL_MAX: break
    ws.autofilter(r0 - 1, 0, max(r - 1, r0), len(columns) - 1)
    return r - r0

def sent_batches(tier_file, units=None, min_turkic=2, cols=None):
    d = ds.dataset(f'{PQS}/{tier_file}.parquet')
    f = (ds.field('n_turkic') >= min_turkic)
    if units: f = f & ds.field('unit').isin(units)
    return d.to_batches(columns=cols, filter=f, batch_size=20000)

def nonempty_cols(tier_file, units=None, min_turkic=2):
    d = ds.dataset(f'{PQS}/{tier_file}.parquet'); names = [c for c in d.schema.names if c in ALL_COLS]
    f = (ds.field('n_turkic') >= min_turkic)
    if units: f = f & ds.field('unit').isin(units)
    cnt = {c: 0 for c in names}
    for b in d.to_batches(columns=names, filter=f, batch_size=100000):
        for c in names: cnt[c] += b.num_rows - b.column(c).null_count
    return [c for c in ALL_COLS if cnt.get(c, 0) > 0]

def info_sheets(wb, F, readme_lines, with_tables=True):
    ws = wb.add_worksheet('Oqing'); ws.set_column(0, 0, 150, F['wrap']); ws.hide_gridlines(2)
    for i, (kind, text) in enumerate(readme_lines): ws.write_string(i, 0, text, F.get(kind, F['wrap']))
    if not with_tables: return
    for nm, f, wd in [('Tillar', 'languages.csv', {'column': 12, 'language': 30, 'til': 26, 'branch': 11}), ('Manbalar', 'sources.csv', {'source': 30, 'base_tier': 24, 'domain': 24, 'origin': 44, 'alignment': 44, 'license': 44, 'url': 50, 'note': 60}),
                      ('Statistika', 'tiers.csv', {'tier': 26}), ('Nway_egri_chiziq', 'nway_curve.csv', {'scope': 26, 'langs': 110})]:
        df = pd.read_csv(f'{OUT}/{f}'); ws = wb.add_worksheet(nm)
        for j, c in enumerate(df.columns):
            ws.set_column(j, j, wd.get(c, 14), F['wrap'] if df[c].dtype == object else F['int']); ws.write_string(0, j, str(c), F['head'])
        for i, row in enumerate(df.itertuples(index=False), 1):
            for j, v in enumerate(row):
                if v is None or (isinstance(v, float) and v != v): continue
                if isinstance(v, (int, np.integer)): ws.write_number(i, j, int(v))
                elif isinstance(v, (float, np.floating)): ws.write_number(i, j, float(v))
                else: ws.write_string(i, j, str(v))
        ws.freeze_panes(1, 1); ws.autofilter(0, 0, len(df), len(df.columns) - 1)

META_S = ['id', 'tier', 'source', 'domain', 'unit', 'split', 'n_turkic']
WS = {'id': 26, 'tier': 20, 'source': 24, 'domain': 18, 'unit': 9, 'split': 11, 'n_turkic': 8, 'concept_eng': 24, 'gloss': 30, 'pos': 7, 'proto_turkic': 16, 'type': 12, 'root': 12, 'cognateset_id': 9}
if __name__ == '__main__':
    which = sys.argv[1:] or ['core', 'ext']
    rd = json.load(open(f'{OUT}/readme_lines.json'))
    res = {}
    if 'core' in which:
        t = time.time(); wb, F = book(f'{XL}/TurkicParallel_Core.xlsx'); info_sheets(wb, F, rd['core'])
        for sheet, tf in [('Gaplar_A_oltin', 'A_gold_nway'), ('Gaplar_B_inson', 'B_multiway_human')]:
            lc = nonempty_cols(tf, ['sentence', 'phrase']); cols = META_S + lc
            res[sheet] = table_sheet(wb, F, sheet, sent_batches(tf, ['sentence', 'phrase'], cols=cols), cols, WS, freeze_cols=3, sub={c: NAME.get(c, '') for c in lc})
            print(sheet, res[sheet], f'{time.time()-t:.0f}s', flush=True)
        # so'zlar
        for sheet, f, meta in [('Sozlar_kognatlar', 'cognates_wiktionary', ['id', 'source', 'proto_turkic', 'concept_eng', 'pos', 'n_turkic']),
                               ('Sozlar_kontseptlar', 'concepts', ['id', 'source', 'type', 'concept_eng', 'gloss', 'pos', 'n_turkic']),
                               ('Kognat_transkripsiya', 'cognates_savelyev_transcription', ['id', 'source', 'concept_eng', 'gloss', 'cognateset_id', 'root', 'n_turkic'])]:
            pf = pq.ParquetFile(f'{PQW}/{f}.parquet'); lc = [c for c in pf.schema_arrow.names if c not in ('id', 'source', 'type', 'concept_eng', 'gloss', 'pos', 'proto_turkic', 'n_turkic', 'cognateset_id', 'root')]
            cols = meta + lc
            res[sheet] = table_sheet(wb, F, sheet, pf.iter_batches(batch_size=20000, columns=cols), cols, dict(WS, **{c: 20 for c in lc}), freeze_cols=4, sub={c: NAME.get(c, '') for c in lc})
            print(sheet, res[sheet], flush=True)
        lc = None; frames = []
        for tf in ['A_gold_nway', 'B_multiway_human']:
            lc0 = nonempty_cols(tf, ['word'])
            frames.append((tf, lc0))
        lc = [c for c in ALL_COLS if any(c in x for _, x in frames)]; cols = META_S + lc
        def gen():
            for tf, _ in frames:
                c2 = [c for c in cols if c in pq.ParquetFile(f'{PQS}/{tf}.parquet').schema_arrow.names]
                yield from sent_batches(tf, ['word'], cols=c2)
        res['Sozlar_korpusdan'] = table_sheet(wb, F, 'Sozlar_korpusdan', gen(), cols, dict(WS, **{c: 22 for c in lc}), freeze_cols=3, sub={c: NAME.get(c, '') for c in lc})
        wb.close(); print('CORE', res, f'{os.path.getsize(XL + "/TurkicParallel_Core.xlsx")/1e6:.1f} MB', f'{time.time()-t:.0f}s', flush=True)
    if 'ext' in which:
        t = time.time(); wb, F = book(f'{XL}/TurkicParallel_Extended.xlsx'); info_sheets(wb, F, rd['ext'], with_tables=False)
        for sheet, tf in [('Gaplar_C_lokalizatsiya', 'C_localization'), ('Gaplar_E_shovqinli', 'E_noisy_or_unverified')]:
            lc = nonempty_cols(tf); cols = META_S + lc
            res[sheet] = table_sheet(wb, F, sheet, sent_batches(tf, cols=cols), cols, WS, freeze_cols=3, sub={c: NAME.get(c, '') for c in lc})
            print(sheet, res[sheet], f'{time.time()-t:.0f}s', flush=True)
        pf = pq.ParquetFile(f'{PQW}/wiki_titles.parquet'); lc = [c for c in pf.schema_arrow.names if c in ALL_COLS]; cols = ['id', 'n_turkic'] + lc
        res['Atamalar_wiki'] = table_sheet(wb, F, 'Atamalar_wiki', pf.iter_batches(batch_size=20000, columns=cols), cols, dict(WS, **{c: 24 for c in lc}), freeze_cols=2, sub={c: NAME.get(c, '') for c in lc})
        wb.close(); print('EXT', res, f'{os.path.getsize(XL + "/TurkicParallel_Extended.xlsx")/1e6:.1f} MB', f'{time.time()-t:.0f}s', flush=True)
    json.dump(res, open(f'{OUT}/excel_rows_{"_".join(which)}.json', 'w'))
