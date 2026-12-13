#!/usr/bin/env python3
"""Show the next words of the work queue that have no decision yet.

    python3 dictionary/ai/tools/next.py [N]        # default 150

Reads queue.tsv (all words, most used first) and done.tsv (what has been
decided so far). Prints the first N queue rows that are not in done.tsv.
This script only lists words. It writes nothing and it does not write entries.
"""
import csv, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
AI = os.path.dirname(HERE)


def read_done():
    done = {}
    with open(os.path.join(AI, 'done.tsv'), encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            done[row['stem']] = row
    return done


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 150
    done = read_done()
    shown = total = pending = 0
    with open(os.path.join(AI, 'queue.tsv'), encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            total += 1
            if row['stem'] in done:
                continue
            pending += 1
            if shown < n:
                shown += 1
                print(f"{row['rank']:>6}  {row['stem']:<16} {row['per_million']:>9}  n{row['n9']}  "
                      f"{row['pos'][:6]:<6} {row['gloss'][:28]:<28} {row['most_frequent_forms'][:110]}")
    print(f"\n{total - pending} of {total} queue words decided, {pending} to go.")


if __name__ == '__main__':
    main()
