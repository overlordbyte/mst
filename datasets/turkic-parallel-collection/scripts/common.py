#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
common.py — Turkic Parallel Collection: umumiy konfiguratsiya va tozalash funksiyalari.

Ustun nomi formati: <ISO 639-3>_<ISO 15924>  (masalan uzn_Latn, kaz_Cyrl, uig_Arab).
"""
from __future__ import annotations
import os, re, json, unicodedata
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

# TPC_ROOT: ishchi katalog (raw/, work/, out/ shu yerda yaratiladi; ~40 GB bo'sh joy kerak). Sukut bo'yicha: scripts/ ning ota katalogi
ROOT = os.environ.get('TPC_ROOT', os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')))
# Muhit o'zgaruvchilari orqali boshqa to'plam (masalan, ochiq reliz) uchun kataloglarni almashtirish mumkin
RAW = f'{ROOT}/raw'
WORK = os.environ.get('TPC_WORK', f'{ROOT}/work')
OUT = os.environ.get('TPC_OUT', f'{ROOT}/out')
BLOCKS = os.environ.get('TPC_BLOCKS', f'{WORK}/blocks')
PAIRS = os.environ.get('TPC_PAIRS', f'{WORK}/pairs')
for d in (WORK, OUT, BLOCKS, PAIRS):
    os.makedirs(d, exist_ok=True)

# ----------------------------------------------------------------------------
# 1. TILLAR
# ----------------------------------------------------------------------------
PIVOT_COLS = ['eng_Latn', 'rus_Cyrl']
# (ustun, inglizcha nom, o'zbekcha nom, guruh)
LANG_META = [
    ('tur_Latn', 'Turkish', 'Turk', 'Oghuz'),
    ('azj_Latn', 'Azerbaijani (North, Latin)', 'Ozarbayjon (lotin)', 'Oghuz'),
    ('azj_Cyrl', 'Azerbaijani (North, Cyrillic)', 'Ozarbayjon (kirill)', 'Oghuz'),
    ('azb_Arab', 'Azerbaijani (South, Arabic)', 'Janubiy ozarbayjon (arab)', 'Oghuz'),
    ('tuk_Latn', 'Turkmen (Latin)', 'Turkman (lotin)', 'Oghuz'),
    ('tuk_Cyrl', 'Turkmen (Cyrillic)', 'Turkman (kirill)', 'Oghuz'),
    ('gag_Latn', 'Gagauz', 'Gagauz', 'Oghuz'),
    ('ota_Arab', 'Ottoman Turkish (Arabic)', 'Usmonli turk (arab)', 'Oghuz'),
    ('ota_Latn', 'Ottoman Turkish (Latin)', 'Usmonli turk (lotin)', 'Oghuz'),
    ('slr_Latn', 'Salar', 'Salar', 'Oghuz'),
    ('qxq_Arab', 'Qashqai', 'Qashqai', 'Oghuz'),
    ('uzn_Latn', 'Uzbek (Latin)', "O'zbek (lotin)", 'Karluk'),
    ('uzn_Cyrl', 'Uzbek (Cyrillic)', "O'zbek (kirill)", 'Karluk'),
    ('uzs_Arab', 'Southern Uzbek (Arabic)', "Janubiy o'zbek (arab)", 'Karluk'),
    ('uig_Arab', 'Uyghur (Arabic)', "Uyg'ur (arab)", 'Karluk'),
    ('uig_Latn', 'Uyghur (Latin)', "Uyg'ur (lotin)", 'Karluk'),
    ('uig_Cyrl', 'Uyghur (Cyrillic)', "Uyg'ur (kirill)", 'Karluk'),
    ('chg_Arab', 'Chagatai', "Chig'atoy", 'Karluk'),
    ('kaz_Cyrl', 'Kazakh (Cyrillic)', 'Qozoq (kirill)', 'Kipchak'),
    ('kaz_Latn', 'Kazakh (Latin)', 'Qozoq (lotin)', 'Kipchak'),
    ('kaz_Arab', 'Kazakh (Arabic)', 'Qozoq (arab)', 'Kipchak'),
    ('kir_Cyrl', 'Kyrgyz', "Qirg'iz", 'Kipchak'),
    ('kaa_Latn', 'Karakalpak (Latin)', 'Qoraqalpoq (lotin)', 'Kipchak'),
    ('kaa_Cyrl', 'Karakalpak (Cyrillic)', 'Qoraqalpoq (kirill)', 'Kipchak'),
    ('tat_Cyrl', 'Tatar (Cyrillic)', 'Tatar (kirill)', 'Kipchak'),
    ('tat_Latn', 'Tatar (Latin)', 'Tatar (lotin)', 'Kipchak'),
    ('bak_Cyrl', 'Bashkir', 'Boshqird', 'Kipchak'),
    ('crh_Latn', 'Crimean Tatar (Latin)', 'Qrim-tatar (lotin)', 'Kipchak'),
    ('crh_Cyrl', 'Crimean Tatar (Cyrillic)', 'Qrim-tatar (kirill)', 'Kipchak'),
    ('nog_Cyrl', 'Nogai', "No'g'oy", 'Kipchak'),
    ('kum_Cyrl', 'Kumyk', 'Qumiq', 'Kipchak'),
    ('krc_Cyrl', 'Karachay-Balkar', 'Qorachoy-bolqor', 'Kipchak'),
    ('kdr_Latn', 'Karaim', 'Qaraim', 'Kipchak'),
    ('sty_Cyrl', 'Siberian Tatar', 'Sibir tatar', 'Kipchak'),
    ('sah_Cyrl', 'Sakha (Yakut)', 'Saxa (yakut)', 'Siberian'),
    ('tyv_Cyrl', 'Tuvan', 'Tuva', 'Siberian'),
    ('kjh_Cyrl', 'Khakas', 'Xakas', 'Siberian'),
    ('alt_Cyrl', 'Southern Altai', 'Oltoy', 'Siberian'),
    ('cjs_Cyrl', 'Shor', 'Shor', 'Siberian'),
    ('dlg_Cyrl', 'Dolgan', 'Dolgan', 'Siberian'),
    ('chv_Cyrl', 'Chuvash', 'Chuvash', 'Oghur'),
    ('otk_Latn', 'Old Turkic (translit.)', 'Qadimgi turkiy', 'Historical'),
]
TURKIC_COLS = [x[0] for x in LANG_META]
ALL_COLS = PIVOT_COLS + TURKIC_COLS
COL_BIT = {c: 1 << i for i, c in enumerate(ALL_COLS)}

# manba kodi -> (iso3, {skript: ustun})
def _m(iso, **scripts):
    return (iso, scripts)
CODE_MAP = {}
def _reg(codes, iso, **scripts):
    for c in codes:
        CODE_MAP[c.lower()] = scripts
_reg(['en', 'eng'], 'eng', Latn='eng_Latn')
_reg(['ru', 'rus'], 'rus', Cyrl='rus_Cyrl')
_reg(['tr', 'tur', 'tr_tr'], 'tur', Latn='tur_Latn')
_reg(['az', 'aze', 'azj', 'azj_latn', 'azj_cyrl', 'az_latn'], 'azj', Latn='azj_Latn', Cyrl='azj_Cyrl', Arab='azb_Arab')
_reg(['azb', 'az_ir', 'az_arab'], 'azb', Arab='azb_Arab', Latn='azj_Latn')
_reg(['uz', 'uzb', 'uzn', 'uz_latn', 'uz_cyrl', 'uzn_latn', 'uzn_cyrl'], 'uzn', Latn='uzn_Latn', Cyrl='uzn_Cyrl', Arab='uzs_Arab')
_reg(['uzs', 'uzs_arab'], 'uzs', Arab='uzs_Arab')
_reg(['kk', 'kaz', 'kk_kz', 'kk_cyrl', 'kk_latn', 'kk_arab', 'kk_cn', 'kk_tr', 'kz'], 'kaz', Cyrl='kaz_Cyrl', Latn='kaz_Latn', Arab='kaz_Arab')
_reg(['ky', 'kir'], 'kir', Cyrl='kir_Cyrl')
_reg(['tk', 'tuk', 'tuk_latn', 'tuk_cyrl'], 'tuk', Latn='tuk_Latn', Cyrl='tuk_Cyrl')
_reg(['tt', 'tat', 'tt_cyrl', 'tt_latn'], 'tat', Cyrl='tat_Cyrl', Latn='tat_Latn')
_reg(['ba', 'bak'], 'bak', Cyrl='bak_Cyrl')
_reg(['ug', 'uig', 'ug_arab', 'ug_latn', 'uig_arab', 'uig_latn'], 'uig', Arab='uig_Arab', Latn='uig_Latn', Cyrl='uig_Cyrl')
_reg(['crh', 'crh_latn', 'crh_cyrl', 'crh_ro', 'crh-latn'], 'crh', Latn='crh_Latn', Cyrl='crh_Cyrl')
_reg(['cv', 'chv'], 'chv', Cyrl='chv_Cyrl')
_reg(['sah'], 'sah', Cyrl='sah_Cyrl')
_reg(['kaa'], 'kaa', Latn='kaa_Latn', Cyrl='kaa_Cyrl')
_reg(['tyv'], 'tyv', Cyrl='tyv_Cyrl')
_reg(['kjh'], 'kjh', Cyrl='kjh_Cyrl')
_reg(['alt'], 'alt', Cyrl='alt_Cyrl')
_reg(['gag'], 'gag', Latn='gag_Latn')
_reg(['krc'], 'krc', Cyrl='krc_Cyrl')
_reg(['kum'], 'kum', Cyrl='kum_Cyrl')
_reg(['nog'], 'nog', Cyrl='nog_Cyrl')
_reg(['ota'], 'ota', Arab='ota_Arab', Latn='ota_Latn')
_reg(['cjs'], 'cjs', Cyrl='cjs_Cyrl')
_reg(['dlg'], 'dlg', Cyrl='dlg_Cyrl')
_reg(['sty'], 'sty', Cyrl='sty_Cyrl')
_reg(['slr'], 'slr', Latn='slr_Latn')
_reg(['kdr'], 'kdr', Latn='kdr_Latn')
_reg(['chg'], 'chg', Arab='chg_Arab')
_reg(['qxq'], 'qxq', Arab='qxq_Arab')
_reg(['otk'], 'otk', Latn='otk_Latn')

def iso3(col: str) -> str:
    return col.split('_')[0]

# ----------------------------------------------------------------------------
# 2. TOZALASH (pyarrow.compute — RE2 sintaksisi)
# ----------------------------------------------------------------------------
_WS = r'[\s\x{0085}\x{00A0}\x{1680}\x{2000}-\x{200A}\x{2028}\x{2029}\x{202F}\x{205F}\x{3000}]+'
_CTRL = (r'[\x{0000}-\x{0008}\x{000B}\x{000C}\x{000E}-\x{001F}\x{007F}-\x{009F}\x{00AD}'
         r'\x{200B}\x{200E}\x{200F}\x{202A}-\x{202E}\x{2060}-\x{2064}\x{FEFF}\x{FFFC}]')
_TAG = r'</?(?:i|b|u|em|strong|font|br|p|span|c|v)(?:\s[^<>]{0,60})?/?>'
_ENT = [('&amp;', '&'), ('&quot;', '"'), ('&#39;', "'"), ('&apos;', "'"), ('&lt;', '<'), ('&gt;', '>'), ('&nbsp;', ' ')]
_APOS_ALL = r"['`´‘’ʼʻ‛]"
_APOS_TUTUQ = r"['`´’ʼ]"

def _as_arr(x) -> pa.Array:
    if isinstance(x, pa.ChunkedArray):
        x = x.combine_chunks()
    if isinstance(x, pa.Array):
        if not (pa.types.is_string(x.type) or pa.types.is_large_string(x.type)):
            x = pc.cast(x, pa.string())
        return x
    if isinstance(x, pd.Series):
        return pa.array(x.astype(object).where(x.notna(), None), type=pa.string())
    return pa.array([v if isinstance(v, str) else None for v in x], type=pa.string())

def clean_base(x) -> pa.Array:
    """Skriptdan mustaqil tozalash: NFC, boshqaruv belgilari, bo'shliqlar, oddiy teg/entity."""
    a = _as_arr(x)
    a = pc.utf8_normalize(a, 'NFC')
    for e, r in _ENT:
        a = pc.replace_substring(a, e, r)
    a = pc.replace_substring_regex(a, _TAG, ' ')
    a = pc.replace_substring_regex(a, _CTRL, '')
    a = pc.replace_substring_regex(a, _WS, ' ')
    a = pc.utf8_trim(a, ' ')
    a = pc.if_else(pc.equal(pc.utf8_length(a), 0), pa.scalar(None, pa.string()), a)
    return a

def _count(a, pat):
    return pc.fill_null(pc.count_substring_regex(a, pat), 0).to_numpy(zero_copy_only=False).astype(np.int32)

def detect_script(a: pa.Array, thr: float = 0.6) -> np.ndarray:
    """Har bir matn uchun ustun skript: 'Latn' | 'Cyrl' | 'Arab' | '' (aniqlanmadi)."""
    L = _count(a, r'\p{L}')
    lat, cyr, ara = _count(a, r'\p{Latin}'), _count(a, r'\p{Cyrillic}'), _count(a, r'\p{Arabic}')
    out = np.full(len(a), '', dtype=object)
    Ls = np.maximum(L, 1)
    out[(lat / Ls >= thr) & (L > 0)] = 'Latn'
    out[(cyr / Ls >= thr) & (L > 0)] = 'Cyrl'
    out[(ara / Ls >= thr) & (L > 0)] = 'Arab'
    return out

def _fix_arab_py(s: str) -> str:
    s = s.replace('ـ', '')
    return ''.join(unicodedata.normalize('NFKC', ch) if (0xFB50 <= ord(ch) <= 0xFDFF or 0xFE70 <= ord(ch) <= 0xFEFC) else ch for ch in s)

def clean_script_specific(a: pa.Array, col: str) -> pa.Array:
    if col == 'uzn_Latn':
        # oʻ gʻ -> U+02BB ; tutuq belgisi -> U+02BC
        a = pc.replace_substring_regex(a, r"([OoGg])" + _APOS_ALL, r"\1ʻ")
        a = pc.replace_substring_regex(a, r"(\p{L})" + _APOS_TUTUQ + r"(\p{L})", r"\1ʼ\2")
    elif col.endswith('_Arab'):
        need = pc.fill_null(pc.match_substring_regex(a, r'[\x{0640}\x{FB50}-\x{FDFF}\x{FE70}-\x{FEFC}]'), False)
        if pc.any(need).as_py():
            py = a.to_pylist(); m = need.to_pylist()
            a = pa.array([_fix_arab_py(s) if (f and s) else s for s, f in zip(py, m)], type=pa.string())
    return a

def route(code: str, texts, force_col: str | None = None, script_thr: float = 0.6, trust_col: str | None = None):
    """
    Manba til kodi + matnlar -> (ustunlar: np.ndarray[str|None], matnlar: np.ndarray[str|None]).
    Skript har bir matn bo'yicha aniqlanadi; ruxsat etilmagan skriptdagi matn None bo'ladi.
    """
    if len(texts) == 0:
        return np.array([], dtype=object), np.array([], dtype=object)
    a = clean_base(texts)
    if trust_col:  # oltin manbalar: skript tekshiruvisiz, ustun oldindan ma'lum
        a = clean_script_specific(a, trust_col)
        out = np.array(a.to_pylist(), dtype=object)
        cols = np.array([trust_col if t is not None else None for t in out], dtype=object)
        return cols, out
    sc = detect_script(a, script_thr)
    smap = CODE_MAP.get(code.lower())
    if smap is None:
        raise KeyError(f'Noma\'lum til kodi: {code}')
    cols = np.array([smap.get(s) for s in sc], dtype=object)
    if force_col:
        want = force_col.split('_')[1]
        cols = np.where(sc == want, force_col, None).astype(object)
    out = np.array(a.to_pylist(), dtype=object)
    for c in set(x for x in cols if x):
        idx = np.nonzero(cols == c)[0]
        if c == 'uzn_Latn' or c.endswith('_Arab'):
            sub = clean_script_specific(pa.array(out[idx].tolist(), type=pa.string()), c)
            out[idx] = np.array(sub.to_pylist(), dtype=object)
    bad = np.array([t is None for t in out], dtype=bool) | np.array([c is None for c in cols], dtype=bool)
    out[bad] = None; cols[bad] = None
    return cols, out

def norm_key_arr(a) -> pa.Array:
    """Dublikat/pivot kaliti: kichik harf + harf/raqamdan boshqa hamma narsa olib tashlanadi."""
    a = _as_arr(a)
    a = pc.utf8_lower(a)
    a = pc.replace_substring_regex(a, r'[^\p{L}\p{N}]+', ' ')
    return pc.utf8_trim(a, ' ')

def norm_key(s: str) -> str:
    return re.sub(r'[\W_]+', ' ', s.lower(), flags=re.UNICODE).strip()

# ----------------------------------------------------------------------------
# 3. BLOK SAQLASH
# ----------------------------------------------------------------------------
REGISTRY = f'{BLOCKS}/_registry.json'

def register(source: str, **meta):
    """meta: tier, domain, license, align, origin, url, note, split"""
    reg = json.load(open(REGISTRY)) if os.path.exists(REGISTRY) else {}
    reg[source] = meta
    json.dump(reg, open(REGISTRY, 'w'), ensure_ascii=False, indent=1)

def save_block(df: pd.DataFrame, name: str):
    """df ustunlari: id, source, [doc], <til ustunlari>. Bo'sh qatorlar va bo'sh ustunlar tashlanadi."""
    lang_cols = [c for c in ALL_COLS if c in df.columns]
    df = df[['id', 'source'] + lang_cols].copy()
    for c in lang_cols:
        df[c] = df[c].astype(object).where(df[c].notna(), None)
    lang_cols = [c for c in lang_cols if df[c].notna().any()]
    df = df[['id', 'source'] + lang_cols]
    t = pa.Table.from_pandas(df, preserve_index=False, schema=pa.schema([('id', pa.string()), ('source', pa.string())] + [(c, pa.string()) for c in lang_cols]))
    pq.write_table(t, f'{BLOCKS}/{name}.parquet', compression='zstd')
    tk = [c for c in lang_cols if c in TURKIC_COLS]
    nt = df[tk].notna().sum(axis=1) if tk else pd.Series(0, index=df.index)
    print(f'[block] {name}: {len(df)} qator | turkiy ustunlar: {len(tk)} | >=2 turkiy: {int((nt >= 2).sum())} | barchasi to\'liq: {int((nt == len(tk)).sum())}', flush=True)
    return df

class Wide:
    """Kalit bo'yicha keng jadval yig'uvchi (kichik/o'rta, tabiiy kalitli manbalar uchun)."""
    def __init__(self):
        self.rows: dict[str, dict] = {}
    def add(self, keys, code, texts, source, force_col=None, overwrite=False, trust_col=None):
        cols, txt = route(code or 'en', list(texts), force_col=force_col, trust_col=trust_col)
        n = 0
        for k, c, t in zip(keys, cols, txt):
            if c is None:
                continue
            r = self.rows.setdefault(k, {'id': k, 'source': source})
            if overwrite or c not in r:
                r[c] = t; n += 1
        return n
    def df(self):
        return pd.DataFrame(list(self.rows.values()))
