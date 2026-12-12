#!/usr/bin/env python3
"""MST · 1-qatlam: har qanday turkiy yozuvni Umumiy turkiy alifboga (UTA, 34 harf) o'tkazish.

translit(text, col) -> faqat UTA harflaridan iborat kichik harfli satr.
col = '<ISO 639-3>_<ISO 15924>' (masalan kaz_Cyrl, uzn_Latn, uig_Arab) yoki maxsus: 'sav' (turkologik transkripsiya), 'pt' (prototurkiy).

Tamoyillar:
  * bitta tovush = bitta harf; digraf va apostrof yo'q; cho'ziqlik belgilanmaydi (qo'sh unli manbada bo'lsa saqlanadi, ovoz berishda hal bo'ladi);
  * [w] uchun UTAda alohida harf yo'q -> v;  ц -> ts;  hamza/ayn/tutuq belgisi tushiriladi;
  * q/ğ harfi yo'q imlolarda (turk, qirg'iz, oltoy, tuva, no'g'ay, tatar-kirill, turkman, gagauz) orqa qator unli yonidagi k/g -> q/ğ.
"""
import re, unicodedata as ud

CTA = "abcçdeəfgğhxıijkqlmnñoöprsştuūüvyz"
CTA_SET = set(CTA)
VOW = set("aəeıioöuūü"); BACK = set("aıouū"); FRONT = set("əeiöü")
APOS = "ʻʼ'‘’`´ʹʿʾ"

def lower_tr(s): return s.replace('İ', 'i').replace('I', 'ı').lower()
DOTLESS = {'tur', 'azj', 'crh', 'gag', 'tat', 'ota', 'bgx', 'uum', 'kdr'}

def backify(w, k=True, g=False, g_noninitial=False):
    """k->q (va g->ğ) agar eng yaqin unli orqa qator bo'lsa."""
    if 'k' not in w and 'g' not in w: return w
    out = list(w); n = len(w)
    for i, ch in enumerate(w):
        if not ((ch == 'k' and k) or (ch == 'g' and (g or (g_noninitial and i > 0)))): continue
        v = None
        if i + 1 < n and w[i + 1] in VOW: v = w[i + 1]
        elif i > 0 and w[i - 1] in VOW: v = w[i - 1]
        else:
            for d in range(2, n):
                if i + d < n and w[i + d] in VOW: v = w[i + d]; break
                if i - d >= 0 and w[i - d] in VOW: v = w[i - d]; break
        if v in BACK: out[i] = 'q' if ch == 'k' else 'ğ'
    return ''.join(out)

def front_word(w):
    vs = [c for c in w if c in VOW]
    return bool(vs) and all(c in FRONT for c in vs)

# ------------------------------------------------------------------ lotin
LAT = {
 'tur': ({'â': 'a', 'î': 'i', 'û': 'u', 'w': 'v', 'q': 'k', 'x': 'ks'}, dict(k=True)),
 'azj': ({'w': 'v'}, None),
 'tuk': ({'ä': 'ə', 'j': 'c', 'ž': 'j', 'ň': 'ñ', 'y': 'ı', 'ý': 'y', 'w': 'v'}, dict(k=True, g_noninitial=True)),
 'gag': ({'ä': 'ə', 'ê': 'e', 'ţ': 'ts', 'ț': 'ts', 'â': 'a', 'w': 'v'}, dict(k=True)),
 'crh': ({'â': 'a', 'w': 'v'}, None),
 'tat': ({'ä': 'ə', 'w': 'v', 'í': 'ı', 'â': 'a', 'é': 'e', 'ə': 'ə'}, None),
 'kaa': ({'á': 'ə', 'ǵ': 'ğ', 'ń': 'ñ', 'ó': 'ö', 'ú': 'ü', 'í': 'ı', 'w': 'v', 'c': 'ts'}, None),
 'ota': ({'â': 'a', 'î': 'i', 'û': 'u', 'w': 'v'}, dict(k=True)),
}
GEN_LAT = {  # turkologik transkripsiya, IPA va boshqa lotin yozuvlari
 'ä': 'ə', 'æ': 'ə', 'ɛ': 'e', 'ë': 'e', 'é': 'e', 'ė': 'e', 'ẹ': 'e', 'ē': 'e', 'è': 'e', 'ê': 'e', 'ā': 'a', 'á': 'a', 'à': 'a', 'â': 'a', 'ɑ': 'a', 'å': 'a', 'ă': 'a',
 'ï': 'ı', 'ɨ': 'ı', 'ɯ': 'ı', 'ī': 'i', 'í': 'i', 'î': 'i', 'ì': 'i', 'ĭ': 'i', 'ɪ': 'i', 'ō': 'o', 'ó': 'o', 'ɔ': 'o', 'ò': 'o', 'ô': 'o', 'ŏ': 'o', 'ø': 'ö', 'œ': 'ö', 'ȫ': 'ö', 'ő': 'ö', 'ɵ': 'ö',
 'ū': 'u', 'ú': 'u', 'û': 'u', 'ù': 'u', 'ŭ': 'u', 'ʊ': 'u', 'ǖ': 'ü', 'ű': 'ü', 'ʏ': 'ü', 'ʉ': 'ü', 'ÿ': 'ü',
 'š': 'ş', 'ʃ': 'ş', 'ʂ': 'ş', 'ś': 's', 'ṣ': 's', 'č': 'ç', 'ć': 'ç', 'ž': 'j', 'ʒ': 'j', 'ʐ': 'j', 'ź': 'z', 'ǰ': 'c', 'ǯ': 'c', 'ǧ': 'c', 'ɟ': 'c', 'ĵ': 'c',
 'ŋ': 'ñ', 'ň': 'ñ', 'ń': 'n', 'ɲ': 'ny', 'γ': 'ğ', 'ɣ': 'ğ', 'ġ': 'ğ', 'ʁ': 'ğ', 'ǵ': 'g', 'χ': 'x', 'ḫ': 'x', 'ẖ': 'x', 'ḥ': 'h', 'ħ': 'h', 'ɦ': 'h', 'ḳ': 'q', 'ķ': 'k',
 'w': 'v', 'β': 'b', 'δ': 'd', 'ð': 'd', 'ḏ': 'd', 'θ': 's', 'ṭ': 't', 'ť': 't', 'ɫ': 'l', 'ľ': 'l', 'ł': 'l', 'ř': 'r', 'ɾ': 'r', 'ʔ': '', 'ː': '', 'ʲ': '', 'ʰ': '', 'ʷ': '', 'ɡ': 'g', 'ţ': 'ts',
}
def _lat_generic(s, j_is_y=False, proto=False):
    s = s.replace('dž', 'c').replace('dʒ', 'c').replace('tʃ', 'ç').replace('ts', 'ts').replace('d͡ʒ', 'c').replace('t͡ʃ', 'ç')
    if proto: s = s.replace('lᶴ', 'ş').replace('rᶻ', 'z').replace('ĺ', 'ş').replace('ŕ', 'z').replace('ń', 'y').replace('ĺ', 'ş').replace('ŕ', 'z')
    out = []
    for ch in ud.normalize('NFC', s):
        if ch in GEN_LAT: out.append(GEN_LAT[ch])
        elif ch == 'j' and j_is_y: out.append('y')
        else:
            if ch not in CTA_SET:      # noma'lum diakritika: asos harfga tushirish
                b = ud.normalize('NFD', ch)[0]
                ch = GEN_LAT.get(b, b)
            out.append(ch)
    return ''.join(out)

def _uzn_latn(s):
    s = re.sub(f"o[{APOS}]", 'ö', s); s = re.sub(f"g[{APOS}]", 'ğ', s)
    s = s.replace('sh', 'ş').replace('ch', 'ç').replace('ng', 'ñ').replace('ts', 'ts')
    return s.translate(str.maketrans({'j': 'c', 'w': 'v', 'c': 's'}))
def _kaa_latn(s):
    for a, b in (('a', 'ə'), ('g', 'ğ'), ('n', 'ñ'), ('o', 'ö'), ('u', 'ü'), ('i', 'ı')): s = re.sub(f"{a}[{APOS}]", b, s)
    s = s.replace('sh', 'ş').replace('ch', 'ç')
    return ''.join(LAT['kaa'][0].get(c, c) for c in s)
def _uig_latn(s):
    s = s.replace('ch', 'ç').replace('sh', 'ş').replace('gh', 'ğ').replace('ng', 'ñ').replace('zh', 'j')
    s = s.replace('é', 'E').replace('ë', 'E').replace('e', 'ə').replace('E', 'e')
    return s.translate(str.maketrans({'j': 'c', 'w': 'v'}))
def _kaz_latn(s):
    s = re.sub(r'y(?=[aou])', 'Y', s)
    s = s.translate(str.maketrans({'ä': 'ə', 'ï': 'i', 'ý': 'y', 'é': 'e', 'w': 'v', 'y': 'ı', 'c': 's', 'ū': 'u', 'á': 'ə', 'ó': 'ö', 'ú': 'ü', 'ǵ': 'ğ', 'ń': 'ñ'}))
    return s.replace('Y', 'y')

# ------------------------------------------------------------------ kirill
CYR = dict(zip("абвгдежзийклмнопрстуфхцчшщъыьэ", ['a', 'b', 'v', 'g', 'd', 'e', 'j', 'z', 'i', 'y', 'k', 'l', 'm', 'n', 'o', 'p', 'r', 's', 't', 'u', 'f', 'x', 'ts', 'ç', 'ş', 'şç', '', 'ı', '', 'e']))
CYR_X = {  # umumiy qo'shimcha harflar (til jadvalida bo'lmasa shu ishlatiladi)
 'ә': 'ə', 'ө': 'ö', 'ү': 'ü', 'ұ': 'u', 'ў': 'v', 'і': 'i', 'ї': 'yi', 'ң': 'ñ', 'ҥ': 'ñ', 'ӈ': 'ñ', 'ғ': 'ğ', 'ҕ': 'ğ', 'қ': 'q', 'ҡ': 'q', 'ӄ': 'q', 'һ': 'h', 'ҳ': 'h', 'җ': 'c', 'ҷ': 'c', 'ӌ': 'c', 'ј': 'c', 'ҹ': 'c',
 'ӧ': 'ö', 'ӱ': 'ü', 'ӳ': 'ü', 'ӑ': 'ı', 'ӗ': 'i', 'ҫ': 's', 'ҙ': 'z', 'ҝ': 'g', 'ӣ': 'i', 'ӯ': 'u', 'ӓ': 'ə', 'є': 'e',
}
CYR_L = {
 'kaz': {'щ': 'şş'}, 'kir': {'ж': 'c'}, 'tat': {}, 'bak': {}, 'chv': {}, 'sah': {}, 'tyv': {}, 'kjh': {}, 'alt': {}, 'cjs': {}, 'dlg': {},
 'nog': {}, 'kum': {'ж': 'c'}, 'krc': {'ё': 'ö', 'ю': 'ü'}, 'crh': {}, 'uzn': {'ў': 'ö', 'ж': 'c'}, 'uig': {}, 'azj': {'г': 'q', 'ј': 'y'}, 'tuk': {}, 'kaa': {}, 'sty': {'ц': 'ç'},
}
CYR_DIG = {  # digraflar (uzun birinchi)
 'sah': [('дь', 'c'), ('нь', 'ny')], 'dlg': [('дь', 'c'), ('нь', 'ny')], 'alt': [('дь', 'c'), ('нь', 'ny')],
 'nog': [('аь', 'ə'), ('оь', 'ö'), ('уь', 'ü'), ('нъ', 'ñ'), ('дж', 'c')],
 'kum': [('къ', 'q'), ('гъ', 'ğ'), ('гь', 'h'), ('нг', 'ñ'), ('оь', 'ö'), ('уь', 'ü'), ('аь', 'ə'), ('дж', 'c')],
 'krc': [('къ', 'q'), ('гъ', 'ğ'), ('нг', 'ñ'), ('нъ', 'ñ'), ('дж', 'c')],
 'crh': [('къ', 'q'), ('гъ', 'ğ'), ('нъ', 'ñ'), ('дж', 'c')],
 'tat': [('къ', 'q'), ('гъ', 'ğ')], 'bak': [], 'uzn': [('нг', 'ñ')],
}
YE_INITIAL = {'tat', 'bak', 'chv', 'uzn', 'nog', 'kum', 'krc', 'crh', 'sty', 'tyv'}      # so'z boshida/unlidan keyin е = ye
U_GLIDE = {'kaz', 'kaa', 'tat', 'bak', 'nog', 'kum', 'krc', 'sty', 'crh'}                # unlidan keyingi у/ү = [w] -> v
UMLAUT_AFTER_C = {'kum', 'crh', 'nog'}                                                   # undoshdan keyin ё/ю = ö/ü
BACKIFY_CYR = {'kir': dict(k=True, g=True), 'alt': dict(k=True, g=True), 'tyv': dict(k=True, g=True), 'nog': dict(k=True, g=True), 'tat': dict(k=True, g=True),
               'tuk': dict(k=True, g_noninitial=True), 'sty': dict(k=True, g=True), 'atv': dict(k=True, g=True), 'clw': dict(k=True, g=True)}
RU_LOAN = re.compile('[вфцчщэъьё]')
CYR_V = set('аәеёиоөуұүыіэюяӧӱӳӑӗ')

def _cyr(s, lang):
    for a, b in CYR_DIG.get(lang, []): s = s.replace(a, '\x00' + b + '\x00')
    tab = CYR_L.get(lang, {}); out = []; n = len(s); i = 0; lit = False
    while i < n:
        ch = s[i]
        if ch == '\x00': lit = not lit; i += 1; continue
        if lit: out.append(ch); i += 1; continue
        prev = s[i - 1] if i > 0 else ''
        prev_v = prev in CYR_V; start = (i == 0) or not prev.isalpha()
        if ch == 'е':
            out.append('ye' if lang in YE_INITIAL and (start or prev_v or prev in 'ъь') else 'e')
        elif ch in 'ёюя':
            if ch in tab: out.append(tab[ch])
            elif ch in 'ёю' and lang in UMLAUT_AFTER_C and not (start or prev_v or prev in 'ъь'): out.append('ö' if ch == 'ё' else 'ü')
            else: out.append({'ё': 'yo', 'ю': 'yu', 'я': 'ya'}[ch])
        elif ch in 'уү' and lang in U_GLIDE:
            nxt = s[i + 1] if i + 1 < n else ''
            if prev_v or (start and nxt in CYR_V): out.append('v')
            elif lang in ('kaz', 'kaa') and ch == 'у' and not start and not RU_LOAN.search(s) and not re.search('[аеыіұүөә].*о', s): out.append('uv')
            else: out.append('u' if ch == 'у' else 'ü')
        elif ch in tab: out.append(tab[ch])
        elif ch in CYR_X: out.append(CYR_X[ch])
        elif ch in CYR: out.append(CYR[ch])
        else: out.append(ch)
        i += 1
    w = ''.join(out)
    if ('yu' in w or 'ya' in w) and lang not in ('uzn', 'chv', 'sah', 'dlg'):                     # old qator so'zlarda ю/я = yü/yə
        rest = w.replace('yu', '').replace('ya', '')
        if front_word(rest): w = w.replace('yu', 'yü').replace('ya', 'yə')
    if lang in ('tat', 'bak', 'sty') and 'ye' in w:
        rest = w.replace('ye', '')
        if any(c in BACK for c in rest) and not any(c in FRONT for c in rest): w = w.replace('ye', 'yı')
    return w

# ------------------------------------------------------------------ arab
UIG_AR = {'ا': 'a', 'ە': 'ə', 'ب': 'b', 'پ': 'p', 'ت': 't', 'ج': 'c', 'چ': 'ç', 'خ': 'x', 'د': 'd', 'ر': 'r', 'ز': 'z', 'ژ': 'j', 'س': 's', 'ش': 'ş', 'غ': 'ğ', 'ف': 'f', 'ق': 'q', 'ك': 'k', 'ک': 'k', 'گ': 'g', 'ڭ': 'ñ',
          'ل': 'l', 'م': 'm', 'ن': 'n', 'ھ': 'h', 'ه': 'h', 'و': 'o', 'ۇ': 'u', 'ۆ': 'ö', 'ۈ': 'ü', 'ۋ': 'v', 'ې': 'e', 'ى': 'i', 'ي': 'y', 'ی': 'y', 'ئ': '', 'ء': ''}
GEN_AR = {'ا': 'a', 'آ': 'a', 'أ': 'a', 'إ': 'i', 'ب': 'b', 'پ': 'p', 'ت': 't', 'ث': 's', 'ج': 'c', 'چ': 'ç', 'ح': 'h', 'خ': 'x', 'د': 'd', 'ذ': 'z', 'ر': 'r', 'ز': 'z', 'ژ': 'j', 'س': 's', 'ش': 'ş', 'ص': 's', 'ض': 'z',
          'ط': 't', 'ظ': 'z', 'ع': '', 'غ': 'ğ', 'ف': 'f', 'ق': 'q', 'ك': 'k', 'ک': 'k', 'گ': 'g', 'ڭ': 'ñ', 'ݣ': 'ñ', 'ڴ': 'ñ', 'ل': 'l', 'م': 'm', 'ن': 'n', 'ه': 'h', 'ھ': 'h', 'ة': 'ə', 'ۀ': 'ə', 'ە': 'ə',
          'و': 'u', 'ۇ': 'u', 'ۆ': 'ö', 'ۈ': 'ü', 'ۏ': 'o', 'ؤ': 'ö', 'ۋ': 'v', 'ۉ': 'u', 'ی': 'i', 'ي': 'i', 'ى': 'ı', 'ې': 'e', 'ێ': 'e', 'ؽ': 'ı', 'ئ': '', 'ء': '', 'ٴ': '', 'ٵ': 'ə', 'ٶ': 'ö', 'ٷ': 'ü', 'ٸ': 'i'}
def _arab(s, lang):
    s = re.sub('[ً-ٰٟـ‌‍]', '', s)
    if lang == 'uig': return ''.join(UIG_AR.get(c, c) for c in s)
    if lang == 'kaz':
        front = 'ٴ' in s or 'ء' in s
        w = ''.join({'ع': 'ğ', 'و': 'o', 'ۋ': 'v', 'ى': 'ı', 'ي': 'i', 'ە': 'e'}.get(c, GEN_AR.get(c, c)) for c in s)
        return w.translate(str.maketrans('aouı', 'əöüi')) if front else w
    out = []; n = len(s)
    for i, c in enumerate(s):
        start = i == 0 or not s[i - 1].isalpha(); nxt = s[i + 1] if i + 1 < n else ''
        if c == 'و': out.append('v' if (start and nxt in 'اآیيه') or (i > 0 and s[i - 1] in 'اآ' and nxt) else 'u')
        elif c in 'یي': out.append('y' if start or nxt in 'اآو' or (i > 0 and s[i - 1] in 'اآو') else 'i')
        elif c in 'هھ' and not nxt.isalpha() and i > 0: out.append('ə')
        else: out.append(GEN_AR.get(c, c))
    return ''.join(out)
ABJAD = {'azb_Arab', 'uzs_Arab', 'ota_Arab', 'chg_Arab', 'qxq_Arab', 'xqa_Arab', 'oat_Arab', 'xbo_Arab', 'zkh_Arab', 'klj_Arab', 'kmz_Arab'}   # unlilar to'liq yozilmaydi: taxminiy

# ------------------------------------------------------------------ umumiy
_keep = re.compile(f"[^{CTA} \\-]")
def translit(text, col):
    if text is None: return ''
    lang, _, script = col.partition('_')
    s = ud.normalize('NFC', str(text)).strip()
    if col == 'pt' or lang == 'pt':
        s = re.sub(r'\(.*?\)', '', s.lstrip('*').lower()).replace('-', '')
        w = _lat_generic(s, proto=True); w = backify(w, k=True, g=True)
    elif col == 'sav' or script == 'Tran':
        w = _lat_generic(s.lower().replace('-', ''))
    elif script == 'Latn':
        s = lower_tr(s) if lang in DOTLESS else s.lower()
        if lang == 'uzn': w = _uzn_latn(s)
        elif lang == 'kaa': w = _kaa_latn(s)
        elif lang == 'uig': w = _uig_latn(s)
        elif lang == 'kaz': w = _kaz_latn(s)
        elif lang in LAT:
            tab, bk = LAT[lang]; w = ''.join(tab[c] if c in tab else (c if c in CTA_SET or c in ' -' else _lat_generic(c)) for c in s)
            if bk: w = ' '.join(backify(x, **bk) for x in w.split(' '))
        else: w = _lat_generic(s)
        w = re.sub(f"[{APOS}]", '', w)
    elif script == 'Cyrl':
        s = s.lower(); w = ' '.join(_cyr(x, lang) for x in s.split(' '))
        if lang in BACKIFY_CYR: w = ' '.join(backify(x, **BACKIFY_CYR[lang]) for x in w.split(' '))
    elif script == 'Arab':
        w = ' '.join(_arab(x, lang) for x in s.split(' '))
    else: return ''
    w = _keep.sub('', w)
    return re.sub(r'\s+', ' ', w).strip(' -')

if __name__ == '__main__':
    T = [('kaz_Cyrl', 'қазақ тілі жұлдыз су туған үй жақсы'), ('kir_Cyrl', 'кыргыз тили тоо жылдыз жакшы көз'), ('tat_Cyrl', 'татар теле тау йолдыз яхшы күз ел егет'), ('bak_Cyrl', 'башҡорт теле тау йондоҙ яҡшы күҙ өс'),
         ('uzn_Latn', "oʻzbek tili togʻ yulduz yaxshi koʻz ming"), ('uzn_Cyrl', 'ўзбек тили тоғ юлдуз яхши кўз минг'), ('uig_Arab', 'ئۇيغۇر تىلى تاغ يۇلتۇز ياخشى كۆز'), ('tur_Latn', 'Türk dili dağ yıldız iyi göz kara ISI İyi'),
         ('azj_Latn', 'Azərbaycan dili dağ ulduz yaxşı göz qara'), ('tuk_Latn', 'türkmen dili dag ýyldyz gowy göz gara'), ('chv_Cyrl', 'чӑваш чӗлхи ту ҫӑлтӑр лайӑх куҫ'), ('sah_Cyrl', 'саха тыла хайа сулус үчүгэй харах'),
         ('tyv_Cyrl', 'тыва дыл даг сылдыс эки карак'), ('kjh_Cyrl', 'хакас тілі тағ чылтыс чахсы харах'), ('alt_Cyrl', 'алтай тил туу јылдыс јакшы кӧс'), ('crh_Latn', 'qırımtatar tili dağ yıldız yahşı köz'),
         ('kaa_Latn', "qaraqalpaq tili taw juldız jaqsı kóz"), ('kum_Cyrl', 'къумукъ тил тав юлдуз яхшы гёз'), ('krc_Cyrl', 'къарачай тил тау джулдуз ахшы кёз'), ('nog_Cyrl', 'ногай тил тав юлдыз яхшы коьз'),
         ('gag_Latn', 'gagauz dili daa yıldız ii göz'), ('azb_Arab', 'آذربایجان دیلی داغ اولدوز'), ('kaz_Arab', 'قازاق ٴتىلى'), ('pt', '*yultuŕ'), ('pt', '*kȫk'), ('sav', 'jïldïz')]
    for c, t in T: print(f'{c:9s} {t}  ->  {translit(t, c)}')
