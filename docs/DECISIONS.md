# Decision log

Why things are the way they are. Add an entry whenever a choice is made that a later maintainer might want to reverse. Newest last.

| # | Decision | Reason | Alternatives rejected |
|---|---|---|---|
| 1 | The dataset uses one wide, sparse table: a row is one meaning, a column is one language in one script (`<ISO 639-3>_<ISO 15924>`). | Multi-way rows are what a common standard needs; pairs can always be derived from it. | One file per language pair. |
| 2 | Rows are sorted into quality tiers A–F and never mixed silently. | Human translation, interface strings, mined pairs and loose alignments must be separable in training and evaluation. | A single quality score. |
| 3 | Public data holds only sources that may be redistributed; the full private build is not published. | The owner chose "only permitted sources". | Publishing everything with a warning. |
| 4 | MST is written only in the 34-letter Common Turkic Alphabet. | Requirement of the project; one script for all. | Keeping national letters. |
| 5 | Forms are chosen by a double majority of languages and speakers, continuing the Ortatürk and Öztürk method. | Neither the many small languages nor the few large ones should decide alone. | Speakers only (Turkish would dominate); languages only. |
| 6 | Proto-Turkic gets 28% of the language vote. | Öztürk counts 14 historical among 50 voters; history breaks ties toward the inherited form. | No historical vote. |
| 7 | Below confidence 0.5 the medoid (an attested form) is used instead of a letter-by-letter mix. | A mix of disagreeing forms can be a word that exists nowhere. | Always mixing. |
| 8 | Cognate sets are clustered at similarity 0.36. | Best balance against expert cognate classes (precision 0.946, recall 0.838). | |
| 9 | Corpus-voted forms are used to train the normaliser but are not written into the lookup. | They were noisy (`katta` → `hatta`, `geldi` against `keldi`). | Using them directly. |
| 10 | A lookup form whose stem is split off is scored by the frequency of the remainder, not by the longest matching stem. | Longest match segmented wrongly (`tastar` → `tasta` + `r`). | Longest prefix. |
| 11 | The site is static, versioned, and reads large tables with HTTP range requests. | Free, permanent hosting on GitHub Pages; a 210 MB lookup cannot be downloaded whole. | A server with a database. |
| 12 | The translator is built as teacher → student. | No text exists in MST, so a neural model has nothing to learn from until rules write some. | Training directly on parallel data between existing languages. |
| 13 | NLLB weights are not used; the model is trained from scratch under an open licence. | NLLB is CC BY-NC; the project should be as open as PostgreSQL. | Fine-tuning NLLB. |
| 14 | Apertium analysers are used as tools only. | GPL-3.0 code must not end up inside the model or the site. | Shipping analysers in the browser. |
| 15 | The student reads and writes characters, without a language tag. | Any script and any language must work without the user saying which; a character vocabulary of about 1,300 symbols covers all scripts and halves sequence length for Cyrillic and Arabic compared with bytes. | Byte level (first draft); subword units; a language tag. |
| 16 | FLORES-200 is never used for training, and words that occur only there are kept out too. | It is the only evaluation set shared by all major languages. | |
| 17 | Strict lexical transfer (542 words) is kept; the loose table is rejected although it scored higher (32.01 against 31.50). | It replaced words wrongly; a higher score from wrong words is not progress. | |
| 18 | Tense tags are mapped by branch: Oghuz `aor` is the aorist, elsewhere `aor` is the present; Oghuz `fut` is the future, Kipchak `fut` is the aorist. | The analysers use the same tag names for different tenses. | One mapping for all. |
| 19 | The first student run is three hours, not the full twelve. | The pipeline had never run on Kaggle; a short run shows faults early and costs a tenth of the weekly quota. | |
| 21 | Personal pronouns: every case form is voted separately, then the paradigm is levelled. Cells where levelling overrode the vote: first person genitive (`menim` by the vote without the historical layer, `meniñ` kept as in dictionary v0.1 and parallel to `seniñ`), third person dative (`ona` → `oña`, parallel to `maña`, `saña`), and the plural pronouns (short Oghuz forms `biziñ, bizi, olara` → regular `bizniñ, bizni, olarğa` with the voted noun suffixes). The forms of the eleven languages were typed in by hand and not checked by speakers. | A mixed paradigm such as `maña, saña, ona` exists in no Turkic language; a standard needs paradigms that can be learned as one pattern. | Taking each voted cell as it is. |
| 22 | A bonus for reading a word as an uninflected dictionary word (Turkish `yasa` 'law', not `yas` + dative) was tried and switched off. | With the bonus T3 fell from 31.65 to 31.61; without labelled data there is no evidence that it helps. | Keeping it on. |
| 20 | The translator will run in the visitor's browser on GitHub Pages. | Free and permanent; no server to keep alive. Hugging Face Spaces that run code need a paid plan according to its documentation (checked 2026-12-13). | A hosted server. |
