#!/usr/bin/env python3
"""Number an article's footnotes in reading order.

Usage: number_footnotes.py <wiki path> [...]

Write markers as [^any-label] and, under ## Sources, one line each:
    [^any-label]: Reader-facing citation or note. <!-- f_1234 src_some_source -->
This renames them 1, 2, 3 in order of first use, sorts the entries, and sets the
Sources count in the header. The comment holds the knowledge-base ids: readers do
not see it, the checks do. Exits 1 on a marker with no entry or an unused entry.
"""
import re
import sys

ENTRY = re.compile(r'^\[\^([\w-]+)\]:[ \t]*(.*)$', re.M)


def number(text):
    head, sep, tail = text.partition('\n## Sources\n')
    if not sep:
        return text, ['no ## Sources heading']
    entries = {}
    problems = []
    for label, body in ENTRY.findall(tail):
        if label in entries:
            problems.append('two entries for [^%s]' % label)
        entries[label] = body
    order = list(dict.fromkeys(re.findall(r'\[\^([\w-]+)\]', head)))
    problems += ['no entry for [^%s]' % x for x in order if x not in entries]
    problems += ['entry [^%s] is never used' % x for x in entries if x not in order]
    if problems:
        return text, problems
    num = {label: i for i, label in enumerate(order, 1)}
    head = re.sub(r'\[\^([\w-]+)\]', lambda m: '[^%d]' % num[m.group(1)], head)
    head = re.sub(r'(?m)^(\*Status:[^|\n]*\| Sources: )[^*\n]*\*', lambda m: '%s%d*' % (m.group(1), len(order)), head)
    rest = ENTRY.sub('', tail).strip()
    lines = '\n'.join('[^%d]: %s' % (num[x], entries[x]) for x in order)
    return head + sep + '\n' + (rest + '\n\n' if rest else '') + lines + '\n', []


def main():
    bad = 0
    for path in sys.argv[1:]:
        with open(path, encoding='utf-8') as fh:
            text = fh.read()
        new, problems = number(text)
        for p in problems:
            print('%s: %s' % (path, p))
        bad += len(problems)
        if not problems and new != text:
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(new)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
