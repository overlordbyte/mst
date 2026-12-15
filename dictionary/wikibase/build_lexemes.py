#!/usr/bin/env python3
"""Turns an MST dictionary version into lexeme records for the Wikibase at https://mstdict.wikibase.cloud/.

  python dictionary/wikibase/build_lexemes.py [version]      default v0.2; reads dictionary/<version>/MST_lexicon.parquet and
                                                             <version>/wikibase/source_words.parquet, writes into dictionary/<version>/wikibase/

Two files:

mst_lexemes.jsonl   one record per MST word in one lexical category, with its meanings as senses. The lexicon has one row per (word,
                    meaning, source), so the same word and meaning often occurs several times; those rows are merged into one sense that keeps
                    all their entry ids, the strongest entry type (root > primary > variant) and the highest confidence. Rows without a part of
                    speech take the one that the same English gloss has elsewhere in the lexicon (if at least 80% agree), verbs are recognised
                    by "to ..." glosses, the rest is "unspecified". Phrase rows (kind 'phrase') are not MST words and are left out here.
                    status: "hand-edition" when the word is in the hand-written edition, "single language" when every meaning is attested in
                    one language only (the MST form is that language's word in the Common Turkic Alphabet), otherwise "unverified".
lang_lexemes.jsonl  one record per word of a Turkic language (in its own script) in one lexical category. links: the MST lexemes it
                    corresponds to (property "MST equivalent"). Words that occur only in phrase rows have no link and the status
                    "needs MST": they are the part of the data that is not translated into MST yet.

The order of both files is the order of import: roots first, then primary words, then variants; language words by the strength of their
first link."""
import os, re, sys, json, collections, pyarrow.parquet as pq
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); VER = sys.argv[1] if len(sys.argv) > 1 else 'v0.2'
POS = {'noun': 'noun', 'N': 'noun', 'verb': 'verb', 'V': 'verb', 'adj': 'adjective', 'A': 'adjective', 'adv': 'adverb', 'ADV': 'adverb', 'FADV': 'adverb', 'pron': 'pronoun', 'PRN': 'pronoun', 'FPRN': 'pronoun',
       'num': 'numeral', 'NUM': 'numeral', 'FNUM': 'numeral', 'name': 'proper noun', 'intj': 'interjection', 'prep': 'adposition', 'postp': 'adposition', 'PRP': 'adposition', 'prep_phrase': 'adposition',
       'conj': 'conjunction', 'CNJ': 'conjunction', 'det': 'determiner', 'suffix': 'affix', 'prefix': 'affix', 'particle': 'particle', 'phrase': 'phrase', 'symbol': 'symbol'}
MARK = {'n.': 'noun', 'v.': 'verb', 'adj.': 'adjective', 'adv.': 'adverb'}; KIND = {'root': 0, 'concept-primary': 1, 'concept-variant': 2, 'phrase': 3}; KNAME = ['root', 'primary', 'variant', 'phrase']
# language of the dataset -> item of the wiki (labels and IETF codes as in the wiki, 2026-12-15)
ITEM = {'tur': 'Q2', 'azj': 'Q3', 'azb': 'Q3', 'tuk': 'Q4', 'gag': 'Q5', 'kmz': 'Q6', 'qxq': 'Q7', 'slr': 'Q8', 'uum': 'Q9', 'ota': 'Q10', 'kaz': 'Q11', 'kir': 'Q12', 'tat': 'Q13', 'bak': 'Q14', 'kaa': 'Q15',
        'nog': 'Q16', 'kum': 'Q17', 'krc': 'Q18', 'crh': 'Q19', 'kdr': 'Q20', 'jct': 'Q21', 'sty': 'Q22', 'qwm': 'Q23', 'uzn': 'Q24', 'uzs': 'Q24', 'uig': 'Q25', 'ili': 'Q26', 'chg': 'Q27', 'xqa': 'Q28', 'sah': 'Q29',
        'dlg': 'Q30', 'tyv': 'Q31', 'kim': 'Q32', 'kjh': 'Q33', 'cjs': 'Q34', 'alt': 'Q35', 'atv': 'Q36', 'clw': 'Q37', 'ybe': 'Q38', 'chv': 'Q39', 'xbo': 'Q40', 'zkz': 'Q41', 'klj': 'Q42', 'otk': 'Q43', 'oui': 'Q44', 'xpc': 'Q45'}
CODE = {'Q2': 'tr', 'Q3': 'az', 'Q4': 'tk', 'Q5': 'gag', 'Q6': 'kmz', 'Q7': 'qxq', 'Q8': 'slr', 'Q9': 'uum', 'Q10': 'ota', 'Q11': 'kk', 'Q12': 'ky', 'Q13': 'tt', 'Q14': 'ba', 'Q15': 'kaa', 'Q16': 'nog', 'Q17': 'kum',
        'Q18': 'krc', 'Q19': 'crh', 'Q20': 'kdr', 'Q21': 'jct', 'Q22': 'sty', 'Q23': 'qwm', 'Q24': 'uz', 'Q25': 'ug', 'Q26': 'ili', 'Q27': 'chg', 'Q28': 'xqa', 'Q29': 'sah', 'Q30': 'dlg', 'Q31': 'tyv', 'Q32': 'kim',
        'Q33': 'kjh', 'Q34': 'cjs', 'Q35': 'alt', 'Q36': 'atv', 'Q37': 'clw', 'Q38': 'ybe', 'Q39': 'cv', 'Q40': 'xbo', 'Q41': 'zkz', 'Q42': 'klj', 'Q43': 'otk', 'Q44': 'oui', 'Q45': 'xpc'}
D = os.path.join(REPO, 'dictionary', VER); OUT = os.path.join(D, 'wikibase'); os.makedirs(OUT, exist_ok=True)
rows = pq.read_table(os.path.join(D, 'MST_lexicon.parquet')).to_pylist()
def clean(g):
    g = (g or '').strip(); m = re.search(r'\s*\(([a-z]+\.)\)\s*$', g)
    return (g[:m.start()].strip(), MARK.get(m.group(1))) if m else (g, None)
vote = collections.defaultdict(collections.Counter)
for r in rows:
    if r['pos'] in POS: vote[clean(r['gloss_en'])[0].lower()][POS[r['pos']]] += 1
def category(r):
    if r['kind'] == 'phrase': return 'phrase'
    g, mk = clean(r['gloss_en'])
    if r['pos'] in POS: return POS[r['pos']]
    if mk: return mk
    v = vote.get(g.lower())
    if v and v.most_common(1)[0][1] / sum(v.values()) >= 0.8: return v.most_common(1)[0][0]
    return 'verb' if g.lower().startswith('to ') else 'unspecified'

# ---- MST lexemes
lex = collections.OrderedDict(); key_of = {}; kind_of = {}
for r in rows:
    if not r['mst']: continue
    g = clean(r['gloss_en'])[0][:250]; cat = category(r); key_of[r['entry_id']] = (r['mst'], cat); kind_of[r['entry_id']] = KIND[r['kind']]
    if r['kind'] == 'phrase': continue
    s = lex.setdefault((r['mst'], cat), collections.OrderedDict()).setdefault(g.lower(), dict(en=g, ru=None, ids=[], kind=9, conf=0.0, n_lang=0, hand=False))
    s['ids'].append(r['entry_id']); s['kind'] = min(s['kind'], KIND[r['kind']]); s['conf'] = max(s['conf'], float(r['conf'] or 0)); s['n_lang'] = max(s['n_lang'], int(r['n_lang'] or 0))
    s['hand'] = s['hand'] or r.get('edition') == 'hand'
    if r.get('gloss_ru') and r['gloss_ru'] != 'None' and not s['ru']: s['ru'] = str(r['gloss_ru'])[:250]
n = ns = 0; cats = collections.Counter(); st = collections.Counter(); order = {}
with open(os.path.join(OUT, 'mst_lexemes.jsonl'), 'w', encoding='utf-8') as f:
    for (lemma, cat), senses in sorted(lex.items(), key=lambda kv: (min(s['kind'] for s in kv[1].values()), kv[0])):
        ss = sorted(senses.values(), key=lambda s: (s['kind'], -s['conf'], -s['n_lang']))
        status = 'hand-edition' if any(s['hand'] for s in ss) else ('single language' if max(s['n_lang'] for s in ss) <= 1 else 'unverified')
        f.write(json.dumps(dict(key=lemma + '\t' + cat, lemma=lemma, category=cat, status=status, senses=[dict(en=s['en'], ru=s['ru'], ids=s['ids'], type=KNAME[s['kind']], conf=round(s['conf'], 3), n_lang=s['n_lang']) for s in ss]), ensure_ascii=False) + '\n')
        order[lemma + '\t' + cat] = n; n += 1; ns += len(ss); cats[cat] += 1; st[status] += 1

# ---- words of the Turkic languages (in their own script)
src = pq.read_table(os.path.join(OUT, 'source_words.parquet')).to_pandas()
src = src[src.col != 'sav']; src = src[src.lang.isin(ITEM)]
main = src.groupby(['lang', 'col']).size().reset_index(name='n').sort_values('n', ascending=False).drop_duplicates('lang').set_index('lang').col.to_dict()   # one script per language: the commonest
src = src[src.col == src.lang.map(main)]
words = collections.OrderedDict()
for r in src.itertuples():
    w = str(r.orig).strip().strip('.,;:!?"\'«»()[]')
    if not w or len(w) > 60 or r.entry_id not in key_of: continue
    k = key_of[r.entry_id]; item = ITEM[r.lang]
    rec = words.setdefault((item, w, k[1]), dict(lang=r.lang, item=item, code=CODE[item], lemma=w, category=k[1], links=[], strength=9))
    if k[1] != 'phrase' and (k[0] + '\t' + k[1]) in order and (k[0] + '\t' + k[1]) not in rec['links']: rec['links'].append(k[0] + '\t' + k[1])
    rec['strength'] = min(rec['strength'], kind_of[r.entry_id])
gl = {}
for (lemma, cat), senses in lex.items(): gl[lemma + '\t' + cat] = next(iter(senses.values()))['en']
nl = 0; lst = collections.Counter(); byl = collections.Counter()
with open(os.path.join(OUT, 'lang_lexemes.jsonl'), 'w', encoding='utf-8') as f:
    for rec in sorted(words.values(), key=lambda x: (x['strength'], min([order[l] for l in x['links']] or [10 ** 9]), x['lang'], x['lemma'])):
        rec['links'] = rec['links'][:10]; rec['glosses'] = list(dict.fromkeys(gl[l] for l in rec['links']))[:5]
        rec['status'] = 'unverified' if rec['links'] else 'needs MST'
        del rec['strength']; f.write(json.dumps(rec, ensure_ascii=False) + '\n'); nl += 1; lst[rec['status']] += 1; byl[rec['lang']] += 1
stats = dict(version=VER, lexicon_rows=len(rows), mst_lexemes=n, mst_senses=ns, mst_by_category=dict(cats.most_common()), mst_by_status=dict(st), language_lexemes=nl, language_by_status=dict(lst),
             languages=len(byl), language_lexemes_by_language=dict(byl.most_common()), script_used=main)
json.dump(stats, open(os.path.join(OUT, 'stats.json'), 'w'), indent=1); print(json.dumps({k: v for k, v in stats.items() if k not in ('language_lexemes_by_language', 'script_used')}))
