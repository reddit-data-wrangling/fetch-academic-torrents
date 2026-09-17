# Wikipedia panel selection

Status: acquisition approved on 2026-08-13.

The reviewed panel contains all 16 Arctic Shift-verified communities in the
current Wikipedia/Wikimedia candidate frame. The 2026-07-31 catalogue snapshot
records approximately 146,137 submissions and 1,351,984 comments (1,498,121
records total). It is a bounded ecosystem panel, not a comprehensive census of
all language editions or regional Wikimedia contributor communities.

## Strata

- General Wikipedia and Wikimedia discussion
- Article discovery and themed excerpts
- Wikimedia Commons, structured data, and sister projects
- MediaWiki software, offline access, bots, and preservation
- Vandalism, humour, and cultural response
- The Internet Archive as an explicitly separate comparison community

## Exclusions and limitations

The restricted `r/opendata`, `r/Wikidata`, and `r/wikipedians` candidates are
excluded because acquisition targets must be verified and accessible. Very
small verified sister-project communities remain selected because they provide
distinct historical records. The current frame is primarily English-language;
it does not support claims about multilingual or regional representation.

The existing `r/wikipedia` raw and MongoDB holding counts as prior acquisition
evidence and prevents redundant work, but did not determine the broader panel.
Acquisition runs smallest-first and loads into MongoDB `reddit` at
`mongodb://localhost:27017`.
