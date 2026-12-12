#!/bin/bash
# Wiktionary va Wikidata sitelinks'ni oldindan filtrlash (C darajasidagi vositalar bilan, tez)
cd "${TPC_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
mkdir -p work/wikt work/wikidata
TC='tr|az|azb|uz|uzs|kk|ky|tk|tt|ba|ug|crh|cv|sah|kaa|tyv|kjh|alt|gag|krc|kum|nog|ota|otk|cjs|dlg|sty|slr|kdr|atv|kim|qxq|klj|bgx|uum|jct|ybe|ili|kmz|chg|xqa|qwm|xbo|zkz|xpc|aib|clw|trk-pro|trk-oat|trk-ogz-pro|trk-kip-pro|trk-cmn-pro|trk-ogr-pro'
( zcat raw/kaikki/raw-wiktextract-data.jsonl.gz | LC_ALL=C grep -E "\"(lang_code|code)\": ?\"($TC)\"" > work/wikt/filtered.jsonl; echo "WIKT $(wc -l < work/wikt/filtered.jsonl)" ) &
SITES="enwiki|ruwiki|trwiki|azwiki|azbwiki|uzwiki|kkwiki|kywiki|tkwiki|ttwiki|bawiki|ugwiki|crhwiki|cvwiki|sahwiki|kaawiki|tyvwiki|gagwiki|krcwiki|kumwiki|nogwiki|altwiki|kjhwiki|cjswiki|dlgwiki"
# dump formati: har satrda bitta yozuv -> (row_id,item_id,'site','title'),
( zcat raw/wikidata/wb_items_per_site.sql.gz | LC_ALL=C grep -E "^\\([0-9]+,[0-9]+,'($SITES)'," > work/wikidata/sitelinks.txt; echo "WD $(wc -l < work/wikidata/sitelinks.txt)" ) &
wait; echo PREPDONE
