#!/usr/bin/env python3
"""OPUS katalogi: turkiy til kodlari va ular qatnashgan barcha korpus/juftliklar (dl_opus.py dan oldin)."""
import requests, json, re, os
from concurrent.futures import ThreadPoolExecutor
ROOT = os.environ.get('TPC_ROOT', os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))); os.makedirs(f'{ROOT}/work', exist_ok=True)
langs = requests.get('https://opus.nlpl.eu/opusapi/?languages=True', timeout=60).json()['languages']
base = {'tr','az','azb','uz','uzn','uzs','kk','ky','tk','tt','ba','ug','crh','cv','sah','kaa','tyv','gag','krc','kum','nog','alt','kjh','ota','dlg','cjs','sty','slr','kdr','atv','kim','otk','qxq','klj','bgx','uum','jct','chg','chv'}
T = sorted(l for l in langs if re.split(r'[_@\-]', l)[0] in base)
json.dump(T, open(f'{ROOT}/work/opus_turkic_langs.json', 'w'))
def q(l):
    for _ in range(3):
        try: return requests.get('https://opus.nlpl.eu/opusapi/', params={'source': l, 'preprocessing': 'moses', 'version': 'latest'}, timeout=120).json().get('corpora', [])
        except Exception: pass
    return []
allc = {}
with ThreadPoolExecutor(8) as ex:
    for c in ex.map(q, T):
        for x in c:
            if x.get('target'): allc[(x['corpus'], x['source'], x['target'])] = x
json.dump(list(allc.values()), open(f'{ROOT}/work/opus_catalog.json', 'w'))
print(len(T), 'til kodi;', len(allc), 'korpus-juftlik')
