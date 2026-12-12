#!/usr/bin/env python3
"""MST · qo'shimchalar: asosiy qo'shimchalarning MST shakli xuddi so'zlar kabi qo'sh ko'pchilik ovozi bilan tanlanadi.
Kirish: 11 ta yirik adabiy tildagi qo'shimchalarning orqa qator varianti (UTA da). Old qator varianti singarmonizm bilan hosil qilinadi."""
import os as _os
TT = _os.environ.get('TPC_ROOT', _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))   # ishchi katalog: public_out/ va mst_out/ shu yerda

import json
from engine import consensus, HARD2SOFT
L = ['tur', 'azj', 'tuk', 'uzn', 'uig', 'kaz', 'kir', 'tat', 'bak', 'crh', 'kaa']
M = [  # (nom, vazifa, shakllar: tur azj tuk uzn uig kaz kir tat bak crh kaa)
 ('PL', 'plural', 'lar lar lar lar lar lar lar lar lar lar lar'),
 ('GEN', 'genitive', 'ın ın ıñ niñ niñ nıñ nın nıñ nıñ nıñ nıñ'),
 ('DAT', 'dative', 'a a a ğa ğa ğa ğa ğa ğa ğa ğa'),
 ('ACC', 'accusative', 'ı ı ı ni ni nı nı nı nı nı nı'),
 ('LOC', 'locative', 'da da da da da da da da da da da'),
 ('ABL', 'ablative', 'dan dan dan dan din dan dan dan dan dan dan'),
 ('POSS.1SG', 'my', 'ım ım ım im im ım ım ım ım ım ım'),
 ('POSS.2SG', 'your (sg.)', 'ın ın ıñ iñ iñ ıñ ıñ ıñ ıñ ıñ ıñ'),
 ('POSS.3', 'his/her/its (after consonant)', 'ı ı ı i i ı ı ı ı ı ı'),
 ('POSS.3V', 'his/her/its (after vowel)', 'sı sı sı si si sı sı sı hı sı sı'),
 ('POSS.1PL', 'our', 'ımız ımız ımız imiz imiz ımız ıbız ıbız ıbız ımız ımız'),
 ('POSS.2PL', 'your (pl.)', 'ınız ınız ıñız iñiz iñlar ıñız ıñar ığız ığız ıñız ıñız'),
 ('INF', 'infinitive', 'maq maq maq moq maq uv uu u ıv maq ıv'),
 ('NEG', 'verbal negation', 'ma ma ma ma ma ma ba ma ma ma ma'),
 ('PST', 'definite past', 'dı dı dı di di dı dı dı dı dı dı'),
 ('PTCP.PST', 'past participle / perfect', 'mış mış an ğan ğan ğan ğan ğan ğan ğan ğan'),
 ('AOR', 'aorist', 'ar ar ar ar ar ar ar ır ır ar ar'),
 ('COND', 'conditional', 'sa sa sa sa sa sa sa sa ha sa sa'),
 ('CVB', 'converb', 'ıp ıb ıp ib ip ıp ıp ıp ıp ıp ıp'),
 ('AGENT', 'agent noun (-er)', 'cı çı çı çi çi şı çı çı sı cı şı'),
 ('ABSTR', 'abstract noun (-ness)', 'lıq lıq lıq lik liq lıq lıq lıq lıq lıq lıq'),
 ('ADJ', 'adjective "with"', 'lı lı lı li liq lı luu lı lı lı lı'),
 ('PRIV', 'adjective "without"', 'sız sız sız siz siz sız sız sız hıð sız sız'),
 ('ORD', 'ordinal', 'ıncı ıncı ıncı inçi inçi ınşı ınçı ınçı ınsı ıncı ınşı'),
 ('Q', 'question particle', 'mı mı mı mi mu ma bı mı mı mı ma'),
 ('COMP', 'comparative', '- raq raq roq raq ıraq ıraaq raq raq raq raq'),
 ('1SG', '1st person singular (predicate)', 'ım am ın man mən mın mın mın mın ım man'),
 ('2SG', '2nd person singular (predicate)', 'sın san sıñ san sən sıñ sıñ sıñ hıñ sıñ sañ'),
 ('1PL', '1st person plural (predicate)', 'ız ıq ıs miz miz mız bız bız bıð mız mız'),
]
out = []
for name, func, forms in M:
    its = [(l, f.replace('ð', 'z')) for l, f in zip(L, forms.split()) if f != '-']
    r = consensus(its); back = r['mst']; front = ''.join(HARD2SOFT.get(c, c) for c in back)
    out.append(dict(name=name, function=func, mst_back=back, mst_front=front, conf=r['conf'], forms={l: f for l, f in its}))
    print(f'{name:9s} -{back}/-{front:6s} conf={r["conf"]}  {func}')
json.dump(out, open(TT + '/mst_out/suffixes.json', 'w'), ensure_ascii=False, indent=1)
