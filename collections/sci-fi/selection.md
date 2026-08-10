# Science fiction panel selection

Status: acquisition approved on 2026-08-08.

The reviewed panel contains 65 verified communities with approximately
9,923,043 archived submissions and 164,654,084 archived comments (174,577,127
records total in the 2026-07-30 catalogue snapshot). It is a broad,
cross-media ecosystem panel, stratified so that general genre discourse is not
analytically conflated with franchise fandom, games, or adjacent futures
communities.

## Strata

- **General discussion and criticism (7):** the main cross-media, literary,
  film, and television science-fiction forums.
- **Writing, worldbuilding, and publishing (5):** genre writing, speculative
  evolution, futurist art and technology, and the broad worldbuilding
  community.
- **Subgenres and movements (10):** cyberpunk, solarpunk, alternate history,
  dystopia, post-apocalypse, retrofuturism, space opera, steampunk, and time
  travel.
- **Art, collecting, and genre culture (5):** science-fiction art, imagined
  environments and creatures, models, and pulp culture.
- **Science, technology, space, and futures (2):** the deliberately narrow
  adjacent panel of `r/IsaacArthur` and `r/transhumanism`.
- **Major literary and screen universes (20):** one community for each
  substantial non-Star-Wars/Star-Trek universe in the candidate catalogue.
- **Anime (3) and games (7):** medium-specific franchise communities, retained
  as separate strata.
- **Star Wars (3) and Star Trek (3):** each ecosystem has a general fandom
  community plus two communities oriented toward lore, analysis, or the
  extended universe. The many series-, meme-, collecting-, and game-specific
  offshoots remain catalogue-only candidates.

## Exclusions

Only Arctic Shift-verified communities are eligible. Missing and restricted
communities are excluded even where their historical archive metadata is
non-zero. Broad communities such as `r/Fantasy`, `r/technology`, `r/space`,
`r/nasa`, `r/Astronomy`, `r/Futurology`, `r/artificial`, and `r/singularity`
are excluded because science-fiction discourse is not sufficiently central to
their population. Generic publishing, audio, comics, cosplay, and collecting
communities are likewise excluded; the already-held `r/comicbooks` and
`r/graphicnovels` remain inventory overlap rather than sci-fi targets.

Small verified communities are retained when they represent a distinct genre
or movement, so there is no blanket subscriber threshold. The panel is not
multilingual: the catalogue does not yet support a defensible international
stratum, and this limitation should be preserved in downstream reporting.

Acquisition runs smallest-first and loads into MongoDB `reddit` at
`mongodb://localhost:27019`. Each subreddit is fetched, decoded, loaded, and
inventoried before the queue advances.
