#!/usr/bin/env python3
"""Kichik va o'rta manbalarni yuklash (HF, eBible, Qur'on, UDHR, CLDR, lexibank, SMOL, X-WMT ...)."""
import os, json, re, requests, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor
R = os.environ.get('TPC_ROOT', os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))) + '/raw'
jobs=[]  # (url, path)
def hf(repo,f,sub=None): 
    jobs.append((f"https://huggingface.co/datasets/{repo}/resolve/main/{urllib.parse.quote(f)}", f"{R}/hf/{repo.replace('/','__')}/{f.replace('/','__')}"))
def hf_all(repo, pat=r'\.(parquet|csv|tsv|jsonl|zip|json\.gz|json|kz|uz)$'):
    try:
        d=requests.get(f'https://huggingface.co/api/datasets/{repo}',timeout=40).json()
        for x in d.get('siblings',[]):
            if re.search(pat,x['rfilename']): hf(repo,x['rfilename'])
    except Exception as e: print('LISTFAIL',repo,e)
for r in ['AigizK/bashkir-russian-parallel-corpora','AigizK/tatar-russian-parallel-corpora','alexantonov/chuvash_russian_parallel','alexantonov/chuvash_english_parallel',
          'adeshkin/khakas-russian-parallel-corpus','Agisight/tyv-rus-200k','wmt/yakut','averoo/sakha-russian-parallel-corpora-all','lab-ii/yakut-translate',
          'TSjB/qarachay-malqar_russian_parallel_corpora','mmkan/Turkmen-Academic-Parallel-Corpus-800K','bekan/english_karakalpak_parallel_corpus_v10',
          'Sanatbek/uzbek-kazakh-parallel-corpora','averoo/low_resource_parallel_corpora','averoo/sumi','tahrirchi/lutfiy','failed09/bashkir-multilingual-phrasebooks',
          'alexantonov/smolsent_chuvash','alexantonov/smoldoc_chuvash','Agisight/google-smol-en-ru','QIRIM/crhwiki-interwiki-titles','adeshkin/khakas-russian-dict',
          'TSjB/dictionary_krc_rus','Agisight/tyvan-russian-parallel-50k','Lil-Graver/small-altai-corpus-plus','adeshkin/russian-khakas-base-phrases',
          'Anadilorg/Anadil_Uzbek_Wordlist','Anadilorg/Anadil_Uyghur_Wordlist','Anadilorg/Anadil_Ottoman_Wordlist','Anadilorg/Anadil_Turkmen_Wordlist','Anadilorg/Anadil_Azerbaijani_Wordlist',
          'Anadilorg/Anadil_Kazakh_Wordlist','Anadilorg/Anadil_Old_Turkic_Wordlist','Anadilorg/Anadil_Sakha_Wordlist','Anadilorg/Anadil_Kyrgyz_Wordlist','Anadilorg/Anadil_Tatar_Wordlist',
          'Anadilorg/Anadil_Bashkir_Wordlist','Anadilorg/Anadil_Gagauz_Wordlist','Anadilorg/Anadil_Karaim_Wordlist','Hajorda/turkic-idioms','Tolih/Gagauz.dili','mteb/turkic']:
    hf_all(r)
for f in ['gatitos/en_ba.jsonl','gatitos/en_crh-Latn.jsonl','gatitos/en_crh.jsonl','gatitos/en_cv.jsonl','gatitos/en_kaa.jsonl','gatitos/en_sah.jsonl','gatitos/en_tyv.jsonl',
          'smoldoc/en_tyv.jsonl','smoldoc/ru_kjh.jsonl','smolsent/en_tyv.jsonl','smolsent/ru_kjh.jsonl']: hf('google/smol',f)
for l in ['azj_Latn','kaz_Cyrl','kir_Cyrl','tur_Latn','uzn_Latn','eng_Latn','rus_Cyrl']: hf('facebook/belebele',f'data/{l}.jsonl')
for sp in ['train','validation','test']:
    for l in ['az','tr','en','ru']: hf('mteb/amazon_massive_intent',f'{sp}/{l}.json.gz')
for l in ['crh_Latn','kir_Cyrl','eng_Latn']: hf('openlanguagedata/oldi_seed',f'seed/{l}.jsonl')
# Qur'on (fawazahmed0/quran-api): nashr havolalari editions.json dan olinadi
QE=['aze_alikhanmusayev','aze_vasimmammadaliy','kaz_khalifahaltai','kaz_khalifahaltaich','kir_shamsaldinhakim','tat_yakubibnnugman','tur_diyanetisleri','tur_diyanetvakfi','tur_suatyildirim',
    'uig_muhammadsaleh','uzb_muhammadsodikmu','uzb_alauddinmansour','eng_ummmuhammad','eng_mustafakhattaba','eng_abdelhaleem','rus_elmirkuliev','rus_abuadel','rus_ministryofawqaf']
_ed=requests.get('https://cdn.jsdelivr.net/gh/fawazahmed0/quran-api@1/editions.json',timeout=60).json()
for e in QE:
    if e in _ed: jobs.append((_ed[e].get('linkmin') or _ed[e]['link'], f'{R}/quran/{e}.json'))
for k in ['turkish_rwwad','uzbek_rwwad','uzbek_mansour','kyrgyz_hakimov','uyghur_saleh','azeri_musayev']:
    for s in range(1,115): jobs.append((f'https://quranenc.com/api/v1/translation/sura/{k}/{s}', f'{R}/quranenc/{k}/{s}.json'))
# eBible VPL
for t in ['azb','turobt','turytc','uigara','uigcyr','uiglat','uigpin','engwebp','russyn']:
    jobs.append((f'https://ebible.org/Scriptures/{t}_vpl.zip', f'{R}/ebible/{t}_vpl.zip'))
# X-WMT, UDHR index, lexibank, CLDR
jobs.append(('https://raw.githubusercontent.com/turkic-interlingua/til-mt/6ac179350448895a63cc06fcfd1135882c8cc49b/xwmt/test.zip', f'{R}/xwmt/test.zip'))
jobs.append(('https://raw.githubusercontent.com/unicode-org/udhr/main/data/udhr/index.xml', f'{R}/udhr/index.xml'))
for repo in ['savelyevturkic','northeuralex']:
    for f in ['forms.csv','languages.csv','parameters.csv','cognates.csv']:
        jobs.append((f'https://raw.githubusercontent.com/lexibank/{repo}/master/cldf/{f}', f'{R}/lexibank/{repo}/{f}'))
CL=['en','ru','tr','az','az-Cyrl','az-Arab','uz','uz-Cyrl','uz-Arab','kk','kk-Arab','kk-Latn','ky','tk','tt','ba','ug','cv','sah','kaa','kaa-Cyrl','crh','tyv','gag','kum','nog','alt','kjh','krc','shn']
for l in CL:
    for pk,fn in [('cldr-localenames-full','territories.json'),('cldr-localenames-full','languages.json'),('cldr-dates-full','ca-gregorian.json'),('cldr-dates-full','dateFields.json'),('cldr-units-full','units.json'),('cldr-numbers-full','currencies.json')]:
        jobs.append((f'https://raw.githubusercontent.com/unicode-org/cldr-json/main/cldr-json/{pk}/main/{l}/{fn}', f'{R}/cldr/{l}/{fn}'))
def dl(j):
    u,p=j
    if os.path.exists(p) and os.path.getsize(p)>0: return 'skip'
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for _ in range(3):
        try:
            with requests.get(u,stream=True,timeout=180) as r:
                if r.status_code==404: return '404 '+u
                r.raise_for_status()
                with open(p+'.part','wb') as f:
                    for ch in r.iter_content(1<<20): f.write(ch)
            os.replace(p+'.part',p); return 'ok'
        except Exception as e: err=str(e)[:80]
    return 'FAIL '+u+' '+err
print(len(jobs),'jobs',flush=True)
with ThreadPoolExecutor(10) as ex: res=list(ex.map(dl,jobs))
import collections
print(collections.Counter(r.split()[0] for r in res))
for r in res:
    if r.startswith(('FAIL',)) or (r.startswith('404') and 'cldr' not in r): print(r)
print('SMALLDONE')
