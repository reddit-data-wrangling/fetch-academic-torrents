# Science fiction subreddit collection dashboard

_Refreshed 2026-08-17 12:20 UTC from MongoDB, the sci-fi catalogue, `targets.txt`, and `data/raw/`._

> Open with **Markdown: Open Preview** (`Ctrl+Shift+V` / `Cmd+Shift+V`). The tmux worker refreshes this file after every successful load.

## Status

| Panel | Complete | Active capture/load | Partial raw | Remaining | Expected records | Raw data | Workflow |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 65 | 65 | 0 | 0 | 0 | 174,577,127 | 21.5 GiB | `active` |

**MongoDB completion:** `████████████████████████` 100%

- tmux session: `reddit_scifi_collection`
- runtime log: `data/logs/scifi-collection.log`
- destination: MongoDB `localhost:27019`, database `reddit`
- queue policy: one worker, smallest expected capture first
- completion gate: both MongoDB collections plus 130 decodable raw files

## Next in queue

| # | Subreddit | Stratum | Status | Expected records | Existing raw |
| ---: | --- | --- | --- | ---: | ---: |
| — | Queue complete | — | — | — | — |

## Progress by stratum

| Stratum | Complete | Tracked | Progress | Expected records | Raw data |
| --- | ---: | ---: | --- | ---: | ---: |
| Art, collecting, and genre culture | 5 | 5 | `██████████` 100% | 200,647 | 35 MiB |
| General discussion and criticism | 7 | 7 | `██████████` 100% | 9,351,010 | 1.2 GiB |
| Major literary and screen universes | 20 | 20 | `██████████` 100% | 15,941,772 | 1.9 GiB |
| Science, technology, space, and futures | 2 | 2 | `██████████` 100% | 604,790 | 113 MiB |
| Science-fiction anime | 3 | 3 | `██████████` 100% | 6,180,386 | 816 MiB |
| Science-fiction games | 7 | 7 | `██████████` 100% | 98,399,621 | 11.5 GiB |
| Star Trek ecosystem | 3 | 3 | `██████████` 100% | 8,834,054 | 1.1 GiB |
| Star Wars ecosystem | 3 | 3 | `██████████` 100% | 23,595,214 | 2.7 GiB |
| Subgenres and movements | 10 | 10 | `██████████` 100% | 4,356,526 | 628 MiB |
| Writing, worldbuilding, and publishing | 5 | 5 | `██████████` 100% | 7,113,107 | 1.5 GiB |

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
<summary><strong>General discussion and criticism</strong> — 7/7 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/AskScienceFiction` | 🟢 Complete | 3,356,255 | 2/2 | 477 MiB |
| `r/printSF` | 🟢 Complete | 1,248,629 | 2/2 | 171 MiB |
| `r/sciencefiction` | 🟢 Complete | 713,226 | 2/2 | 109 MiB |
| `r/ScienceFictionBooks` | 🟢 Complete | 37,697 | 2/2 | 5 MiB |
| `r/ScienceFictionMovies` | 🟢 Complete | 481 | 2/2 | 205 KiB |
| `r/scifi` | 🟢 Complete | 3,984,602 | 2/2 | 484 MiB |
| `r/SciFiTV` | 🟢 Complete | 10,120 | 2/2 | 3 MiB |

</details>

<details>
<summary><strong>Major literary and screen universes</strong> — 20/20 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/12Monkeys` | 🟢 Complete | 56,961 | 2/2 | 8 MiB |
| `r/alien` | 🟢 Complete | 175,689 | 2/2 | 25 MiB |
| `r/alteredcarbon` | 🟢 Complete | 82,258 | 2/2 | 11 MiB |
| `r/babylon5` | 🟢 Complete | 495,855 | 2/2 | 67 MiB |
| `r/bladerunner` | 🟢 Complete | 318,418 | 2/2 | 43 MiB |
| `r/BSG` | 🟢 Complete | 338,124 | 2/2 | 46 MiB |
| `r/doctorwho` | 🟢 Complete | 5,087,363 | 2/2 | 601 MiB |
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
| `r/Stargate` | 🟢 Complete | 2,159,535 | 2/2 | 279 MiB |
| `r/TheExpanse` | 🟢 Complete | 1,615,733 | 2/2 | 209 MiB |
| `r/westworld` | 🟢 Complete | 1,801,100 | 2/2 | 208 MiB |

</details>

<details>
<summary><strong>Science, technology, space, and futures</strong> — 2/2 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/IsaacArthur` | 🟢 Complete | 332,128 | 2/2 | 69 MiB |
| `r/transhumanism` | 🟢 Complete | 272,662 | 2/2 | 45 MiB |

</details>

<details>
<summary><strong>Science-fiction anime</strong> — 3/3 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/evangelion` | 🟢 Complete | 1,736,517 | 2/2 | 228 MiB |
| `r/Ghost_in_the_Shell` | 🟢 Complete | 206,312 | 2/2 | 31 MiB |
| `r/Gundam` | 🟢 Complete | 4,237,557 | 2/2 | 557 MiB |

</details>

<details>
<summary><strong>Science-fiction games</strong> — 7/7 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/DestinyTheGame` | 🟢 Complete | 44,352,692 | 2/2 | 4.9 GiB |
| `r/EliteDangerous` | 🟢 Complete | 9,092,907 | 2/2 | 1.1 GiB |
| `r/halo` | 🟢 Complete | 13,803,721 | 2/2 | 1.6 GiB |
| `r/masseffect` | 🟢 Complete | 7,314,585 | 2/2 | 944 MiB |
| `r/NoMansSkyTheGame` | 🟢 Complete | 11,631,414 | 2/2 | 1.5 GiB |
| `r/RimWorld` | 🟢 Complete | 6,781,814 | 2/2 | 866 MiB |
| `r/Stellaris` | 🟢 Complete | 5,422,488 | 2/2 | 741 MiB |

</details>

<details>
<summary><strong>Star Trek ecosystem</strong> — 3/3 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/startrek` | 🟢 Complete | 7,616,164 | 2/2 | 946 MiB |
| `r/DaystromInstitute` | 🟢 Complete | 1,116,053 | 2/2 | 208 MiB |
| `r/Treknobabble` | 🟢 Complete | 101,837 | 2/2 | 13 MiB |

</details>

<details>
<summary><strong>Star Wars ecosystem</strong> — 3/3 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/StarWars` | 🟢 Complete | 21,406,425 | 2/2 | 2.3 GiB |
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
<summary><strong>Writing, worldbuilding, and publishing</strong> — 5/5 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/scifiwriting` | 🟢 Complete | 406,331 | 2/2 | 87 MiB |
| `r/SpeculativeEvolution` | 🟢 Complete | 469,435 | 2/2 | 86 MiB |
| `r/ImaginaryTechnology` | 🟢 Complete | 169,014 | 2/2 | 21 MiB |
| `r/ImaginaryFuturism` | 🟢 Complete | 25,114 | 2/2 | 5 MiB |
| `r/worldbuilding` | 🟢 Complete | 6,043,213 | 2/2 | 1.3 GiB |

</details>

---

🟢 present in both MongoDB collections · 🟠 two raw captures awaiting/under load · 🟡 one raw file present · ⚪ pending
