/*
 * MST dictionary -> https://mstdict.wikibase.cloud/ : import that runs inside a page of the wiki, in the browser of a signed-in user.
 *
 * Use: open any page of the wiki while signed in, open the browser console, paste this file, then
 *     await mstImport.setup()                 // finds or creates the properties and lexical-category items; reads what the wiki already has
 *     mstImport.run({ limit: 20 })            // test: 20 lexemes
 *     mstImport.run()                         // everything (MST lexemes first, then the words of the Turkic languages)
 *     mstImport.status()                      // progress; mstImport.stop() stops after the edits in flight
 *     mstImport.cleanup()                     // once: removes the senses (glosses) that lexemes created before 2026-12-15 still have
 * Data: dictionary/<version>/wikibase/mst_lexemes.jsonl and lang_lexemes.jsonl of github.com/overlordbyte/mst (built by build_lexemes.py),
 * read from the GitHub Pages site. Progress (which record became which lexeme) is kept in localStorage of the wiki's origin, so a run
 * that is stopped or interrupted continues where it stopped. No password or token is handled by this file: it uses the session of the
 * signed-in user through mw.Api. Edits are flagged as bot edits when the user is in the bot group.
 */
(function () {
  const VER = window.MST_VER || 'v0.2';
  const BASE = window.MST_DATA || ('https://overlordbyte.github.io/mst/dictionary/' + VER + '/wikibase/');
  const LS = 'mstImport:' + VER + ':';
  const api = new mw.Api({ ajax: { timeout: 120000 } });
  const PROPS = {
    id: ['MST dictionary ID', 'MST lugʻati identifikatori', 'external-id', 'Entry id of the MST dictionary on GitHub (overlordbyte/mst)'],
    type: ['entry type', 'yozuv turi', 'string', 'root, primary or variant: how the MST dictionary classifies this meaning of the word'],
    conf: ['confidence', 'ishonch darajasi', 'quantity', 'Confidence of the vote that produced the form, from 0 to 1'],
  };
  const CATS = { noun: 'ot', verb: 'feʼl', adjective: 'sifat', adverb: 'ravish', pronoun: 'olmosh', numeral: 'son', 'proper noun': 'atoqli ot', interjection: 'undov', adposition: 'koʻmakchi',
    conjunction: 'bogʻlovchi', determiner: 'aniqlovchi soʻz', affix: 'qoʻshimcha', particle: 'yuklama', phrase: 'ibora', symbol: 'belgi', unspecified: 'turkumi aniqlanmagan' };
  const S = { P: {}, cat: {}, lang: null, status: null, equiv: null, code: null, have: new Map(), map: {}, stop: false, running: false,
    done: { mst: 0, lang: 0 }, err: [], t0: 0, total: { mst: 0, lang: 0 }, badcode: {}, botflag: false, log: [] };
  const say = (m) => { S.log.push(new Date().toISOString().slice(11, 19) + ' ' + m); if (S.log.length > 200) S.log.shift(); console.log('[mstImport] ' + m); };
  const load = (k, d) => { try { return JSON.parse(localStorage.getItem(LS + k)) ?? d; } catch (e) { return d; } };
  const save = (k, v) => { try { localStorage.setItem(LS + k, JSON.stringify(v)); } catch (e) { say('localStorage: ' + e.message); } };
  const stmt = (p, dv) => ({ mainsnak: { snaktype: 'value', property: p, datavalue: dv }, type: 'statement', rank: 'normal' });
  const str = (v) => ({ value: v, type: 'string' });
  const qty = (x) => ({ value: { amount: '+' + x, unit: '1' }, type: 'quantity' });
  const lexref = (id) => ({ value: { 'entity-type': 'lexeme', 'numeric-id': +id.slice(1), id }, type: 'wikibase-entityid' });
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  async function call(params, post) {
    for (let a = 0; a < 8; a++) {
      const q = post ? api.postWithEditToken(Object.assign({ formatversion: 2, maxlag: 5 }, params)) : api.get(Object.assign({ formatversion: 2 }, params));
      try {
        return await new Promise((ok, no) => q.then(ok, (code, res) => no({ code, res })));   // mw.Api rejects with (code, result)
      } catch (x) {
        const c = typeof x.code === 'string' ? x.code : 'http', res = x.res;
        if (['maxlag', 'ratelimited', 'readonly', 'http', 'internal_api_error_DBQueryError', 'internal_api_error_DBConnectionError', 'failed-save'].includes(c) || /^internal_api_error/.test(c)) { await sleep(4000 * (a + 1)); continue; }
        throw new Error(c + ': ' + JSON.stringify((res && res.error) || res || '').slice(0, 300));
      }
    }
    throw new Error('the wiki kept refusing');
  }
  async function find(label, type) {
    const r = await call({ action: 'wbsearchentities', search: label, language: 'en', uselang: 'en', type, limit: 30 });
    const x = (r.search || []).find((x) => (x.label || '').toLowerCase() === label.toLowerCase());
    return x ? x.id : null;
  }
  async function create(data, nw, summary) {
    const r = await call({ action: 'wbeditentity', new: nw, data: JSON.stringify(data), bot: 1, summary }, true);
    return r.entity.id;
  }
  async function readLexemes() {                       // (language item, lemma, category) -> lexeme id, for everything already in the wiki
    let ids = [], cont = {};
    for (;;) {
      const r = await call(Object.assign({ action: 'query', list: 'allpages', apnamespace: 146, aplimit: 500 }, cont));
      ids = ids.concat(r.query.allpages.map((p) => p.title.split(':')[1]));
      if (!r.continue) break; cont = r.continue;
    }
    for (let i = 0; i < ids.length; i += 50) {
      const r = await call({ action: 'wbgetentities', ids: ids.slice(i, i + 50).join('|') });
      for (const [k, e] of Object.entries(r.entities || {})) for (const lm of Object.values(e.lemmas || {})) S.have.set(e.language + '\t' + lm.value + '\t' + e.lexicalCategory, k);
    }
    return ids.length;
  }
  async function jsonl(name) {
    const r = await fetch(BASE + name, { cache: 'no-cache' });
    if (!r.ok) throw new Error(name + ': HTTP ' + r.status);
    return (await r.text()).split('\n').filter(Boolean).map((l) => JSON.parse(l));
  }

  async function setup() {
    const u = (await call({ action: 'query', meta: 'userinfo', uiprop: 'groups|rights' })).query.userinfo;
    if (u.anon !== undefined || !u.rights.includes('edit')) throw new Error('sign in first');
    S.botflag = u.rights.includes('bot');
    S.lang = await find('Modern Standard Turkic', 'item'); if (!S.lang) throw new Error('no item "Modern Standard Turkic"');
    S.code = 'mis-x-' + S.lang; S.status = await find('verification status', 'property'); S.equiv = await find('MST equivalent', 'property');
    if (!S.status || !S.equiv) throw new Error('missing property "verification status" or "MST equivalent"');
    for (const [k, [en, uz, dt, desc]] of Object.entries(PROPS)) {
      S.P[k] = await find(en, 'property');
      if (!S.P[k]) { S.P[k] = await create({ labels: { en: { language: 'en', value: en }, uz: { language: 'uz', value: uz } }, descriptions: { en: { language: 'en', value: desc } }, datatype: dt }, 'property', 'MST dictionary import: property'); say('created property ' + en + ' = ' + S.P[k]); }
    }
    for (const [c, uz] of Object.entries(CATS)) {
      S.cat[c] = await find(c, 'item');
      if (!S.cat[c]) { S.cat[c] = await create({ labels: { en: { language: 'en', value: c }, uz: { language: 'uz', value: uz } }, descriptions: { en: { language: 'en', value: 'lexical category' } } }, 'item', 'MST dictionary import: lexical category'); say('created category ' + c + ' = ' + S.cat[c]); }
    }
    S.map = load('map', {}); S.badcode = load('badcode', {});
    const n = await readLexemes();
    say(`user ${u.name} (bot flag: ${S.botflag}); MST item ${S.lang}, code ${S.code}; status ${S.status}, equivalent ${S.equiv}; properties ${JSON.stringify(S.P)}; ${n} lexemes in the wiki; ${Object.keys(S.map).length} records mapped in this browser`);
    return { user: u.name, bot: S.botflag, lexemesInWiki: n, mapped: Object.keys(S.map).length, P: S.P, cat: S.cat };
  }

  // v0.2, 2026-12-15: no senses and no glosses (the glosses of the sources are not CC0); dictionary ids, type and confidence are statements of the lexeme
  function mstClaims(r) {
    const ids = [...new Set(r.senses.flatMap((s) => s.ids))].slice(0, 30);
    return [stmt(S.status, str(r.status))].concat(ids.map((i) => stmt(S.P.id, str(i))), [stmt(S.P.type, str(r.senses[0].type)), stmt(S.P.conf, qty(Math.max(...r.senses.map((s) => s.conf))))]);
  }
  function mstData(r) {
    return { type: 'lexeme', lemmas: { [S.code]: { language: S.code, value: r.lemma } }, language: S.lang, lexicalCategory: S.cat[r.category], claims: mstClaims(r) };
  }
  function langData(r, code) {
    const links = r.links.map((k) => S.map['m\t' + k]).filter(Boolean);
    return { type: 'lexeme', lemmas: { [code]: { language: code, value: r.lemma } }, language: r.item, lexicalCategory: S.cat[r.category],
      claims: links.map((l) => stmt(S.equiv, lexref(l))).concat([stmt(S.status, str(links.length ? r.status : 'needs MST'))]) };
  }
  async function one(kind, r) {
    const mk = kind === 'mst' ? 'm\t' + r.key : 'l\t' + r.item + '\t' + r.lemma + '\t' + r.category;
    if (S.map[mk]) return 'skip';
    if (kind === 'mst') {
      const ex = S.have.get(S.lang + '\t' + r.lemma + '\t' + S.cat[r.category]);
      if (ex) { S.map[mk] = ex; return 'skip'; }
      S.map[mk] = await create(mstData(r), 'lexeme', 'MST dictionary ' + VER + ' import');
    } else {
      const ex = S.have.get(r.item + '\t' + r.lemma + '\t' + S.cat[r.category]);
      if (ex) { S.map[mk] = ex; return 'skip'; }
      let code = S.badcode[r.item] || r.code;
      try { S.map[mk] = await create(langData(r, code), 'lexeme', 'MST dictionary ' + VER + ' import: word of ' + r.lang); }
      catch (e) {
        if (code !== 'mis-x-' + r.item && /language|lemma/i.test(e.message)) { S.badcode[r.item] = 'mis-x-' + r.item; save('badcode', S.badcode); say('code ' + code + ' refused, using mis-x-' + r.item);
          S.map[mk] = await create(langData(r, S.badcode[r.item]), 'lexeme', 'MST dictionary ' + VER + ' import: word of ' + r.lang); }
        else throw e;
      }
    }
    return 'new';
  }
  async function phase(kind, recs, limit, par) {
    S.total[kind] = recs.length; let i = 0, made = 0, streak = 0;
    const worker = async () => {
      while (!S.stop) {
        const k = i++; if (k >= recs.length || (limit && made >= limit)) return;
        try { const r = await one(kind, recs[k]); if (r === 'new') { made++; S.done[kind]++; } streak = 0; }
        catch (e) {
          streak++; S.err.push({ kind, rec: recs[k].key || recs[k].lemma, error: e.message }); if (S.err.length > 500) S.err.shift(); say('error ' + (recs[k].key || recs[k].lemma) + ': ' + e.message.slice(0, 160));
          if (streak >= 15) { S.stop = true; say('fifteen errors in a row: stopping'); }
        }
        if ((made + 1) % 100 === 0) save('map', S.map);
      }
    };
    await Promise.all(Array.from({ length: par }, worker)); save('map', S.map);
    return made;
  }
  async function run(opt = {}) {
    if (S.running) return 'already running';
    if (!S.lang) await setup();
    S.running = true; S.stop = false; S.t0 = Date.now(); const par = opt.parallel || 3;
    try {
      const m = await jsonl('mst_lexemes.jsonl'); say(m.length + ' MST lexemes in the data');
      const a = await phase('mst', m, opt.limit, par); say('MST lexemes created now: ' + a);
      if (!S.stop && !opt.mstOnly) {
        const l = await jsonl('lang_lexemes.jsonl'); say(l.length + ' words of the Turkic languages in the data');
        const b = await phase('lang', l, opt.limit, par); say('language lexemes created now: ' + b);
      }
    } finally { S.running = false; save('map', S.map); say('run ended'); }
    return status();
  }
  // Lexemes created by this importer before 2026-12-15 14:30 (Tashkent) carry senses with glosses: remove the senses and put the
  // dictionary statements on the lexeme. Only lexemes from L84 on are touched (L1-L83 were made by hand before the import).
  async function cleanup(opt = {}) {
    if (!S.lang) await setup();
    S.running = true; S.stop = false; S.t0 = Date.now();
    const done = new Set(load('clean', [])); let made = 0, streak = 0;
    const m = await jsonl('mst_lexemes.jsonl'); const byKey = new Map(m.map((r) => ['m\t' + r.key, r]));
    const l = await jsonl('lang_lexemes.jsonl'); for (const r of l) byKey.set('l\t' + r.item + '\t' + r.lemma + '\t' + r.category, r);
    const todo = Object.entries(S.map).filter(([k, id]) => +id.slice(1) >= (opt.from || 84) && !done.has(id));
    S.total.clean = todo.length; say(todo.length + ' lexemes to clean');
    let i = 0;
    const worker = async () => {
      while (!S.stop) {
        const k = i++; if (k >= todo.length) return;
        const [key, id] = todo[k]; const r = byKey.get(key);
        try {
          const e = (await call({ action: 'wbgetentities', ids: id })).entities[id];
          const data = { senses: (e.senses || []).map((s) => ({ id: s.id, remove: '' })) };
          if (key[0] === 'm' && r && !(e.claims && e.claims[S.P.id] && e.claims[S.P.id].length)) data.claims = mstClaims(r).slice(1);
          if (data.senses.length || data.claims) { await call({ action: 'wbeditentity', id, data: JSON.stringify(data), bot: 1, summary: 'MST dictionary: remove glosses (not CC0); dictionary statements on the lexeme' }, true); made++; }
          done.add(id); streak = 0;
          if (done.size % 100 === 0) save('clean', [...done]);
        } catch (e) { streak++; S.err.push({ kind: 'clean', rec: id, error: e.message }); say('clean ' + id + ': ' + e.message.slice(0, 160)); if (streak >= 15) { S.stop = true; say('fifteen errors in a row: stopping'); } }
        S.done.clean = made;
      }
    };
    try { await Promise.all(Array.from({ length: opt.parallel || 3 }, worker)); } finally { save('clean', [...done]); S.running = false; say('cleanup ended: ' + made + ' edited'); }
    return status();
  }
  function status() {
    const el = (Date.now() - S.t0) / 60000, mapped = Object.keys(S.map);
    return { running: S.running, stopped: S.stop, minutes: +el.toFixed(1), createdThisRun: S.done, inData: S.total, mapped: { mst: mapped.filter((k) => k[0] === 'm').length, lang: mapped.filter((k) => k[0] === 'l').length },
      errors: S.err.length, lastErrors: S.err.slice(-3), log: S.log.slice(-6) };
  }
  window.mstImport = { setup, run, cleanup, status, stop: () => { S.stop = true; return 'stopping after the edits in flight'; }, state: S, mstData, langData };
  say('loaded; data from ' + BASE);
})();
