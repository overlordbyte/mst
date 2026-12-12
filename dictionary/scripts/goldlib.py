"""Umumiy yordamchi: so'z jadvallarini o'qish va (til, UTA shakl) juftliklariga aylantirish."""
import os as _os
TT = _os.environ.get('TPC_ROOT', _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))   # ishchi katalog: public_out/ va mst_out/ shu yerda

import re, pyarrow.parquet as pq
from translit import translit, ABJAD
from engine import strip_inf
W = TT + '/public_out/parquet/words'
LCOL = re.compile(r'^[a-z]{3}_(Latn|Cyrl|Arab)$')
SAV = {'Azeri': 'azj', 'Baraba': 'sty', 'Bashkir': 'bak', 'Chuvash': 'chv', 'CodexCumanicus': 'qwm', 'CrimeanTatar': 'crh', 'Dolgan': 'dlg', 'Gagauz': 'gag', 'KaraKalpak': 'kaa', 'KarachayBalkar': 'krc', 'Karaim': 'kdr', 'Kazakh': 'kaz',
       'Khakas': 'kjh', 'Khalaj': 'klj', 'Kirghiz': 'kir', 'Kumyk': 'kum', 'MiddleChulym': 'clw', 'Nogai': 'nog', 'NorthAltai': 'atv', 'OldUyghur': 'oui', 'Salar': 'slr', 'SarygYugur': 'ybe', 'Shor': 'cjs', 'SouthAltai': 'alt',
       'Tatar': 'tat', 'Tofa': 'kim', 'Turkish': 'tur', 'Turkmen': 'tuk', 'Tuvan': 'tyv', 'Uighur': 'uig', 'Uzbek': 'uzn', 'Yakut': 'sah'}
def load(name):
    t = pq.read_table(f'{W}/{name}.parquet'); return t.column_names, t.to_pylist()
def split_forms(v): return [f.strip() for f in re.split(r'[;,/]', str(v)) if f.strip()]
def items_of(row, cols, verb=False, keep_orig=False, abjad=False):
    """-> [(lang, uta, col, asl)] ; abjad yozuvlar ovoz bermaydi (abjad=True bo'lsa qaytariladi, lekin belgilanadi)."""
    out = []
    for c in cols:
        v = row.get(c)
        if v is None: continue
        if c in SAV: lang, tc = SAV[c], 'sav'
        elif LCOL.match(c):
            if c in ABJAD and not abjad: continue
            lang, tc = c.split('_')[0], c
        else: continue
        for f in split_forms(v):
            if ' ' in f.strip() and len(f.split()) > 2: continue
            w = translit(f, tc).replace(' ', '').replace('-', '')
            if verb: w = strip_inf(w, lang)
            if w and len(w) <= 24: out.append((lang, w, c, f) if keep_orig else (lang, w))
    return out
