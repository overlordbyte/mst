#!/usr/bin/env python3
"""Rebuild the working directory that the dictionary and translator scripts expect, using only files of this repository.

  python3 translator/setup_workdir.py work
  TPC_ROOT=work python3 translator/teacher/teacher.py        # prints convergence (T3)

The scripts read their inputs from $TPC_ROOT. This script creates that folder and links (or copies, where links
are not allowed) the repository files into the places the scripts look for them:

  work/public_out/parquet        -> datasets/turkic-parallel-collection/data      (sentences/, words/)
  work/mst_out/gold_entries.parquet, gold_pairs.parquet  <- translator/data/gold/  (voted lexicon with evidence)
  work/mst_out/lookup_ref        -> dictionary/v0.1/lookup                         (word -> MST for 7.77 million forms)
  work/mst_out/tagger.pt         <- dictionary/v0.1/MST_tagger_v0.1.pt             (neural normaliser)
  work/teacher/an                -> translator/data/an                             (morphological analyses)
  work/teacher/words             -> translator/data/words                          (teacher output per word form)

Because these are links, a script that rewrites its output (build_words.py) updates the repository files in place.
Tiers D and F of the collection are not in the repository; put their Parquet files into
datasets/turkic-parallel-collection/data/sentences/ if you have them (see docs/HANDBOOK.md)."""
import os, shutil, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); W = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'work')
def link(src, dst):
    src = os.path.join(REPO, src); dst = os.path.join(W, dst); os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.lexists(dst): return
    try: os.symlink(src, dst, target_is_directory=os.path.isdir(src))
    except OSError: (shutil.copytree if os.path.isdir(src) else shutil.copy)(src, dst)
link('datasets/turkic-parallel-collection/data', 'public_out/parquet')
link('translator/data/gold/gold_entries.parquet', 'mst_out/gold_entries.parquet'); link('translator/data/gold/gold_pairs.parquet', 'mst_out/gold_pairs.parquet')
link('dictionary/v0.1/lookup', 'mst_out/lookup_ref'); link('dictionary/v0.1/MST_tagger_v0.1.pt', 'mst_out/tagger.pt')
link('translator/data/an', 'teacher/an'); link('translator/data/words', 'teacher/words')
print('working directory ready:', W, '\nrun scripts with  TPC_ROOT=' + W)
