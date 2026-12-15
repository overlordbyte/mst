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
from translit import translit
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
where.to   nereye haraya nirä qayerga nege qayda qayda qaya qayza nereye qayaqqa
where.from nereden haradan nireden qayerdan nedin qaydan qaydan qaydan qayzan nereden qaydan
question   mı mı mı mi mu ma bı mı mı mı ma
"""
# ---- Kishilik olmoshlarining kelishik shakllari (qo'lda kiritilgan, ona tili egalari tekshirmagan). Tartib L bilan bir xil.
PRON_COLS = ['tur_Latn', 'azj_Latn', 'tuk_Latn', 'uzn_Latn', 'uig_Arab', 'kaz_Cyrl', 'kir_Cyrl', 'tat_Cyrl', 'bak_Cyrl', 'crh_Latn', 'kaa_Latn']
PRON_SRC = """
I.gen      benim mənim meniň mening مېنىڭ менің менин минем минең menim meniń
I.dat      bana mənə maňa menga ماڭا маған мага миңа миңә maña maǵan
I.acc      beni məni meni meni مېنى мені мени мине мине meni meni
I.loc      bende məndə mende menda مەندە менде менде миндә миндә mende mende
I.abl      benden məndən menden mendan مەندىن менен менден миннән минән menden mennen
thou.gen   senin sənin seniň sening سېنىڭ сенің сенин синең һинең seniñ seniń
thou.dat   sana sənə saňa senga ساڭا саған сага сиңа һиңә saña saǵan
thou.acc   seni səni seni seni سېنى сені сени сине һине seni seni
thou.loc   sende səndə sende senda سەندە сенде сенде синдә һиндә sende sende
thou.abl   senden səndən senden sendan سەندىن сенен сенден синнән һинән senden sennen
he.gen     onun onun onuň uning ئۇنىڭ оның анын аның уның onıñ onıń
he.dat     ona ona oňa unga ئۇنىڭغا оған - аңа уға oña oǵan
he.acc     onu onu ony uni ئۇنى оны аны аны уны onı onı
he.loc     onda onda onda unda ئۇنىڭدا онда анда анда унда onda onda
he.abl     ondan ondan ondan undan ئۇنىڭدىن одан андан аннан унан ondan onnan
we.gen     bizim bizim biziň bizning بىزنىڭ біздің биздин безнең беҙҙең bizim bizdiń
we.dat     bize bizə bize bizga بىزگە бізге бизге безгә беҙгә bizge bizge
we.acc     bizi bizi bizi bizni بىزنى бізді бизди безне беҙҙе bizni bizdi
we.loc     bizde bizdə bizde bizda بىزدە бізде бизде бездә беҙҙә bizde bizde
we.abl     bizden bizdən bizden bizdan بىزدىن бізден бизден бездән беҙҙән bizden bizden
you.gen    sizin sizin siziň sizning سىزنىڭ сіздің сиздин сезнең һеҙҙең siziñ sizdiń
you.dat    size sizə size sizga سىزگە сізге сизге сезгә һеҙгә sizge sizge
you.acc    sizi sizi sizi sizni سىزنى сізді сизди сезне һеҙҙе sizni sizdi
you.loc    sizde sizdə sizde sizda سىزدە сізде сизде сездә һеҙҙә sizde sizde
you.abl    sizden sizdən sizden sizdan سىزدىن сізден сизден сездән һеҙҙән sizden sizden
they.gen   onların onların olaryň ularning ئۇلارنىڭ олардың алардын аларның уларҙың olarnıñ olardıń
they.dat   onlara onlara olara ularga ئۇلارغا оларға аларга аларга уларға olarğa olarǵa
they.acc   onları onları olary ularni ئۇلارنى оларды аларды аларны уларҙы olarnı olardı
they.loc   onlarda onlarda olarda ularda ئۇلاردا оларда аларда аларда уларҙа olarda olarda
they.abl   onlardan onlardan olardan ulardan ئۇلاردىن олардан алардан алардан уларҙан olardan olardan
"""
for _line in PRON_SRC.strip().split('\n'):
    _n, *_f = _line.split(); FW_SRC += _n + ' ' + ' '.join('-' if f == '-' else (translit(f, c).replace(' ', '') or '-') for f, c in zip(_f, PRON_COLS)) + '\n'
# Olmosh paradigmasi tekislangan: har katak alohida ovozga qo'yilgan (FW_TABLE dagi 'voted'), so'ng bir kelishik ichida birlik olmoshlari bir xil
# qolipga keltirilgan, ko'plik olmoshlari esa otlar kabi ovoz bergan qo'shimchalar bilan turlanadi. Ovozdan farq qilgan kataklar: I.gen (menim -> meniñ,
# lug'at v0.1 dagi shakl), he.dat (ona -> oña), ko'plikdagi qisqa o'g'uz shakllari (biziñ, bizi, olara ...) -> muntazam shakllar.
PRON_MST = dict(zip([f'{p}.{c}' for p in ('I', 'thou', 'he', 'we', 'you', 'they') for c in ('gen', 'dat', 'acc', 'loc', 'abl')],
    'meniñ maña meni mende menden seniñ saña seni sende senden onıñ oña onı onda ondan bizniñ bizge bizni bizde bizden sizniñ sizge sizni sizde sizden olarnıñ olarğa olarnı olarda olardan'.split()))
# v0.2: qo'lda yozilgan nashr qarorlari (dictionary/ai) ovozdan ustun: sabablari o'sha nashrdagi maqolalarda
HAND_FW = {'not': 'tegil', 'only': 'tek', 'after': 'soñra', 'for': 'üçün', 'before': 'burun', 'where.from': 'qaydan', 'where.to': 'qayğa'}   # qayğa, qaydan: qay + -GA, -DAn, qayda kabi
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
    if name in PRON_MST: FW_TABLE[-1]['voted'] = mst; mst = PRON_MST[name]
    elif name in HAND_FW: FW_TABLE[-1]['voted'] = mst; mst = HAND_FW[name]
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
PX1SG     ım ım ım im im ım ım ım ım ım ım                       | Im
PX2SG     ın ın ıñ iñ iñ ıñ ıñ ıñ ıñ ıñ ıñ                       | Iñ
PX3       ı ı ı i i ı ı ı ı ı ı                                  | I
PX1PL     ımız ımız ımız imiz imiz ımız ıbız ıbız ıbız ımız ımız | ImIz
PX2PL     ınız ınız ıñız iñiz iñiz ıñız ıñız ıgız ıgız ıñız ıñız | IñIz
PST.1SG   dım dım dım dim dim dım dım dım dım dım dım            | DIm
PST.2SG   dın dın dıñ diñ diñ dıñ dıñ dıñ dıñ dıñ dıñ            | DIñ
PST.1PL   dık dıq dık dik duq dıq dıq dıq dıq dıq dıq            | DIQ
PST.2PL   dınız dınız dıñız diñiz diñiz dıñız dıñız dıgız dıgız dıñız dıñız | DIñIz
NEG       ma ma ma ma ma ma ba ma ma ma ma                       | mA
PASS      ıl ıl ıl il il ıl ıl ıl ıl ıl ıl                       | Il
CAUS      dır dır dır dir dür dır dır dır dır dır dır            | DIr
RECIP     ış ış ış iş iş ıs ış ış ış ış ıs                       | Iş
REFL      ın ın ın in in ın ın ın ın ın ın                       | In
EQU       ca cə ça çə çə şa ça ça sa ca şa                       | çA
ABE       sız sız sız siz siz sız sız sız hız sız sız            | sIz
COM       lı lı lı li lik lı lu lı lı lı lı                      | lI
ABST      lık lıq lık lik lik lık lık lık lıq lıq lıq            | lIQ
ORD       ıncı ıncı ınçı inçi inçi ınşı ınçı ınçı ınsı ıncı ınşı | InçI
LOC.ADJ   daki dakı dakı dagi diki dağı dağı dağı dağı dakı dağı | DAQI
VN2       ış ış ış iş iş ıs ış ış ış ış ıs                       | Iş
"""
SUF = {}; SUF_TABLE = []
for line in SUF_SRC.strip().split('\n'):
    left, right = line.split('|'); name, *forms = left.split(); chosen = right.strip()
    its = [(l, f) for l, f in zip(L, forms) if f != '-']; r = consensus(its)
    SUF[name] = chosen; SUF_TABLE.append(dict(tag=name, voted=r['mst'], conf=r['conf'], mst=chosen, forms=dict(its)))

# ---------------------------------------------------------------- 3. hosil qilish (singarmonizm, jarangsizlashish, unlidan keyingi variantlar)
VOICELESS = set('ptkqsşçfxh')
AFTER_V = {'Im': 'm', 'Iñ': 'ñ', 'I': 'sI', 'ImIz': 'mIz', 'IñIz': 'ñIz', 'A': 'y', 'AdI': 'ydI', 'Ar': 'r', 'AcAQ': 'yAcAQ', 'AyIm': 'yIm', 'AyIQ': 'yIQ', 'Ip': 'p', 'IcI': 'yIcI', 'Iş': 'ş', 'In': 'n', 'IncI': 'ncI', 'InçI': 'nçI', 'Il': 'l'}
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
