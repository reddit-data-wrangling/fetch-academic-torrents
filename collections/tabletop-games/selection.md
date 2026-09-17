# Tabletop games panel selection

Status: acquisition approved on 2026-08-13.

The reviewed panel contains all 60 Arctic Shift-verified communities in the
supplied tabletop taxonomy, with approximately 8,331,671 archived submissions
and 132,975,799 archived comments (141,307,470 records total in the 2026-07-30
catalogue snapshot). This is a broad ecosystem census within the supplied
candidate boundary rather than a size-weighted sample.

## Strata

- General tabletop discussion, discovery, reviews, and solo play
- Design, publishing, crowdfunding, and print-and-play
- General tabletop RPGs and RPG design
- Dungeons & Dragons editions, play, and creation
- Pathfinder and other RPG systems
- Miniatures, terrain, and wargames
- Individual board games
- Collectible card games
- Classic and abstract games
- Digital tabletop adaptations

## Exclusions

Only verified communities are eligible. The missing `r/boardgamegeek`,
`r/boardgamephotos`, and `r/dnd4e` candidates and the restricted `r/BGA` and
`r/boardgamerecommender` candidates are excluded. The verified replacement
`r/4eDnD` represents fourth-edition D&D. Small communities remain eligible
when they represent a distinct system or tradition, so there is no blanket
subscriber or archive-volume threshold.

The broad `r/gamedesign` and `r/kickstarter` communities are retained as
creator and publishing comparators, while individual systems and games remain
separate strata so they can be weighted independently in downstream analysis.

Acquisition runs smallest-first, retains raw captures in `data/raw/`, and
loads into MongoDB `reddit` at `mongodb://localhost:27019`.
