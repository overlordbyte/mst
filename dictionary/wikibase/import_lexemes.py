#!/usr/bin/env python3
"""Imports the MST lexicon into the Wikibase at https://mstdict.wikibase.cloud/ as lexemes. Needs only Python 3.8+ (no packages).

  python dictionary/wikibase/import_lexemes.py --dry-run --limit 3                 show what would be sent; no login, nothing is written
  python dictionary/wikibase/import_lexemes.py --user "Name@import" --limit 20     first test: 20 lexemes
  python dictionary/wikibase/import_lexemes.py --user "Name@import"                everything that is not there yet (can be stopped and restarted)

--user is a bot-password login from Special:BotPasswords of the wiki. The password is asked for when the script starts (or read from the
environment variable MST_WB_PASSWORD); it is never written to a file. The script follows what the wiki already contains:
language item "Modern Standard Turkic", lemmas under the code mis-x-<that item>, lexical-category items, and the property
"verification status", which is set to "unverified" on every imported lexeme. It adds three properties for the senses (MST dictionary ID,
entry type, confidence) and the lexical-category items that are missing. A lexeme that already exists (same lemma and category) is skipped.
Progress is kept in wikibase_state.json next to the data file, so a rerun continues where the last one stopped."""
import argparse, getpass, http.cookiejar, json, os, sys, time, urllib.parse, urllib.request
API = 'https://mstdict.wikibase.cloud/w/api.php'; UA = 'MSTDictImporter/0.1 (https://github.com/overlordbyte/mst)'
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'v0.1', 'wikibase', 'mst_lexemes.jsonl')
PROPS = {'id': ('MST dictionary ID', 'MST lugʻati identifikatori', 'external-id', 'Entry id of the MST dictionary on GitHub (overlordbyte/mst)'),
         'type': ('entry type', 'yozuv turi', 'string', 'root, primary or variant: how the MST dictionary classifies this meaning of the word'),
         'conf': ('confidence', 'ishonch darajasi', 'quantity', 'Confidence of the vote that produced the form, from 0 to 1')}
CATS = {'noun': 'ot', 'verb': 'feʼl', 'adjective': 'sifat', 'adverb': 'ravish', 'pronoun': 'olmosh', 'numeral': 'son', 'proper noun': 'atoqli ot', 'interjection': 'undov', 'adposition': 'koʻmakchi',
        'conjunction': 'bogʻlovchi', 'determiner': 'aniqlovchi soʻz', 'affix': 'qoʻshimcha', 'particle': 'yuklama', 'phrase': 'ibora', 'symbol': 'belgi', 'unspecified': 'turkumi aniqlanmagan'}
class WB:
    def __init__(s):
        s.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())); s.op.addheaders = [('User-Agent', UA)]; s.token = None
    def call(s, post=False, **p):
        p['format'] = 'json'; q = urllib.parse.urlencode(p)
        for attempt in range(8):
            try:
                txt = (s.op.open(API, q.encode(), timeout=90) if post else s.op.open(API + '?' + q, timeout=90)).read().decode('utf-8'); j = json.loads(txt)
            except json.JSONDecodeError: sys.exit('The wiki did not answer with JSON (first characters: %r). It may be showing a bot check or be down; try again later.' % txt[:80])
            except Exception as e:
                print('  network problem, waiting:', str(e)[:80], flush=True); time.sleep(5 * (attempt + 1)); continue
            code = j.get('error', {}).get('code')
            if code in ('maxlag', 'ratelimited', 'readonly', 'internal_api_error_DBQueryError'): time.sleep(10 * (attempt + 1)); continue
            if code == 'badtoken': s.token = s.call(action='query', meta='tokens')['query']['tokens']['csrftoken']; p['token'] = s.token; q = urllib.parse.urlencode(p); continue
            return j
        sys.exit('The wiki kept refusing (last answer: %s). Run the same command again later; it continues where it stopped.' % str(j)[:200])
    def login(s, user, pw):
        t = s.call(action='query', meta='tokens', type='login')['query']['tokens']['logintoken']; r = s.call(True, action='login', lgname=user, lgpassword=pw, lgtoken=t)
        if r.get('login', {}).get('result') != 'Success': sys.exit('Login failed: %s. Use a bot password from Special:BotPasswords, written as Name@botname.' % r.get('login', {}).get('reason', r))
        s.token = s.call(action='query', meta='tokens')['query']['tokens']['csrftoken']
    def find(s, label, typ):
        for x in s.call(action='wbsearchentities', search=label, language='en', uselang='en', type=typ, limit=30).get('search', []):
            if (x.get('label') or '').lower() == label.lower(): return x['id']
    def edit(s, data, new, summary):
        r = s.call(True, action='wbeditentity', new=new, data=json.dumps(data, ensure_ascii=False), token=s.token, bot=1, maxlag=5, summary=summary)
        if 'entity' not in r: raise RuntimeError(json.dumps(r.get('error', r), ensure_ascii=False)[:400])
        return r['entity']['id']
    def mst_lexemes(s, lang):                        # (lemma, category item) -> lexeme id, for lexemes that are already in the wiki
        ids, cont, res = [], {}, {}
        while True:
            r = s.call(action='query', list='allpages', apnamespace=146, aplimit=500, **cont); ids += [p['title'].split(':')[1] for p in r['query']['allpages']]
            if 'continue' not in r: break
            cont = r['continue']
        for i in range(0, len(ids), 50):
            for k, e in s.call(action='wbgetentities', ids='|'.join(ids[i:i + 50])).get('entities', {}).items():
                if e.get('language') == lang:
                    for lm in e.get('lemmas', {}).values(): res[(lm['value'], e.get('lexicalCategory'))] = k
        return res
def stmt(p, dv): return {'mainsnak': {'snaktype': 'value', 'property': p, 'datavalue': dv}, 'type': 'statement', 'rank': 'normal'}
def S(v): return {'value': v, 'type': 'string'}
def Q(x): return {'value': {'amount': '+%s' % x, 'unit': '1'}, 'type': 'quantity'}
def lexeme(rec, lang, code, cat, P, status, sense_claims=True):
    senses = []
    for s in rec['senses']:
        g = {'en': {'language': 'en', 'value': s['en']}}
        if s.get('ru'): g['ru'] = {'language': 'ru', 'value': s['ru']}
        d = {'add': '', 'glosses': g}
        if sense_claims: d['claims'] = [stmt(P['id'], S(i)) for i in s['ids']] + [stmt(P['type'], S(s['type'])), stmt(P['conf'], Q(s['conf']))]
        senses.append(d)
    return {'type': 'lexeme', 'lemmas': {code: {'language': code, 'value': rec['lemma']}}, 'language': lang, 'lexicalCategory': cat, 'claims': [stmt(status, S('unverified'))], 'senses': senses}
if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--user'); ap.add_argument('--limit', type=int, default=0); ap.add_argument('--dry-run', action='store_true'); ap.add_argument('--sleep', type=float, default=0.1)
    ap.add_argument('--types', default='root,primary,variant', help='import only lexemes whose strongest meaning has one of these types'); ap.add_argument('--no-sense-claims', action='store_true'); ap.add_argument('--yes', action='store_true'); ap.add_argument('--data', default=DATA)
    a = ap.parse_args(); recs = [json.loads(l) for l in open(a.data, encoding='utf-8')]; types = set(a.types.split(',')); recs = [r for r in recs if r['senses'][0]['type'] in types]
    state_file = os.path.join(os.path.dirname(os.path.abspath(a.data)), 'wikibase_state.json'); state = json.load(open(state_file, encoding='utf-8')) if os.path.exists(state_file) else {}
    wb = WB(); lang = wb.find('Modern Standard Turkic', 'item')
    if not lang: sys.exit('The wiki has no item labelled "Modern Standard Turkic".')
    code = 'mis-x-' + lang; status = wb.find('verification status', 'property'); P = {k: wb.find(v[0], 'property') for k, v in PROPS.items()}; cat = {c: wb.find(c, 'item') for c in CATS}
    print(f'wiki: language item {lang}, lemma code {code}, verification status {status}; properties {P}; categories missing: {[c for c in cat if not cat[c]]}')
    if a.dry_run:
        for r in recs[:a.limit or 3]: print(json.dumps(lexeme(r, lang, code, cat.get(r['category']) or '<new item: %s>' % r['category'], {k: P[k] or '<new property: %s>' % PROPS[k][0] for k in P}, status or '<verification status>', not a.no_sense_claims), ensure_ascii=False))
        print(f'dry run: {len(recs):,} lexemes in the data file, {len(state):,} already imported according to {os.path.basename(state_file)}'); sys.exit(0)
    if not a.user: sys.exit('Give --user "Name@botname" (a bot password from Special:BotPasswords), or use --dry-run.')
    wb.login(a.user, os.environ.get('MST_WB_PASSWORD') or getpass.getpass('Bot password for %s: ' % a.user))
    if not status: sys.exit('The wiki has no property labelled "verification status".')
    have = wb.mst_lexemes(lang); todo = [r for r in recs if r['lemma'] + '\t' + r['category'] not in state and (r['lemma'], cat.get(r['category'])) not in have]
    if a.limit: todo = todo[:a.limit]
    print(f'{len(have):,} MST lexemes are in the wiki, {len(state):,} in the state file; {len(todo):,} lexemes will be created now' + ('' if all(P.values()) else f'; new properties: {[PROPS[k][0] for k in P if not P[k]]}') + ('' if all(cat.values()) else f'; new category items: {[c for c in cat if not cat[c]]}'))
    if not todo: sys.exit(0)
    if not a.yes and input('Continue? [y/N] ').strip().lower() != 'y': sys.exit('Stopped; nothing was written.')
    for k, (en, uz, dt, desc) in PROPS.items():
        if not P[k]: P[k] = wb.edit({'labels': {'en': {'language': 'en', 'value': en}, 'uz': {'language': 'uz', 'value': uz}}, 'descriptions': {'en': {'language': 'en', 'value': desc}}, 'datatype': dt}, 'property', 'MST dictionary import: property'); print('created property', P[k], en)
    for c, uz in CATS.items():
        if not cat[c] and any(r['category'] == c for r in todo): cat[c] = wb.edit({'labels': {'en': {'language': 'en', 'value': c}, 'uz': {'language': 'uz', 'value': uz}}, 'descriptions': {'en': {'language': 'en', 'value': 'lexical category'}}}, 'item', 'MST dictionary import: lexical category'); print('created item', cat[c], c)
    done = bad = streak = 0; t0 = time.time(); err = open(os.path.join(os.path.dirname(state_file), 'wikibase_errors.jsonl'), 'a', encoding='utf-8')
    try:
        for r in todo:
            try:
                state[r['lemma'] + '\t' + r['category']] = wb.edit(lexeme(r, lang, code, cat[r['category']], P, status, not a.no_sense_claims), 'lexeme', 'MST dictionary v0.1 import'); done += 1; streak = 0
            except RuntimeError as e:
                bad += 1; streak += 1; err.write(json.dumps({'lemma': r['lemma'], 'category': r['category'], 'error': str(e)}, ensure_ascii=False) + '\n'); err.flush()
                if streak == 1: print('  error for', r['lemma'], '-', str(e)[:200], flush=True)
                if streak >= 10: print('Ten errors in a row: stopping. See wikibase_errors.jsonl.'); break
            if (done + bad) % 50 == 0:
                json.dump(state, open(state_file, 'w', encoding='utf-8'), ensure_ascii=False); el = time.time() - t0; print(f'  {done + bad:,} of {len(todo):,} | created {done:,}, errors {bad} | {el / 60:.1f} min, about {el / max(done + bad, 1) * (len(todo) - done - bad) / 3600:.1f} h left', flush=True)
            time.sleep(a.sleep)
    except KeyboardInterrupt: print('\nInterrupted.')
    finally: json.dump(state, open(state_file, 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'created {done:,} lexemes, {bad} errors. State: {state_file}. Run the same command again to continue.')
