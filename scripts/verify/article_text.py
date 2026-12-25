"""Read articles written with [^N] footnotes as the checks expect them.

Older articles cite with ^N markers, a numbered Sources list, and [f_NNNN] in the
prose. Cleaned articles use Markdown footnotes with the ids in an HTML comment
(scripts/wiki/number_footnotes.py). classic() rewrites the second form as the
first, line for line, so every check applies to both. Other text is unchanged.
"""
import re

ENTRY = re.compile(r'^\[\^(\d+)\]:[ \t]*(.*)$', re.M)
IDS = re.compile(r'<!--((?:\s*(?:f_\d+|src_\w+))+)\s*-->')
MARK = re.compile(r'((?:[.!?][")”’]*)?)((?:\[\^\d+\])+)')


def _ids(body):
    return [i for m in IDS.finditer(body) for i in m.group(1).split()]


def classic(text, inline_facts=False):
    entries = dict(ENTRY.findall(text))
    if not entries:
        return text

    def entry(m):
        body = IDS.sub(lambda c: ' '.join('[%s]' % i for i in c.group(1).split()), m.group(2))
        return '%s. %s' % (m.group(1), body)

    def mark(m):
        nums = re.findall(r'\d+', m.group(2))
        if not inline_facts:
            return m.group(1) + ' '.join('^' + n for n in nums)
        facts = [i for n in nums for i in _ids(entries.get(n, '')) if i.startswith('f_')]
        return (' [' + ', '.join(facts) + ']' if facts else '') + m.group(1)

    return MARK.sub(mark, ENTRY.sub(entry, text))
