#!/usr/bin/env python3
"""Copy an article, as committed, into its notes file before it is shortened.

Usage: keep_longer_text.py <wiki path> [git ref, default HEAD]
Appends "## Longer version" to project-docs/article-notes/<article_id>.md. Embargoed
blocks are left out and named, since they stay in the wiki. Does nothing if the
section is already there.
"""
import os
import re
import subprocess
import sys


def main():
    path = sys.argv[1]
    ref = sys.argv[2] if len(sys.argv) > 2 else 'HEAD'
    old = subprocess.run(['git', 'show', '%s:%s' % (ref, path)], capture_output=True, text=True, check=True).stdout
    aid = os.path.basename(path)[:-3]
    title = re.search(r'^# (.*)', old, re.M).group(1)
    notes = 'project-docs/article-notes/%s.md' % aid
    text = open(notes, encoding='utf-8').read() if os.path.exists(notes) else '# Research notes: %s\n' % title
    if '## Longer version' in text:
        print('already kept:', notes)
        return 0
    old = re.sub(r'<!--\s*embargo:(r_\d+)\s*-->.*?<!--\s*/embargo:\1\s*-->',
                 lambda m: '[Embargoed passage, register %s: see the wiki.]' % m.group(1), old, flags=re.S)
    old = re.sub(r'^# .*\n', '', old, count=1)
    old = re.sub(r'(?m)^(#+) ', lambda m: '#' * min(6, len(m.group(1)) + 2) + ' ', old)
    text = text.rstrip() + '\n\n## Longer version\n\nThe article as it stood before it was shortened, with every detail and citation.\n\n' + old.strip() + '\n'
    with open(notes, 'w', encoding='utf-8') as fh:
        fh.write(text)
    print('kept in', notes)
    return 0


if __name__ == '__main__':
    sys.exit(main())
