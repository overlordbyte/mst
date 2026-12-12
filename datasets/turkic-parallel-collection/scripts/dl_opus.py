#!/usr/bin/env python3
"""OPUS'dan tanlangan korpus/juftliklarni yuklash (moses zip)."""
import json, os, requests, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = os.environ.get('TPC_ROOT', os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')))
T=set(json.load(open(f'{ROOT}/work/opus_turkic_langs.json')))
C=json.load(open(f'{ROOT}/work/opus_catalog.json'))
HUMAN={'TED2020','QED','NeuLab-TedTalks','wikimedia','GNOME','KDE4','Ubuntu','translatewiki','tldr-pages',
       'ELRC-wikipedia_health','WMT-News','News-Commentary','OpenSubtitles'}
MINED={'NLLB','WikiMatrix'}
BILING={'ChuBiCo','GoURMET','ELRC-5042-Kazakh_Legal_MT'}
sel=[]
for x in C:
    c,s,t=x['corpus'],x['source'],x['target']
    tt=(s in T) and (t in T)
    piv=((s in T) ^ (t in T)) and ({s,t}&{'en','ru'})
    size_mb=(x.get('size') or 0)/1024
    if c in HUMAN and (tt or (piv and size_mb<=300)): sel.append(x)
    elif c in MINED and tt: sel.append(x)
    elif c in BILING and (tt or piv) and size_mb<=300: sel.append(x)
json.dump(sel,open(f'{ROOT}/work/opus_selected.json','w'))
print(len(sel),'files', round(sum((x.get('size') or 0) for x in sel)/1024),'MB',flush=True)
def dl(x):
    d=f"{ROOT}/raw/opus/{x['corpus']}"; os.makedirs(d,exist_ok=True)
    p=f"{d}/{x['source']}-{x['target']}.zip"
    if os.path.exists(p) and os.path.getsize(p)>0: return 'skip'
    for _ in range(4):
        try:
            with requests.get(x['url'],stream=True,timeout=300) as r:
                r.raise_for_status()
                with open(p+'.part','wb') as f:
                    for ch in r.iter_content(1<<20): f.write(ch)
            os.replace(p+'.part',p); return 'ok'
        except Exception as e: err=str(e)[:100]
    return 'FAIL '+x['url']+' '+err
with ThreadPoolExecutor(6) as ex:
    res=list(ex.map(dl,sel))
import collections
print(collections.Counter(r.split()[0] for r in res)); [print(r) for r in res if r.startswith('FAIL')]
print('OPUSDONE')
