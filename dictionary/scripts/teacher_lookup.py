#!/usr/bin/env python3
"""MST · 8c-qadam (v0.2): qidiruv jadvalidagi model taxminlari (C, D) va o'zak + qoldiq bo'linishlari (B, src='stem') o'rniga tarjimon o'qituvchisining tahlili.
O'qituvchi so'zni o'z tilining morfologik tahlilchisi bilan lemma + teglarga ajratadi, lemmani lug'atdagi MST o'zagiga, teglarni
standartning 5-bo'limidagi qo'shimchalarga o'giradi (translator/teacher). Bunday shakl B darajaga o'tadi, manbasi 'teacher'.
Kirish: mst_out/mst_lookup.parquet, translator/data/words/<col>.parquet (build_words.py chiqishi). Chiqish: o'sha mst_lookup.parquet va lookup_stats.json."""
import os as _os
TT = _os.environ.get('TPC_ROOT', _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))
WORDS = _os.environ.get('MST_TEACHER_WORDS', _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', 'translator', 'data', 'words'))
import json, duckdb
OUT = TT + '/mst_out'
con = duckdb.connect(); con.execute("PRAGMA threads=2; PRAGMA memory_limit='4000MB'")
con.execute(f"CREATE TABLE lk AS SELECT * FROM read_parquet('{OUT}/mst_lookup.parquet')")
con.execute(f"""CREATE TABLE tw AS SELECT regexp_extract(filename, '([a-z]{{3}}_[A-Za-z]{{4}})\\.parquet$', 1) AS col, word, mst FROM read_parquet('{WORDS}/*.parquet', filename=true)
               WHERE src = 'analysed' AND mst IS NOT NULL AND mst <> ''""")
before = dict(con.execute("SELECT conf_class, count(*) FROM lk GROUP BY 1").fetchall())
n = con.execute("""UPDATE lk SET mst = tw.mst, src = 'teacher', conf_class = 'B' FROM tw
                   WHERE lk.col = tw.col AND lk.word = tw.word AND (lk.conf_class IN ('C', 'D') OR lk.src = 'stem') AND lk.mst <> tw.mst""").fetchall()
after = dict(con.execute("SELECT conf_class, count(*) FROM lk GROUP BY 1").fetchall())
con.execute(f"COPY lk TO '{OUT}/mst_lookup.parquet.tmp' (FORMAT parquet, COMPRESSION zstd)")
_os.replace(f'{OUT}/mst_lookup.parquet.tmp', f'{OUT}/mst_lookup.parquet')
st = con.execute("SELECT col, conf_class, count(*) n, sum(freq) tok FROM lk GROUP BY ALL ORDER BY col, conf_class").fetchall()
json.dump([dict(col=a, conf_class=b, types=int(c), tokens=int(d)) for a, b, c, d in st], open(f'{OUT}/lookup_stats.json', 'w'), indent=0)
print('teacher tahlili bilan almashtirildi:', n, '| oldin:', before, '| keyin:', after)
