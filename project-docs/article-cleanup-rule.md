# Article cleanup rule

*Trial agreed with the operator, 2026-12-24: founding-1894, modern-era, a-ross-seaman.*

An article is for a reader who knows nothing about how it was researched. Working notes go to
`project-docs/article-notes/<article_id>.md`. Nothing is thrown away.

## Stays in the article
- Every supported statement about the subject, with its quotations, figures, dates and citations
  (`[f_NNNN]`, `^label`, `[src_...]` in Sources), and images.
- Doubt that belongs to the subject: sources that disagree, a date nobody can fix, a name that may be
  two people. Say it once, plainly, in the text ("The 1953 report says 1893; the 1894-95 report says
  1894").
- A gap the reader needs to know about ("No record names the director between 1903 and 1910").
- Embargo markers and what they enclose, exactly as they are.

## Moves to the notes file
- Dated corrections, SUPERSEDED blocks, "this article previously said". The article states the
  corrected version; the notes file holds the history.
- "This project / wiki / knowledge base", operator decisions, queue and conflict ids (p_NNN, c_NNN),
  RALPH, cached files, OCR, who read what and when, how a search was run, access problems.
- Argument about why something is recorded, and commentary on the article itself.
- The whole Open Questions section, with its numbering, and Research Notes and Revision History.
- Process remarks in Sources entries. Keep author, title, date, page, archive, URL and `[src_...]`.

## Writing
- Plain, neutral encyclopedia prose. Shorter is fine; losing a fact is not. No em dashes in new
  sentences. Prefer paragraphs to lists. Bold only for a term at first mention, not for emphasis.
- Headings name the subject ("The 1900 season"), not the finding or the research.
- Join passages about the same thing, and put them in date order where that helps. Say a thing once.
- Add no new claim. Do not strengthen a hedge. If two passages in the article contradict each other
  and the text already says which is right, use that one. If it does not, state both and list the
  problem under "Needs a decision" in the notes file.
- Use they/them for a person whose pronouns the sources do not give; keep those a source does give.
- A fact citation goes before the full stop of the sentence it supports, and that sentence must share
  a name, year or number with the fact.
- Keep `*Status: ...*` and `*Last Updated: ...*`, and the Overview, Related Articles and Sources headings.

## Notes file
`# Research notes: <title>`, then only the sections needed: `## Open Questions` (copied unchanged),
`## Needs a decision`, `## Corrections and superseded readings`, `## Search and source notes`,
`## Revision history`. Move the old wording across largely as it was, with its ids.
