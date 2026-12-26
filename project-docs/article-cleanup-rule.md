# Article cleanup rule

*Trial agreed with the operator, 2026-12-24: founding-1894, modern-era, a-ross-seaman. Rollout to the whole wiki
approved 2026-12-25. Those nine articles are the models.*

An article is for a reader who knows nothing about how it was researched. Working notes go to
`project-docs/article-notes/<article_id>.md`. Nothing is thrown away.

**Style set by the operator, 2026-12-24 and 25** (this overrides anything below that disagrees):

- **200 to 2,500 words.** When an article covers several subjects, split it, and leave a short summary
  with a link where the subject was. Follow `project-docs/spinout-rule.md`.
- **Tell the story**, warmly and plainly, for former campers. Keep the telling details and good quotations.
  Move meeting counts, committee rosters and minor figures to the notes file. Invent nothing for colour.
- **Numbered footnotes.** Write `[^label]` in the text and `[^label]: Citation. <!-- f_1234 src_name -->`
  under Sources, then run `python3 scripts/wiki/number_footnotes.py <path>`. Readers see a plain
  citation; the ids in the comment are what the checks read. A footnote with a fact id still has to
  follow a sentence that shares a name, year or number with the fact.
- **Doubt goes in a footnote** unless it matters to the story.
- **Pictures.** When the text mentions something we hold a picture of (people, ribbons, plaques, maps),
  put it beside the text. Now and then show a page of a report or letter. Look at each picture first,
  check its date and rights in `assets/images/credits.json`, and check any names against embargoed facts. People may be named, living or not, for what they
  contributed to camp; private information about them may not (CLAUDE.md, Phase 2 section 7).
- **Keep the longer text.** Run `python3 scripts/wiki/keep_longer_text.py <path>` first. Check at the end with `scripts/wiki/cleanup_compare.py <path> <ref> <split-off articles>`.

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

**Wording: "plaque", never "board".** The painted or engraved pieces that carry names at camp are plaques (operator directive, 2026-12-25). "Board" is only for committees, school boards, diving boards and the like.
