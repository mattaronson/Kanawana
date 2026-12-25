#!/usr/bin/env python3
"""Bring wiki/articles.json into line with rewritten or newly split articles.

Usage: register_articles.py <YYYY-MM-DD> <parent article_id> <wiki path> [...]
Updates title, facts, sources and links from each file; adds an entry (status draft)
for a file that has none. Only one process may run this at a time.
"""
import json
import os
import re
import sys

REG = 'wiki/articles.json'


def main():
    day, parent, paths = sys.argv[1], sys.argv[2], sys.argv[3:]
    raw = open(REG, encoding='utf-8').read()
    reg = json.loads(raw)
    by_id = {a['article_id']: a for a in reg['articles']}
    for path in paths:
        text = open(path, encoding='utf-8').read()
        aid = os.path.basename(path)[:-3]
        folder = os.path.relpath(os.path.dirname(path), 'wiki')
        step = {'status': 'draft', 'at': day + 'T00:00:00Z', 'by': 'auto', 'task': 'WRITE'}
        art = by_id.get(aid)
        if art is None:
            art = {'article_id': aid, 'title': '', 'wiki_folder': folder, 'status': 'draft', 'status_history': [],
                   'ralph_loops_completed': 1, 'kb_facts_used': [], 'sources_cited': [], 'open_questions': 0,
                   'cross_links': [], 'file_id': None, 'word_count': len(text.split()), 'tags': [folder.split('/')[0]],
                   'notes': 'Split from %s %s (project-docs/spinout-rule.md).' % (parent, day)}
            reg['articles'].append(art)
            by_id[aid] = art
        art['title'] = re.search(r'^# (.*)', text, re.M).group(1)
        art['status'] = re.search(r'\*Status: ([\w-]+)', text).group(1)
        if step not in art['status_history']:
            art['status_history'].append(dict(step, status=art['status']))
        art['kb_facts_used'] += [f for f in sorted(set(re.findall(r'\bf_\d{4,}\b', text))) if f not in art['kb_facts_used']]
        art['sources_cited'] = sorted(set(re.findall(r'\bsrc_\w+', text)))
        art['cross_links'] = sorted(set(re.findall(r'\[\[([^|\]\\]+)', text)))
    reg['article_count'] = len(reg['articles'])
    with open(REG, 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(reg, indent=2, ensure_ascii=False) + ('\n' if raw.endswith('\n') else ''))
    print('registered', len(paths))
    return 0


if __name__ == '__main__':
    sys.exit(main())
