#!/usr/bin/env python3
"""z_alphabet — Common Turkic Alphabet (2024) belgilar spetsifikatsiyasi (docs/common-turkic-alphabet.md).
Harflar va IPA/ST qiymatlari Turkiy Akademiya e'lon qilgan Deklaratsiya (Boku, 2024-09-11) jadvalidan olingan;
Unicode kod nuqtalari va nomlari unicodedata orqali hisoblanadi."""
import unicodedata as ud, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT
L = [  # (katta, kichik, IPA, ST, izoh)
 ('A','a','ɑ','ɑ',''), ('B','b','b','b',''), ('C','c','ʤ','ǯ','IPA digraph ʤ = d͡ʒ'), ('Ç','ç','ʧ','č','IPA digraph ʧ = t͡ʃ'), ('D','d','d','d',''), ('E','e','e','e',''),
 ('Ə','ə','æ','ä','printed as "Əə (Ää)"; alternative form Ä ä (U+00C4, U+00E4)'), ('F','f','f','f',''), ('G','g','g','g',''), ('Ğ','ğ','ɰ','ɣ',''), ('H','h','h','h',''), ('X','x','χ','x',''),
 ('I','ı','ɯ','y','dotless pair: I ↔ ı'), ('İ','i','i','i','dotted pair: İ ↔ i'), ('J','j','ʒ','ž',''), ('K','k','k','k',''), ('Q','q','q','q',''), ('L','l','l','l',''), ('M','m','m','m',''), ('N','n','n','n',''),
 ('Ñ','ñ','ŋ','ŋ',''), ('O','o','o','o',''), ('Ö','ö','œ','ö',''), ('P','p','p','p',''), ('R','r','r','r',''), ('S','s','s','s',''), ('Ş','ş','ʃ','š',''), ('T','t','t','t',''), ('U','u','u','u',''),
 ('Ū','ū','ʊ','ū',''), ('Ü','ü','ʏ','ü',''), ('V','v','v','v',''), ('Y','y','j','j',''), ('Z','z','z','z','')]
assert len(L) == 34
cp = lambda c: 'U+%04X' % ord(c)
NAT = {  # Unicode CLDR (cldr-json, main exemplarCharacters), 2026-12-12 da olingan
 'tr': set('abcçdefgğhıijklmnoöprsştuüvyz'), 'az': set('abcçdeəfgğhxıijkqlmnoöprsştuüvyz'),
 'tk': set('abçdeäfghijžklmnňoöprsştuüwyýz'), 'uz': set('abdefghijklmnopqrstuvxyz')}
for u, l, *_ in L:
    assert ud.normalize('NFC', u) == u and ud.normalize('NFC', l) == l
up = ' '.join(x[0] for x in L); lo = ' '.join(x[1] for x in L)
rows = []
for i, (u, l, ipa, st, note) in enumerate(L, 1):
    rows.append(f"| {i} | **{u}** | **{l}** | {cp(u)} | {cp(l)} | [{ipa}] | [{st}] | {note} |")
names = []
for i, (u, l, *_ ) in enumerate(L, 1):
    if ord(u) > 127 or ord(l) > 127:
        nfd = ' + '.join(cp(c) for c in ud.normalize('NFD', l))
        names.append(f"| {u} {l} | {cp(u)} {ud.name(u)} | {cp(l)} {ud.name(l)} | {nfd if len(ud.normalize('NFD', l)) > 1 else '—'} |")
def mark(loc, l): return '✓' if l in NAT[loc] else '·'
nat = [f"| {u} {l} | {mark('tr', l)} | {mark('az', l)} | {mark('tk', l)} | {mark('uz', l)} |" for u, l, *_ in L if not all(l in NAT[k] for k in NAT)]
csv = ['order,upper,lower,upper_codepoint,lower_codepoint,ipa,st,alt_upper,alt_lower,in_tr,in_az,in_tk,in_uz']
for i, (u, l, ipa, st, note) in enumerate(L, 1):
    alt = ('Ä', 'ä') if u == 'Ə' else ('', '')
    csv.append(','.join([str(i), u, l, cp(u), cp(l), ipa, st, alt[0], alt[1]] + [str(int(l in NAT[k])) for k in ('tr', 'az', 'tk', 'uz')]))
MD = f"""# Common Turkic Alphabet (2024): character specification

This file states exactly which characters the Common Turkic Alphabet (CTA) is written with, down to Unicode code points, and where each fact comes from. It records what the official sources say and adds nothing of its own: no spelling rules or per-language transliteration rules are invented here.

**Qisqacha (o'zbekcha).** Umumiy turkiy alifbo 34 ta lotin harfidan iborat. U Turkiy dunyo umumiy alifbo komissiyasining 2024-yil 9–11-sentabrdagi Boku yig'ilishida kelishilgan va Turkiy Akademiya prezidenti imzolagan Deklaratsiyada e'lon qilingan. Turk alifbosidagi 29 harfga beshta harf qo'shilgan: **Ə** (muqobili **Ä**), **X**, **Q**, **Ñ**, **Ū**. Quyida har bir harfning aniq Unicode belgisi, Deklaratsiyadagi IPA qiymati, adashtirib yuboriladigan o'xshash belgilar va katta-kichik harf qoidalari berilgan.

## 1. Status and provenance

| Fact | Detail | Source |
|---|---|---|
| Body | Turkic World Common Alphabet Commission, working under the Turkic Academy in coordination with the Secretariat of the Organization of Turkic States (OTS) | [1], [2] |
| Meeting | Third meeting of the Commission, Baku, 9–11 September 2024; earlier meetings on 29 May 2023 (Astana) and 6 May 2024 (Baku) | [1] |
| Document | *Declaration on Common Turkic Alphabet*, dated Baku, 11 September 2024, signed for the Commission by the President of the Turkic Academy, Prof. Dr. Shahin Mustafayev; published by the Academy on 16 September 2024 | [1], [2], [5] |
| Size | 34 letters, Latin-based | [1] |
| Design principle | "each distinct phoneme should correspond to a single letter" | [1] |
| Basis | A revision of the 34-letter Latin-based project proposed by scholars in 1991 | [1] |
| Legal force | Commission decisions are advisory recommendations to the relevant authorities; each state decides on its own orthography | [2], [8] |

## 2. The 34 letters

Order, letter forms and phonetic values are exactly those of the table in the Declaration [1]. *IPA* is the International Phonetic Alphabet value printed there. *ST* is the Latin-based Turkological transcription the Declaration cites (adopted by the editorial board of the journal *Sovetskaya Tyurkologiya*, 1974).

| № | Upper | Lower | Upper code point | Lower code point | IPA | ST | Note |
|---:|:---:|:---:|---|---|:---:|:---:|---|
{chr(10).join(rows)}

Copy-ready strings (NFC, in alphabet order):

```text
{up}
{lo}
```

### What differs from the Turkish alphabet

The Turkish alphabet has 29 letters. The CTA keeps all 29 and adds five: **Ə ə** (or Ä ä), **X x**, **Q q**, **Ñ ñ**, **Ū ū**.

### The Ə / Ä letter

The Declaration prints letter 7 as "Əə (Ää)": the schwa first, A with diaeresis in parentheses. It does not explain the parentheses. This file treats **Ə ə** as the primary form and **Ä ä** as the alternative form of the same letter, which is how the table reads.

## 3. Exact Unicode characters

All letters exist as single precomposed code points. Store and exchange CTA text in Unicode Normalization Form C (NFC). The decomposed (NFD) sequences are listed so that they can be recognised and normalised.

| Letter | Uppercase | Lowercase | NFD of lowercase |
|:---:|---|---|---|
{chr(10).join(names)}
| Ä ä (alternative of Ə ə) | U+00C4 LATIN CAPITAL LETTER A WITH DIAERESIS | U+00E4 LATIN SMALL LETTER A WITH DIAERESIS | U+0061 + U+0308 |

### Look-alike characters that are not CTA letters

| Use | Do not use | Why it matters |
|---|---|---|
| Ə ə — U+018F, U+0259 (Latin schwa) | Ә ә — U+04D8, U+04D9 (Cyrillic schwa); Ǝ ǝ — U+018E, U+01DD (turned E) | Identical on screen, different characters. The Cyrillic schwa is the letter of Kazakh, Tatar and Bashkir Cyrillic text. |
| Ñ ñ — U+00D1, U+00F1 (tilde) | Ň ň — U+0147, U+0148 (caron, Turkmen); Ŋ ŋ — U+014A, U+014B (eng); Ń ń — U+0143, U+0144 (acute, Karakalpak) | Several press reports printed the CTA letter as Ň; the Declaration has Ñ. |
| Ū ū — U+016A, U+016B (macron) | Û û — U+00DB, U+00FB (circumflex); Ŭ ŭ — U+016C, U+016D (breve); Ú ú — U+00DA, U+00FA (acute) | Several press reports printed Ŭ or Û; the Declaration has Ū. |
| Ş ş — U+015E, U+015F (cedilla) | Ș ș — U+0218, U+0219 (comma below, Romanian) | Different code points; search and sorting break. |
| Ğ ğ — U+011E, U+011F (breve) | Ǧ ǧ — U+01E6, U+01E7 (caron) | Different code points. |
| ı — U+0131 (dotless i); İ — U+0130 (dotted capital) | і — U+0456 (Cyrillic i); plain I/i used for the wrong member of the pair | See casing rules below. |
| Latin a c e o p x y | Cyrillic а с е о р х у | Homoglyphs from mixed keyboards; a single one makes a word unsearchable. |

## 4. Casing: the two I letters

The CTA has two separate letters, as in Turkish and Azerbaijani:

| Letter | Uppercase | Lowercase |
|---|---|---|
| dotless (№ 13) | I — U+0049 | ı — U+0131 |
| dotted (№ 14) | İ — U+0130 | i — U+0069 |

Default Unicode case conversion pairs I with i, which is wrong for CTA text. Use the Turkic tailoring that Unicode defines for Turkish and Azerbaijani (`SpecialCasing.txt`, languages `tr` and `az`), for example ICU or `toLocaleLowerCase('tr')`. In Python, which has no locale-aware `str.lower()`:

```python
def cta_lower(s: str) -> str:
    return s.replace('I', 'ı').replace('İ', 'i').lower()

def cta_upper(s: str) -> str:
    return s.replace('i', 'İ').replace('ı', 'I').upper()
```

## 5. Alphabetical order

The order is the order of the Declaration's table:

```text
{up}
```

This is the order of the Azerbaijani Latin alphabet with **Ñ** inserted after N and **Ū** inserted after U. X follows H and Q follows K, as in Azerbaijani, not at their positions in the basic Latin alphabet.

## 6. Relation to the 1991 project

The 1991 project (Marmara University symposium, 18–20 November 1991) also had 34 letters: the 29 Turkish letters plus Ä, Ñ, Q, W, X [3], [4].

| | 1991 project | 2024 Declaration |
|---|---|---|
| Letters beyond Turkish | Ä, Ñ, Q, W, X | Ə (Ä), Ñ, Q, X, Ū |
| W | present | absent |
| Ū | absent | present, IPA [ʊ] |
| /æ/ letter | Ä | Ə, with Ä as the form in parentheses |
| Order | Turkish order with the extra letters inserted (… P Q R … V W X Y Z) | Azerbaijani-type order (… H X I İ J K Q L …) |

## 7. CTA letters in the national Latin alphabets in use

Checked against the standard exemplar character sets in Unicode CLDR (locales `tr`, `az`, `tk`, `uz`) [9]. Only letters that are missing from at least one of the four alphabets are listed; ✓ = present, · = absent.

| CTA letter | Turkish | Azerbaijani | Turkmen | Uzbek (1995 Latin) |
|:---:|:---:|:---:|:---:|:---:|
{chr(10).join(nat)}

- **Turkish** lacks ə, x, q, ñ, ū.
- **Azerbaijani** lacks only ñ and ū.
- **Turkmen** writes several of the same sounds with its own letters: ä, ň, ý, ž, w, and uses y for the back unrounded vowel.
- **Uzbek** (alphabet in force since 1995) uses the digraphs sh, ch, ng and the letters oʻ, gʻ with U+02BB, plus the apostrophe-like tutuq belgisi U+02BC.
- Kazakh and Kyrgyz are officially written in Cyrillic.

## 8. Developments after the Declaration

| Date | Event | Source |
|---|---|---|
| 2025 | At the 12th OTS Summit the leaders were presented with books printed in the 34-letter alphabet. | [6] |
| 2025 | The OTS Secretary General said the alphabet is not meant to replace national alphabets or to be imposed at state level. | [7] |
| 15 June 2026 | Fourth meeting of the Commission, Astana: alphabet proposals for Kazakh and Kyrgyz based on the CTA were approved, and a declaration on coordinated implementation was signed. The letter lists of these two proposals were not available in the sources consulted. | [8], [10] |
| 11 September 2026 | The Turkic Academy reported that Uzbekistan plans a phased move to an updated Latin alphabet of 28 letters and one apostrophe, in which Sh, Ch, Oʻ, Gʻ become Ş, Ç, Ö, Ğ; first-grade textbooks from 2027, full renewal of school textbooks by 2031, starting once the relevant law is in force. | [11] |

## 9. A defect in the published PDF

The text layer of the Declaration PDF downloaded from the Turkic Academy page on 12 December 2026 does not match the printed table in four places. The printed glyphs are unambiguous; the embedded characters are not the right ones. Text copied from that PDF therefore needs correcting.

| Cell | Embedded in the PDF | Correct character |
|---|---|---|
| Letter 7 | Ә ә — U+04D8, U+04D9 (Cyrillic schwa) | Ə ə — U+018F, U+0259 (Latin schwa) |
| IPA of E | е — U+0435 (Cyrillic) | e — U+0065 |
| IPA and ST of O | о — U+043E (Cyrillic) | o — U+006F |
| IPA of J | ȝ — U+021D (yogh) | ʒ — U+0292 (ezh) |

## 10. What this alphabet does not define

- Spelling rules for any individual language, including which letter a given Cyrillic or Arabic-script letter maps to.
- Letters outside the 34 for sounds of individual languages.
- Punctuation, apostrophes or digraphs.

In this dataset no text has been transliterated into the CTA. Every column keeps the orthography of its source (`uzn_Latn`, `uzn_Cyrl`, `kaz_Cyrl`, `uig_Arab`, …).

## 11. Machine-readable table

`in_tr`, `in_az`, `in_tk`, `in_uz` are 1 when the lowercase letter is in the CLDR exemplar set of that locale.

```csv
{chr(10).join(csv)}
```

## References

All retrieved on 12 December 2026.

1. Turkic World Common Alphabet Commission, *Declaration on Common Turkic Alphabet*, Baku, 11 September 2024 (PDF linked from [2]): https://drive.google.com/file/d/1AxWC2SRT9M9LPmzzek4-4AF-GlacfDRC/view
2. Turkic Academy, "Declaration on Common Turkic Alphabet": https://www.turkicacademy.org/en/smi/declaration-common-turkic-alphabet
3. Wikipedia, "Common Turkic alphabet": https://en.wikipedia.org/wiki/Common_Turkic_alphabet
4. TÜRKSAM (Kyrgyz-Turkish Manas University), Analiz no. 26, February 2025: https://turksam.manas.edu.kg/analiz/026.pdf
5. The Astana Times, "Turkic States Revive Latin-Based Alphabet to Preserve Linguistic Heritage", September 2024: https://astanatimes.com/2024/09/turkic-states-revive-latin-based-alphabet-to-preserve-linguistic-heritage/
6. TRT World, "The write choice: How Turkic states are seeking unity through a shared alphabet": https://www.trtworld.com/article/785e2a4cd17b
7. APA, "Secretary General of OTS: Idea of Common Turkic Alphabet is not attempt to replace national alphabets": https://en.apa.az/social/secretary-general-of-ots-idea-of-common-turkic-alphabet-is-not-attempt-to-replace-national-alphabets-479607
8. BESA Center, "Written Sovereignty: Turkey, Russia, and Iran in the Battle Over Post-Soviet Scripts", 2026: https://besacenter.org/written-sovereignty-turkey-russia-and-iran-in-the-battle-over-post-soviet-scripts/
9. Unicode CLDR, `cldr-json`, `cldr-misc-full/main/<locale>/characters.json`: https://github.com/unicode-org/cldr-json
10. Daily Sabah with AA, "Turkic world adopts new alphabet proposals for Kazakh, Kyrgyz", 17 June 2026: https://www.dailysabah.com/turkiye/turkic-world-adopts-new-alphabet-proposals-for-kazakh-kyrgyz/news
11. Turkic Academy, "Uzbekistan to begin transition to updated Uzbek alphabet", 11 September 2026: https://turkicacademy.org/en/100-lic-tyurkskogo-mira/uzbekistan-begin-transition-updated-uzbek-alphabet
"""
os.makedirs(f'{ROOT}/out/docs', exist_ok=True)
out = f'{ROOT}/out/docs/common-turkic-alphabet.md'
open(out, 'w', encoding='utf-8').write(MD)
print(out, len(MD), 'belgi;', 'harflar:', len(L)); print(up); print(lo)
