#!/usr/bin/env python3
"""Regression check for the translator: runs the inputs of an audit file through a model and shows what changed.

  python translator/eval/audit.py                                   student v0 against audit_2026-12-13.json
  python translator/eval/audit.py --model translator/student/v1     a newer model against the same inputs
  python translator/eval/audit.py --write new_audit.json            store the new outputs as the next reference

The stored outputs came from the 8-bit model in the browser; this script runs the full-precision model, so a few lines differ even for
the same version. Read the differences: an audit file is a list of observed outputs, not of correct answers."""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'student'))
from model import load, translate_text
ap = argparse.ArgumentParser(); ap.add_argument('--model', default=os.path.join(HERE, '..', 'student', 'v0')); ap.add_argument('--cases', default=os.path.join(HERE, 'audit_2026-12-13.json')); ap.add_argument('--write'); a = ap.parse_args()
for s in (sys.stdout,):
    try: s.reconfigure(encoding='utf-8')
    except Exception: pass
d = json.load(open(a.cases, encoding='utf-8')); m, stoi, itos = load(a.model); same = 0
for c in d['cases']:
    o = translate_text(m, c['src'], stoi, itos); same += (o == c['out'])
    if o != c['out']: print(f"[{c['cat']} {c['lang']}] {c['src']}\n   was: {c['out']}\n   now: {o}")
    c['out'] = o
print(f"unchanged: {same} of {len(d['cases'])}")
if a.write: json.dump(d, open(a.write, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
