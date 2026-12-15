# MST dictionary in the Wikibase

**Current data: v0.2** (`../v0.2/wikibase/`): `mst_lexemes.jsonl` (44,047 MST lexemes), `lang_lexemes.jsonl` (112,792 words of 42 Turkic languages in their own script, each linked to its MST lexemes by the property *MST equivalent*; words that occur only in phrases have the status *needs MST*), `source_words.parquet` (every source word with its lexicon entry, the input of `build_lexemes.py`), `stats.json`.

## Licence and glosses (2026-12-15)

Everything in the wiki is CC0 1.0 (owner's decision; the repository keeps its own licences and the glosses; the Wikibase Cloud hosting policy requires structured data to be CC0 or public domain; statement on `Project:Copyrights`). The English and Russian glosses of the source tables (Wiktionary: CC BY-SA; NorthEuraLex, GATITOS: CC BY) are therefore **not** imported: lexemes have no senses, and the dictionary entry ids (`MST dictionary ID`), the entry type and the confidence are statements of the lexeme. The first 23,386 lexemes were created with senses and glosses and were cleaned by `mstImport.cleanup()`. Glosses can come back when they are written from scratch or taken from CC0 sources.

## Import in the browser (v0.2)

`browser_import.js` runs inside a page of https://mstdict.wikibase.cloud/ in the browser of a signed-in user (the owner's account has the bot group so that the edits are flagged as bot edits). It reads the two files from the GitHub Pages site, creates missing properties and lexical-category items, skips lexemes that already exist, creates the MST lexemes and then the language lexemes, and keeps its progress in the browser's localStorage, so it continues where it stopped. No password or token is handled by the script.

```js
// in the browser console on a page of the wiki, after pasting browser_import.js
await mstImport.setup(); mstImport.run({ limit: 20 });   // test
mstImport.run();                                           // everything
mstImport.status(); mstImport.stop();
```

## Python importer (v0.1)

The rest of this file describes the earlier route with a bot password, kept as an alternative.

# MST dictionary on Wikibase

The MST lexicon as lexemes in the Wikibase <https://mstdict.wikibase.cloud/>. The wiki is the place for people to browse, correct and verify entries; the files in this repository stay the source that the pipeline produces.

## What is imported

`build_lexemes.py` turns `dictionary/v0.1/MST_lexicon.parquet` (63,529 rows, one per word, meaning and source) into `dictionary/v0.1/wikibase/mst_lexemes.jsonl`: **45,882 lexemes with 57,555 senses**. Rows with the same word, lexical category and English gloss are merged into one sense. Counts by category are in `dictionary/v0.1/wikibase/stats.json`.

The import follows what the wiki already contained when it started (51 items, 3 properties, 43 hand-made lexemes):

| In the wiki | Used for |
|---|---|
| Item `Modern Standard Turkic` (Q1) | language of every imported lexeme; lemmas are stored under the code `mis-x-Q1` |
| Items `noun`, `verb`, `adjective`, `adverb`, `pronoun`, `numeral` | lexical category; the script adds `proper noun`, `interjection`, `adposition`, `conjunction`, `determiner`, `affix`, `particle`, `phrase`, `symbol`, `unspecified` |
| Property `verification status` | set to `unverified` on every imported lexeme: these are machine-made entries |
| Property `MST equivalent` | not touched; it links lexemes of the individual languages to an MST lexeme |

Each sense has an English gloss (and a Russian one where the lexicon has it) and three statements, for which the script creates the properties:

| Property | Type | Meaning |
|---|---|---|
| MST dictionary ID | external id | entry id(s) of the lexicon rows merged into this sense |
| entry type | string | `root`, `primary` or `variant` |
| confidence | quantity | confidence of the vote, 0 to 1 |

A lexeme that is already in the wiki with the same lemma and category (for example `su`, noun) is skipped, so hand-made entries are never overwritten. Forms of the individual languages (the evidence behind each MST word) and the 7.77 million word-form lookup are not imported.

## Running the import

The script needs Python 3.8 or newer and nothing else. It logs in with a **bot password**, which only the wiki's owner can create and which is never written to a file:

1. In the wiki open `Special:BotPasswords`, create one (for example named `import`) with the grants *High-volume (bot) access*, *Edit existing pages* and *Create, edit, and move pages*. The wiki shows a login name of the form `Name@import` and a password.
2. Look at what would be sent, without logging in: `python dictionary/wikibase/import_lexemes.py --dry-run --limit 3`
3. Test with twenty lexemes: `python dictionary/wikibase/import_lexemes.py --user "Name@import" --limit 20`, then look at them in the wiki.
4. Everything: `python dictionary/wikibase/import_lexemes.py --user "Name@import"`. It can be stopped with Ctrl+C and started again; `wikibase_state.json` next to the data file records what is done. `--types root,primary` imports the stronger entries first.

If the wiki rejects statements on senses, rerun with `--no-sense-claims` (lexemes then carry lemma, category, glosses and the verification status only). Errors are collected in `wikibase_errors.jsonl`.

The import was written without write access to the wiki, so the writing part is untested until step 3 has been run.
