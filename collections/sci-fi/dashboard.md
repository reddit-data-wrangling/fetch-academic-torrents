# Science fiction subreddit collection dashboard

_Refreshed 2026-08-10 12:29 UTC from MongoDB, the sci-fi catalogue, `targets.txt`, and `data/raw/`._

> Open with **Markdown: Open Preview** (`Ctrl+Shift+V` / `Cmd+Shift+V`). The tmux worker refreshes this file after every successful load.

## Status

| Panel | Complete | Active capture/load | Partial raw | Remaining | Expected records | Raw data | Workflow |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 65 | 49 | 0 | 0 | 16 | 174,577,127 | 2.9 GiB | `active` |

**MongoDB completion:** `██████████████████░░░░░░` 75%

- tmux session: `reddit_scifi_collection`
- runtime log: `data/logs/scifi-collection.log`
- destination: MongoDB `localhost:27019`, database `reddit`
- queue policy: one worker, smallest expected capture first
- completion gate: both MongoDB collections plus 130 decodable raw files

## Next in queue

| # | Subreddit | Stratum | Status | Expected records | Existing raw |
| ---: | --- | --- | --- | ---: | ---: |
| 1 | `r/westworld` | Major literary and screen universes | ⚪ Pending | 1,801,100 | 0/2 files |
| 2 | `r/Stargate` | Major literary and screen universes | ⚪ Pending | 2,159,535 | 0/2 files |
| 3 | `r/AskScienceFiction` | General discussion and criticism | ⚪ Pending | 3,356,255 | 0/2 files |
| 4 | `r/scifi` | General discussion and criticism | ⚪ Pending | 3,984,602 | 0/2 files |
| 5 | `r/Gundam` | Science-fiction anime | ⚪ Pending | 4,237,557 | 0/2 files |
| 6 | `r/doctorwho` | Major literary and screen universes | ⚪ Pending | 5,087,363 | 0/2 files |
| 7 | `r/Stellaris` | Science-fiction games | ⚪ Pending | 5,422,488 | 0/2 files |
| 8 | `r/worldbuilding` | Writing, worldbuilding, and publishing | ⚪ Pending | 6,043,213 | 0/2 files |
| 9 | `r/RimWorld` | Science-fiction games | ⚪ Pending | 6,781,814 | 0/2 files |
| 10 | `r/masseffect` | Science-fiction games | ⚪ Pending | 7,314,585 | 0/2 files |
| 11 | `r/startrek` | Star Trek ecosystem | ⚪ Pending | 7,616,164 | 0/2 files |
| 12 | `r/EliteDangerous` | Science-fiction games | ⚪ Pending | 9,092,907 | 0/2 files |
| 13 | `r/NoMansSkyTheGame` | Science-fiction games | ⚪ Pending | 11,631,414 | 0/2 files |
| 14 | `r/halo` | Science-fiction games | ⚪ Pending | 13,803,721 | 0/2 files |
| 15 | `r/StarWars` | Star Wars ecosystem | ⚪ Pending | 21,406,425 | 0/2 files |

## Progress by stratum

| Stratum | Complete | Tracked | Progress | Expected records | Raw data |
| --- | ---: | ---: | --- | ---: | ---: |
| Art, collecting, and genre culture | 5 | 5 | `██████████` 100% | 200,647 | 35 MiB |
| General discussion and criticism | 5 | 7 | `███████░░░` 71% | 9,351,010 | 288 MiB |
| Major literary and screen universes | 17 | 20 | `████████░░` 85% | 15,941,772 | 902 MiB |
| Science, technology, space, and futures | 2 | 2 | `██████████` 100% | 604,790 | 113 MiB |
| Science-fiction anime | 2 | 3 | `███████░░░` 67% | 6,180,386 | 259 MiB |
| Science-fiction games | 0 | 7 | `░░░░░░░░░░` 0% | 98,399,621 | 0 B |
| Star Trek ecosystem | 2 | 3 | `███████░░░` 67% | 8,834,054 | 221 MiB |
| Star Wars ecosystem | 2 | 3 | `███████░░░` 67% | 23,595,214 | 338 MiB |
| Subgenres and movements | 10 | 10 | `██████████` 100% | 4,356,526 | 628 MiB |
| Writing, worldbuilding, and publishing | 4 | 5 | `████████░░` 80% | 7,113,107 | 199 MiB |

## Selection boundary

The acquisition panel contains 65 reviewed communities; 99 catalogue candidates are outside it.

| Excluded catalogue status | Communities |
| --- | ---: |
| missing | 14 |
| restricted | 9 |
| verified | 76 |

The cross-media strata are separate analytical populations. Generic science and technology communities and most granular franchise offshoots remain outside the acquisition panel.

## All panel communities

Expand a stratum below. Use VS Code search to jump directly to a subreddit.

<details>
<summary><strong>Art, collecting, and genre culture</strong> — 5/5 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/SciFiArt` | 🟢 Complete | 25,837 | 2/2 | 7 MiB |
| `r/ImaginaryStarscapes` | 🟢 Complete | 21,784 | 2/2 | 4 MiB |
| `r/ImaginaryLeviathans` | 🟢 Complete | 98,298 | 2/2 | 12 MiB |
| `r/SciFiModels` | 🟢 Complete | 42,136 | 2/2 | 10 MiB |
| `r/pulp` | 🟢 Complete | 12,592 | 2/2 | 3 MiB |

</details>

<details>
<summary><strong>General discussion and criticism</strong> — 5/7 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/AskScienceFiction` | ⚪ Pending | 3,356,255 | 0/2 | — |
| `r/printSF` | 🟢 Complete | 1,248,629 | 2/2 | 171 MiB |
| `r/sciencefiction` | 🟢 Complete | 713,226 | 2/2 | 109 MiB |
| `r/ScienceFictionBooks` | 🟢 Complete | 37,697 | 2/2 | 5 MiB |
| `r/ScienceFictionMovies` | 🟢 Complete | 481 | 2/2 | 205 KiB |
| `r/scifi` | ⚪ Pending | 3,984,602 | 0/2 | — |
| `r/SciFiTV` | 🟢 Complete | 10,120 | 2/2 | 3 MiB |

</details>

<details>
<summary><strong>Major literary and screen universes</strong> — 17/20 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/12Monkeys` | 🟢 Complete | 56,961 | 2/2 | 8 MiB |
| `r/alien` | 🟢 Complete | 175,689 | 2/2 | 25 MiB |
| `r/alteredcarbon` | 🟢 Complete | 82,258 | 2/2 | 11 MiB |
| `r/babylon5` | 🟢 Complete | 495,855 | 2/2 | 67 MiB |
| `r/bladerunner` | 🟢 Complete | 318,418 | 2/2 | 43 MiB |
| `r/BSG` | 🟢 Complete | 338,124 | 2/2 | 46 MiB |
| `r/doctorwho` | ⚪ Pending | 5,087,363 | 0/2 | — |
| `r/dune` | 🟢 Complete | 1,381,314 | 2/2 | 186 MiB |
| `r/farscape` | 🟢 Complete | 100,013 | 2/2 | 12 MiB |
| `r/firefly` | 🟢 Complete | 529,598 | 2/2 | 56 MiB |
| `r/ForAllMankindTV` | 🟢 Complete | 345,221 | 2/2 | 46 MiB |
| `r/FoundationTV` | 🟢 Complete | 232,360 | 2/2 | 32 MiB |
| `r/fringe` | 🟢 Complete | 187,809 | 2/2 | 23 MiB |
| `r/predator` | 🟢 Complete | 348,350 | 2/2 | 49 MiB |
| `r/RedDwarf` | 🟢 Complete | 317,854 | 2/2 | 36 MiB |
| `r/severanceTVshow` | 🟢 Complete | 115,095 | 2/2 | 16 MiB |
| `r/SiloSeries` | 🟢 Complete | 253,122 | 2/2 | 37 MiB |
| `r/Stargate` | ⚪ Pending | 2,159,535 | 0/2 | — |
| `r/TheExpanse` | 🟢 Complete | 1,615,733 | 2/2 | 209 MiB |
| `r/westworld` | ⚪ Pending | 1,801,100 | 0/2 | — |

</details>

<details>
<summary><strong>Science, technology, space, and futures</strong> — 2/2 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/IsaacArthur` | 🟢 Complete | 332,128 | 2/2 | 69 MiB |
| `r/transhumanism` | 🟢 Complete | 272,662 | 2/2 | 45 MiB |

</details>

<details>
<summary><strong>Science-fiction anime</strong> — 2/3 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/evangelion` | 🟢 Complete | 1,736,517 | 2/2 | 228 MiB |
| `r/Ghost_in_the_Shell` | 🟢 Complete | 206,312 | 2/2 | 31 MiB |
| `r/Gundam` | ⚪ Pending | 4,237,557 | 0/2 | — |

</details>

<details>
<summary><strong>Science-fiction games</strong> — 0/7 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/DestinyTheGame` | ⚪ Pending | 44,352,692 | 0/2 | — |
| `r/EliteDangerous` | ⚪ Pending | 9,092,907 | 0/2 | — |
| `r/halo` | ⚪ Pending | 13,803,721 | 0/2 | — |
| `r/masseffect` | ⚪ Pending | 7,314,585 | 0/2 | — |
| `r/NoMansSkyTheGame` | ⚪ Pending | 11,631,414 | 0/2 | — |
| `r/RimWorld` | ⚪ Pending | 6,781,814 | 0/2 | — |
| `r/Stellaris` | ⚪ Pending | 5,422,488 | 0/2 | — |

</details>

<details>
<summary><strong>Star Trek ecosystem</strong> — 2/3 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/startrek` | ⚪ Pending | 7,616,164 | 0/2 | — |
| `r/DaystromInstitute` | 🟢 Complete | 1,116,053 | 2/2 | 208 MiB |
| `r/Treknobabble` | 🟢 Complete | 101,837 | 2/2 | 13 MiB |

</details>

<details>
<summary><strong>Star Wars ecosystem</strong> — 2/3 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/StarWars` | ⚪ Pending | 21,406,425 | 0/2 | — |
| `r/MawInstallation` | 🟢 Complete | 1,034,209 | 2/2 | 171 MiB |
| `r/StarWarsEU` | 🟢 Complete | 1,154,580 | 2/2 | 166 MiB |

</details>

<details>
<summary><strong>Subgenres and movements</strong> — 10/10 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/AlternateHistory` | 🟢 Complete | 1,121,808 | 2/2 | 196 MiB |
| `r/Cyberpunk` | 🟢 Complete | 1,732,573 | 2/2 | 216 MiB |
| `r/dystopia` | 🟢 Complete | 45,526 | 2/2 | 8 MiB |
| `r/postapocalyptic` | 🟢 Complete | 33,402 | 2/2 | 7 MiB |
| `r/PostCyberpunk` | 🟢 Complete | 191 | 2/2 | 77 KiB |
| `r/RetroFuturism` | 🟢 Complete | 561,172 | 2/2 | 61 MiB |
| `r/solarpunk` | 🟢 Complete | 400,433 | 2/2 | 74 MiB |
| `r/spaceopera` | 🟢 Complete | 1,191 | 2/2 | 425 KiB |
| `r/steampunk` | 🟢 Complete | 157,318 | 2/2 | 22 MiB |
| `r/TimeTravel` | 🟢 Complete | 302,912 | 2/2 | 43 MiB |

</details>

<details>
<summary><strong>Writing, worldbuilding, and publishing</strong> — 4/5 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/scifiwriting` | 🟢 Complete | 406,331 | 2/2 | 87 MiB |
| `r/SpeculativeEvolution` | 🟢 Complete | 469,435 | 2/2 | 86 MiB |
| `r/ImaginaryTechnology` | 🟢 Complete | 169,014 | 2/2 | 21 MiB |
| `r/ImaginaryFuturism` | 🟢 Complete | 25,114 | 2/2 | 5 MiB |
| `r/worldbuilding` | ⚪ Pending | 6,043,213 | 0/2 | — |

</details>

---

🟢 present in both MongoDB collections · 🟠 two raw captures awaiting/under load · 🟡 one raw file present · ⚪ pending
