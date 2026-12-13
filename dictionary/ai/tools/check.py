#!/usr/bin/env python3
"""Check the hand-written dictionary. Reads only; changes nothing.

    python3 dictionary/ai/tools/check.py

Checks, for every letter file NN-X.md:
  - the headword uses only the 34 letters and begins with the letter of its file;
  - the entries stand in alphabet order (noun before verb, numbered homonyms in order);
  - every entry has three lines and the third begins with *Reach:*;
  - every arrow (→ word) points to an entry, or is counted as "still to write";
  - every row of done.tsv with status `entry` has its headword in the files.
Prints the number of entries per letter (for the table in README.md).
Exit code 1 when a check fails.
"""
import csv, glob, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
AI = os.path.dirname(HERE)
ABC = 'abcçdeəfgğhxıijkqlmnñoöprsştuūüvyz'
RANK = {c: i for i, c in enumerate(ABC)}
UPPER = {'ı': 'I', 'i': 'İ'}


def lower(s):
    return s.replace('I', 'ı').replace('İ', 'i').lower()


def key(head, verb, num):
    return ([RANK[c] for c in head], verb, num)


def main():
    bad = 0
    heads = {}          # headword (with hyphen for verbs) -> file
    refs = []
    counts = {}
    for path in sorted(glob.glob(os.path.join(AI, '[0-9][0-9]-*.md'))):
        name = os.path.basename(path)
        idx, letter = int(name[:2]), lower(name[3:-3])
        if ABC[idx - 1] != letter:
            print(f'{name}: number and letter do not match'); bad += 1
        text = open(path, encoding='utf-8').read()
        entries = [e for e in text.split('\n\n') if e.startswith('**')]
        counts[name] = len(entries)
        prev = None
        for e in entries:
            lines = e.rstrip('\n').split('\n')
            m = re.match(r'\*\*([^*]+)\*\*(?: \((\d)\))?', lines[0])
            raw = m.group(1)
            head, verb, num = lower(raw.rstrip('-')), raw.endswith('-'), int(m.group(2) or 0)
            if any(c not in RANK for c in head):
                print(f'{name}: {raw}: letter outside the alphabet'); bad += 1; continue
            if head[0] != letter:
                print(f'{name}: {raw}: wrong file'); bad += 1
            k = key(head, verb, num)
            if prev is not None and prev >= k:
                print(f'{name}: {raw}: out of order'); bad += 1
            prev = k
            if len(lines) != 3 or not lines[0].endswith('\\') or not lines[1].endswith('\\') \
                    or not lines[2].startswith('*Reach:*'):
                print(f'{name}: {raw}: entry is not three lines (head\\, forms\\, *Reach:*)'); bad += 1
            heads[lower(raw)] = name
            refs += [(name, raw, r) for r in re.findall(r'→ ([A-Za-zÇĞİÖŞÜçəğxıñöşūü]+-?)', e)]
    plain = {h.rstrip('-') for h in heads}
    missing = sorted({lower(r) for _, _, r in refs if lower(r) not in heads and lower(r).rstrip('-') not in plain})
    done_path = os.path.join(AI, 'done.tsv')
    status = {}
    if os.path.exists(done_path):
        for row in csv.DictReader(open(done_path, encoding='utf-8'), delimiter='\t'):
            status[row['status']] = status.get(row['status'], 0) + 1
            if row['status'] in ('entry', 'form', 'variant'):
                for h in row['headword'].split(','):
                    h = lower(h.strip())
                    if h and h not in heads and h.rstrip('-') not in plain:
                        print(f"done.tsv: {row['stem']}: headword {h} is not in the files"); bad += 1
    for name, n in counts.items():
        print(f'{name[:-3]:<8}{n:>6}')
    print(f"{'total':<8}{sum(counts.values()):>6}")
    print('done.tsv:', status)
    print(f'arrows to entries still to write ({len(missing)}):', ' '.join(missing))
    print('FAILED' if bad else 'OK')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
