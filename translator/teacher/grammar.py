#!/usr/bin/env python3
"""MST grammatikasi v0.2 (qoralama): yordamchi so'zlar va qo'shimchalar. Har bir shakl lug'atdagi kabi qo'sh ko'pchilik ovozi bilan tanlanadi (engine.consensus).

Yozuv: shakllar har bir tilning so'zi Umumiy turkiy alifboda (translit.py chiqishi kabi). Tartib: tur azj tuk uzn uig kaz kir tat bak crh kaa. '-' = bu tilda bir so'zli shakl yo'q.
Qo'shimchalardagi bosh harflar: A = a/e, I = ı/i, D = d/t (jarangsizdan keyin t), G = ğ/g (jarangsizdan keyin q/k), Q = q/k.
"""
import os as _os
TT = _os.environ.get('TPC_ROOT', '.')   # ishchi katalog: public_out/, mst_out/ va teacher/ shu yerda; MST skriptlari: dictionary/scripts

import sys, json, collections
sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', 'dictionary', 'scripts'))
from engine import consensus, cluster, class_score, unit, spk, VOW, BACK
L = ['tur', 'azj', 'tuk', 'uzn', 'uig', 'kaz', 'kir', 'tat', 'bak', 'crh', 'kaa']

# ---------------------------------------------------------------- 1. yordamchi so'zlar
FW_SRC = """
and        ve və ve va və jəne cana həm həm ve həm
or         veya ya ya yoki yaki nemese ce yəki yəki ya yaki
but        ama amma emma lekin lekin biraq biroq ləkin ləkin amma biraq
because    çünkü çünki çünki çunki çünki öytkeni antkeni çönki sönki çünki sebebi
if         eğer əgər eger agar əgər eger eger əgər əgər eger eger
also       da də da ham mu da da da da da da
not        değil deyil dəl emas əməs emes emes tügel tügel degil emes
exists     var var bar bor bar bar bar bar bar bar bar
absent     yoq yox yoq yöq yoq joq coq yuq yuq yoq joq
with       ile ilə bilen bilan bilən menen menen belən menən ile menen
for        için üçün üçin uçun üçün üşin üçün öçen ösön içün uşın
like       gibi kimi yalı kabi kəbi siyaqtı sıyaqtuu kebek kevek kibi sıyaqlı
after      sonra sonra soñ keyin keyin keyin kiyin soñ huñ soñ keyin
before     önce əvvəl öñ oldin burun burın murun elek elek evel burın
until      qadar qədər çenli qadar qədər deyin çeyin qadər tiklem qadar deyin
about      haqqında haqqında haqında haqida həqqidə turalı cönündö turında turahında aqqında haqqında
this       bu bu bu bu bu bul bul bu bıl bu bul
that       o o ol u u ol al ul ul o ol
I          ben mən men men mən men men min min men men
thou       sen sən sen sen sən sen sen sin hin sen sen
we         biz biz biz biz biz biz biz bez bez biz biz
you        siz siz siz siz silər sender siler sez hez siz siz
they       onlar onlar olar ular ular olar alar alar ular olar olar
who        kim kim kim kim kim kim kim kem kem kim kim
what       ne nə nəme nima nemə ne emne ni nimə ne ne
where      nerede harada nirede qayerda nədə qayda qayda qayda qayza qayda qayda
when       - - haçan qaçon qaçan qaşan qaçan qayçan qasan - qaşan
how        nasıl necə nəhili qanday qandaq qalay qantip niçek nisek nasıl qalay
which      hangi hansı haysı qaysi qaysi qaysı qaysı qaysı qayhı qaysı qaysı
all        bütün bütün əhli barça barliq barlıq bardıq barlıq barlıq bütün barlıq
every      her hər her har hər ər ar hər hər er hər
very       çoq çox örən cuda bək öte abdan bik bik pek jüdə
most       en ən iñ eñ əñ eñ eñ iñ iñ eñ eñ
only       sadece yalnız diñe faqat pəqət tek ğana genə genə tek tek
now        şimdi indi indi hozir hazir qazir azır xəzer xəzer şimdi həzir
today      bugün bugün - bugun bügün bügin bügün bügen bögön bugün bügin
self       kendi öz öz öz öz öz öz üz üz öz öz
was        idi idi edi edi idi edi ele ide ine edi edi
evidently  imiş imiş eken ekan ikən eken eken ikən ikən eken eken
"""
FW = {}; FW_TABLE = []
for line in FW_SRC.strip().split('\n'):
    name, *forms = line.split()
    its = [(l, f) for l, f in zip(L, forms) if f != '-']
    cls = cluster(its, 0.36); langs = {l for l, _ in its}
    best = max(cls, key=lambda c: class_score(c, langs)); r = consensus(best); mst = r['mst']
    if mst not in {f for _, f in best} and r['conf'] < 0.6:      # ovoz zaif bo'lsa — eng ko'p vazn to'plagan mavjud shakl
        w = collections.Counter()
        for l, f in best: w[f] += 1 / len(langs) + spk(l) / sum(spk(x) for x in langs)
        mst = w.most_common(1)[0][0]
    FW_TABLE.append(dict(concept=name, mst=mst, score=round(class_score(best, langs), 3), conf=r['conf'], forms=dict(its), in_class=sorted(l for l, _ in best)))
    back = any(c in BACK for c in mst); mst = mst.translate(str.maketrans('kg', 'qğ')) if back and name in ('exists', 'absent', 'very') else (mst if back else mst.translate(str.maketrans('qğ', 'kg')))   # R5
    FW_TABLE[-1]['mst'] = mst
    for l, f in its: FW[(l, f)] = mst
MST_WITH = next(x['mst'] for x in FW_TABLE if x['concept'] == 'with')

# ---------------------------------------------------------------- 2. qo'shimchalar (ovoz bilan; v0.1 jadvali + yangilari)
SUF_SRC = """
PL        lar lar lar lar lar lar lar lar lar lar lar            | lAr
GEN       ın ın ıñ niñ niñ nıñ nın nıñ nıñ nıñ nıñ                | nIñ
ACC       ı ı ı ni ni nı nı nı nı nı nı                           | nI
DAT       a a a ğa ğa ğa ğa ğa ğa ğa ğa                           | GA
DAT.PX3   na na na ga ğa na na na na na na                        | nA
DAT.PX12  a a a ga ğa a a a a a a                                 | A
LOC       da da da da da da da da da da da                        | DA
LOC.PX3   nda nda nda da da nda nda nda nda nda nda               | nDA
ABL       dan dan dan dan din dan dan dan dan dan dan             | DAn
ABL.PX3   ndan ndan ndan dan din nan nan nnan nan ndan nan        | nDAn
PST       dı dı dı di di dı dı dı dı dı dı                        | DI
PRF       mış mış an ğan ğan ğan ğan ğan ğan ğan ğan              | GAn
PRS       ıyor ır yar a i a a a a a a                             | A
PRS.3     ıyor ır yar adi idu adı at a a a adı                    | AdI
AOR       ar ar ar ar ar ar ar ır ır ar ar                        | Ar
FUT       acaq acaq caq acaq - - - açaq asaq acaq ajaq            | AcAQ
COND      sa sa sa sa sa sa sa sa ha sa sa                        | sA
CVB       ıp ıb ıp ib ip ıp ıp ıp ıp ıp ıp                        | Ip
VN        ma ma ma iş iş uv uu u ıv uv ıv                         | mA
INF       maq maq maq moq maq uv uu ırğa ırğa maq ıv              | mAQ
AGT       ıcı ıcı ıcı uvçi ğuçi uvşı uuçu uçı ıvsı ıcı ıvşı       | IcI
IMP.2PL   ın ın ıñ iñ iñlar ıñdar ğıla ığız ığız ıñız ıñlar       | Iñ
IMP.3     sın sın sın sin sun sın sın sın hın sın sın             | sIn
OPT.1SG   ayım ım ayın ay ay ayın ayın ıym ayım ayım ayın         | AyIm
OPT.1PL   alım aq alıñ aylik ayli ayıq alı ıyq ayıq ayıq ayıq     | AyIQ
P1SG      ım am ın man mən mın mın mın mın ım man                 | mIn
P2SG      sın san sıñ san sən sıñ sıñ sıñ hıñ sıñ sañ             | sIn
P1PL      ız ıq ıs miz miz mız bız bız bız mız mız                | mIz
P2PL      sınız sınız sıñız siz silər sız sıñar sız hığız sız sız | sIz
"""
SUF = {}; SUF_TABLE = []
for line in SUF_SRC.strip().split('\n'):
    left, right = line.split('|'); name, *forms = left.split(); chosen = right.strip()
    its = [(l, f) for l, f in zip(L, forms) if f != '-']; r = consensus(its)
    SUF[name] = chosen; SUF_TABLE.append(dict(tag=name, voted=r['mst'], conf=r['conf'], mst=chosen, forms=dict(its)))

# ---------------------------------------------------------------- 3. hosil qilish (singarmonizm, jarangsizlashish, unlidan keyingi variantlar)
VOICELESS = set('ptkqsşçfxh')
AFTER_V = {'Im': 'm', 'Iñ': 'ñ', 'I': 'sI', 'ImIz': 'mIz', 'IñIz': 'ñIz', 'A': 'y', 'AdI': 'ydI', 'Ar': 'r', 'AcAQ': 'yAcAQ', 'AyIm': 'yIm', 'AyIQ': 'yIQ', 'Ip': 'p', 'IcI': 'yIcI', 'Iş': 'ş', 'In': 'n', 'IncI': 'ncI', 'Il': 'l'}
def attach(stem, suf):
    """stem (MST) + qo'shimcha (arxifonema yozuvida) -> MST shakl."""
    if not suf: return stem
    if suf[0] == ' ': return stem + suf
    last = stem[-1] if stem else ''
    if last in VOW: suf = AFTER_V.get(suf, suf[1:] if suf[0] in 'AI' and len(suf) > 1 and suf not in ('A',) else suf)
    elif suf[0] in 'AI' and last in 'pqk' and sum(c in VOW for c in stem) >= 2:      # ko'p bo'g'inli o'zak: p, q, k unli oldidan jaranglilashadi
        stem = stem[:-1] + {'p': 'b', 'q': 'ğ', 'k': 'g'}[last]
    back = next((c in BACK for c in reversed(stem) if c in VOW), True); out = []; prev = stem[-1] if stem else ''
    for ch in suf:
        if ch == 'A': c = 'a' if back else 'e'
        elif ch == 'I': c = 'ı' if back else 'i'
        elif ch == 'D': c = 't' if prev in VOICELESS else 'd'
        elif ch == 'G': c = ('q' if back else 'k') if prev in VOICELESS else ('ğ' if back else 'g')
        elif ch == 'Q': c = 'q' if back else 'k'
        else: c = ch
        out.append(c); prev = c
    return stem + ''.join(out)

if __name__ == '__main__':
    print('YORDAMCHI SO\'ZLAR:', ' '.join(f"{x['concept']}={x['mst']}" for x in FW_TABLE))
    print('QO\'SHIMCHALAR (ovoz -> tanlangan):', ' '.join(f"{x['tag']}:{x['voted']}->{x['mst']}" for x in SUF_TABLE))
    for s, sufs in [('kitap', ['lAr', 'I', 'GA']), ('köz', ['lAr', 'I', 'nDA']), ('mektep', ['DA']), ('bala', ['Im', 'nI']), ('kel', ['mA', 'DI', 'm']), ('oqı', ['A', 'mIn']), ('taş', ['lAr', 'DAn']), ('bar', ['GAn', 'lAr']), ('işle', ['Ip'])]:
        w = s
        for x in sufs: w = attach(w, x)
        print(f'  {s}+{"+".join(sufs)} = {w}', end=';')
    json.dump({'function_words': FW_TABLE, 'suffixes': SUF_TABLE}, open(TT + '/teacher/grammar_v0.2.json', 'w'), ensure_ascii=False, indent=1)
