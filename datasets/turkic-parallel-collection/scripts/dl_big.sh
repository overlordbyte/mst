#!/bin/bash
# Katta fayllarni qayta davom ettiriladigan (resumable) usulda yuklash
ROOT="${TPC_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"; mkdir -p "$ROOT/raw"/{kaikki,wikidata,tatoeba,flores,dilmash,logs}; cd "$ROOT/raw"
dl(){ curl -sS -L -C - --retry 8 --retry-delay 5 --retry-all-errors -o "$2" "$1" && echo "OK $2 $(stat -c%s "$2")" || echo "FAIL $2"; }
( dl https://downloads.tatoeba.org/exports/links.tar.bz2 tatoeba/links.tar.bz2
  dl https://downloads.tatoeba.org/exports/sentences_detailed.tar.bz2 tatoeba/sentences_detailed.tar.bz2
  dl https://dl.fbaipublicfiles.com/nllb/flores200_dataset.tar.gz flores/flores200_dataset.tar.gz
  for f in kaa_uzb kaa_rus kaa_eng; do dl https://huggingface.co/datasets/tahrirchi/dilmash/resolve/main/data/$f-00000-of-00001.parquet dilmash/$f.parquet; done
  dl https://dumps.wikimedia.org/wikidatawiki/latest/wikidatawiki-latest-wb_items_per_site.sql.gz wikidata/wb_items_per_site.sql.gz
) > logs/dl_a.log 2>&1 &
( dl https://kaikki.org/dictionary/raw-wiktextract-data.jsonl.gz kaikki/raw-wiktextract-data.jsonl.gz
) > logs/dl_b.log 2>&1 &
wait
echo ALLDONE
