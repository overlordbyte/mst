#!/usr/bin/env python3
"""File hand-written entries into the letter files at their place in the alphabet.

    python3 dictionary/ai/tools/merge.py PART.md PART_NUMBER [DECISIONS.tsv]

PART.md holds entries that were written by hand, in any order, each in the
three-line shape and separated by an empty line. This script does the filing
clerk's job only: it puts every entry into its letter file in alphabet order,
opens a letter file when the letter has none yet, and adds a row to done.tsv.
It does not write, fill or change the text of an entry.

DECISIONS.tsv (optional, no header) has the queue words of the part that got
no entry of their own:  stem <TAB> status <TAB> headword <TAB> note
with status form, variant, skip or later.

Nothing is written when an entry is malformed or already exists.
"""
import csv, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
AI = os.path.dirname(HERE)
ABC = 'abcçdeəfgğhxıijkqlmnñoöprsştuūüvyz'
RANK = {c: i for i, c in enumerate(ABC)}
HEADER = ('# {L}\n\nMST Dictionary, hand-written edition. '
          'How to read an entry: [`README.md`](README.md).')


def lower(s):
    return s.replace('I', 'ı').replace('İ', 'i').lower()


def upper(c):
    return {'ı': 'I', 'i': 'İ'}.get(c, c.upper())


def parse(entry):
    lines = entry.rstrip('\n').split('\n')
    m = re.match(r'\*\*([^*]+)\*\*(?: \((\d)\))?', lines[0])
    if not m:
        raise ValueError('no headword: ' + lines[0][:40])
    raw = m.group(1)
    head = lower(raw.rstrip('-'))
    if any(c not in RANK for c in head):
        raise ValueError(f'{raw}: letter outside the alphabet')
    if len(lines) != 3 or not lines[0].endswith('\\') or not lines[1].endswith('\\') \
            or not lines[2].startswith('*Reach:*'):
        raise ValueError(f'{raw}: entry is not three lines (head\\, forms\\, *Reach:*)')
    return raw, ([RANK[c] for c in head], raw.endswith('-'), int(m.group(2) or 0))


def blocks(text):
    return [b.strip('\n') for b in text.split('\n\n') if b.strip('\n').startswith('**')]


def main():
    part_file, part = sys.argv[1], sys.argv[2]
    new = [(parse(b), b) for b in blocks(open(part_file, encoding='utf-8').read())]
    files = {}
    for (raw, key), b in new:
        c = ABC[key[0][0]]
        files.setdefault(f'{RANK[c] + 1:02d}-{upper(c)}.md', []).append((key, raw, b))
    out = {}
    for name, items in files.items():
        path = os.path.join(AI, name)
        if os.path.exists(path):
            text = open(path, encoding='utf-8').read()
            header = text.split('\n\n**')[0].rstrip('\n')
            old = [(parse(b)[1], parse(b)[0], b) for b in blocks(text)]
        else:
            header, old = HEADER.format(L=name[3:-3]), []
        keys = {(tuple(k[0]), k[1], k[2]) for k, _, _ in old}
        for key, raw, b in items:
            t = (tuple(key[0]), key[1], key[2])
            if t in keys:
                sys.exit(f'{name}: {raw} is already there; nothing written')
            keys.add(t)
        merged = sorted(old + items, key=lambda x: x[0])
        out[path] = header + '\n\n' + '\n\n'.join(b for _, _, b in merged) + '\n'
    done_path = os.path.join(AI, 'done.tsv')
    have = {r['stem'] for r in csv.DictReader(open(done_path, encoding='utf-8'), delimiter='\t')}
    rows = []
    for (raw, key), _ in new:
        stem = lower(raw.rstrip('-'))
        if stem not in have:
            have.add(stem); rows.append([stem, 'entry', raw, part, ''])
    if len(sys.argv) > 3:
        for r in csv.reader(open(sys.argv[3], encoding='utf-8'), delimiter='\t'):
            if r and r[0] not in have:
                have.add(r[0]); rows.append([r[0], r[1], r[2], part, r[3] if len(r) > 3 else ''])
    for path, text in out.items():
        open(path, 'w', encoding='utf-8').write(text)
    with open(done_path, 'a', encoding='utf-8', newline='') as f:
        csv.writer(f, delimiter='\t').writerows(rows)
    print(f'{len(new)} entries filed into {len(out)} letter files; {len(rows)} rows added to done.tsv')


if __name__ == '__main__':
    main()
