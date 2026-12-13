#!/usr/bin/env python3
"""Turns the MST lexicon into lexeme records for the Wikibase at https://mstdict.wikibase.cloud/.

  python dictionary/wikibase/build_lexemes.py            reads dictionary/v0.1/MST_lexicon.parquet, writes dictionary/v0.1/wikibase/mst_lexemes.jsonl

One record is one lexeme: an MST word in one lexical category, with its meanings as senses. The lexicon has one row per (word, meaning,
source), so the same word and meaning often occurs several times; those rows are merged into one sense that keeps all their entry ids,
the strongest entry type (root > primary > variant) and the highest confidence. Rows without a part of speech take the one that the same
English gloss has elsewhere in the lexicon (if at least 80% agree), verbs are recognised by "to ..." glosses, the rest is "unspecified"."""
import os, re, json, collections, pyarrow.parquet as pq
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); VER = 'v0.1'
POS = {'noun': 'noun', 'N': 'noun', 'verb': 'verb', 'V': 'verb', 'adj': 'adjective', 'A': 'adjective', 'adv': 'adverb', 'ADV': 'adverb', 'FADV': 'adverb', 'pron': 'pronoun', 'PRN': 'pronoun', 'FPRN': 'pronoun',
       'num': 'numeral', 'NUM': 'numeral', 'FNUM': 'numeral', 'name': 'proper noun', 'intj': 'interjection', 'prep': 'adposition', 'postp': 'adposition', 'PRP': 'adposition', 'prep_phrase': 'adposition',
       'conj': 'conjunction', 'CNJ': 'conjunction', 'det': 'determiner', 'suffix': 'affix', 'prefix': 'affix', 'particle': 'particle', 'phrase': 'phrase', 'symbol': 'symbol'}
MARK = {'n.': 'noun', 'v.': 'verb', 'adj.': 'adjective', 'adv.': 'adverb'}; KIND = {'root': 0, 'concept-primary': 1, 'concept-variant': 2}; KNAME = ['root', 'primary', 'variant']
rows = pq.read_table(os.path.join(REPO, 'dictionary', VER, 'MST_lexicon.parquet')).to_pylist()
def clean(g):
    g = (g or '').strip(); m = re.search(r'\s*\(([a-z]+\.)\)\s*$', g)
    return (g[:m.start()].strip(), MARK.get(m.group(1))) if m else (g, None)
vote = collections.defaultdict(collections.Counter)
for r in rows:
    if r['pos'] in POS: vote[clean(r['gloss_en'])[0].lower()][POS[r['pos']]] += 1
def category(r):
    g, mk = clean(r['gloss_en'])
    if r['pos'] in POS: return POS[r['pos']]
    if mk: return mk
    v = vote.get(g.lower())
    if v and v.most_common(1)[0][1] / sum(v.values()) >= 0.8: return v.most_common(1)[0][0]
    return 'verb' if g.lower().startswith('to ') else 'unspecified'
lex = collections.OrderedDict()
for r in rows:
    g = clean(r['gloss_en'])[0][:250]; key = (r['mst'], category(r)); s = lex.setdefault(key, collections.OrderedDict()).setdefault(g.lower(), dict(en=g, ru=None, ids=[], kind=9, conf=0.0, n_lang=0))
    s['ids'].append(r['entry_id']); s['kind'] = min(s['kind'], KIND[r['kind']]); s['conf'] = max(s['conf'], float(r['conf'] or 0)); s['n_lang'] = max(s['n_lang'], int(r['n_lang'] or 0))
    if r.get('gloss_ru') and r['gloss_ru'] != 'None' and not s['ru']: s['ru'] = str(r['gloss_ru'])[:250]
out = os.path.join(REPO, 'dictionary', VER, 'wikibase'); os.makedirs(out, exist_ok=True); n = ns = 0; cats = collections.Counter()
with open(os.path.join(out, 'mst_lexemes.jsonl'), 'w', encoding='utf-8') as f:
    for (lemma, cat), senses in sorted(lex.items(), key=lambda kv: (min(s['kind'] for s in kv[1].values()), kv[0])):          # roots first, then primary words, then variants
        ss = sorted(senses.values(), key=lambda s: (s['kind'], -s['conf'], -s['n_lang']))
        f.write(json.dumps(dict(lemma=lemma, category=cat, senses=[dict(en=s['en'], ru=s['ru'], ids=s['ids'], type=KNAME[s['kind']], conf=round(s['conf'], 3), n_lang=s['n_lang']) for s in ss]), ensure_ascii=False) + '\n')
        n += 1; ns += len(ss); cats[cat] += 1
stats = dict(version=VER, lexicon_rows=len(rows), lexemes=n, senses=ns, by_category=dict(cats.most_common()), max_senses=max(len(v) for v in lex.values()))
json.dump(stats, open(os.path.join(out, 'stats.json'), 'w'), indent=1); print(json.dumps(stats))
