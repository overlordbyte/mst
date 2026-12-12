#!/usr/bin/env python3
"""Translate text to MST with the student model.

  python translate.py --model DIR "Kitob — bilim bulog'i"
  python translate.py --model DIR                 (interactive: type a sentence, press Enter)

DIR is the folder that holds mst_student.pt and config.json. Needs only PyTorch; runs on a CPU."""
import argparse, os, sys, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import load, translate_text
for s in (sys.stdout, sys.stdin):
    try: s.reconfigure(encoding='utf-8')
    except Exception: pass
ap = argparse.ArgumentParser(); ap.add_argument('--model', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'v0')); ap.add_argument('text', nargs='*'); a = ap.parse_args()
dev = 'cuda' if torch.cuda.is_available() else 'cpu'; m, stoi, itos = load(a.model, dev)
def run(lines):
    for l in lines: print(translate_text(m, l, stoi, itos, dev), flush=True)
if a.text: run([' '.join(a.text)])
else:
    print('MST translator. Type a sentence in any Turkic language and press Enter (empty line to quit).', flush=True)
    for line in sys.stdin:
        line = line.strip()
        if not line: break
        run([line])
