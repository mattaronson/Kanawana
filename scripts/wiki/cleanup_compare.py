#!/usr/bin/env python3
"""Compare a cleaned article with an earlier git version of itself.

Usage: cleanup_compare.py <wiki path> [git ref, default HEAD] [other article split from it ...]
Lists what has left the article: ids and links that are in neither the article nor its notes file
(must be empty), and quotations, years and figures that left the article (each to be read by a person).
Also lists working-note phrases still in the article.
"""
import os
import re
import subprocess
import sys

NOISE = re.compile(r"this (?:article|project|wiki)\b|knowledge base|\bKB\b|\boperator\b|\bRALPH\b|\b[pc]_\d{3}\b"
                   r"|SUPERSEDED|\bOCR\b|\bcached\b|sources/cache|20\d\d-\d\d-\d\d", re.I)


def ids(t):
    return set(re.findall(r'\bf_\d{4}\b|\bsrc_\w+|\[\[[^\]|]+|\]\([^)]+\.(?:jpe?g|png)\)|https?://[^\s)>\]]+', t))


def norm(t):
    t = re.sub(r'(?m)^>\s?', '', t).replace('*', '')
    return re.sub(r'\s+', ' ', t)


def main():
    path = sys.argv[1]
    ref = sys.argv[2] if len(sys.argv) > 2 else 'HEAD'
    old = subprocess.run(['git', 'show', '%s:%s' % (ref, path)], capture_output=True, text=True, check=True).stdout
    new = '\n'.join(open(p, encoding='utf-8').read() for p in [path] + sys.argv[3:])
    notes_path = 'project-docs/article-notes/' + os.path.basename(path)
    notes = open(notes_path, encoding='utf-8').read() if os.path.exists(notes_path) else ''
    lost = sorted(ids(old) - ids(new) - ids(notes))
    print('words: %d -> %d, notes %d' % (len(old.split()), len(new.split()), len(notes.split())))
    print('LOST ids and links (must be none):', lost or 'none')
    o, n, k = norm(old), norm(new), norm(notes)
    for label, pat in (('quotations', r'"([^"]{12,})"'), ('years and figures', r'\$?\b\d[\d,.]*\d\b')):
        gone = [x for x in dict.fromkeys(re.findall(pat, o)) if x not in n]
        print('\n%s no longer in the article: %d (* = not in the notes either)' % (label, len(gone)))
        for x in gone:
            print('  %s %s' % (' ' if x in k else '*', x[:160]))
    print('\nworking-note phrases still in the article:')
    body = re.sub(r'(?m)^\*Last Updated.*$', '', new)
    for i, line in enumerate(body.split('\n'), 1):
        for m in NOISE.finditer(line):
            print('  %d: %s' % (i, line[max(0, m.start() - 50):m.end() + 50]))
    return 1 if lost else 0


if __name__ == '__main__':
    sys.exit(main())
