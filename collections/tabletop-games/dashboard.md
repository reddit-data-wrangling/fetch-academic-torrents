# Tabletop games subreddit collection dashboard

_Refreshed 2026-08-17 12:20 UTC from the shared worker state, tabletop catalogue, `targets.txt`, MongoDB evidence, and `data/raw/`._

> Open with **Markdown: Open Preview** (`Ctrl+Shift+V` / `Cmd+Shift+V`). The shared tmux worker refreshes this file at each acquisition stage.

## Status

| Panel | Complete | Active capture/load | Partial raw | Remaining | Expected records | Raw data | Workflow |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 60 | 60 | 0 | 0 | 0 | 141,307,470 | 21.1 GiB | `active` |

**MongoDB completion:** `████████████████████████` 100%

- shared worker: `complete`
- worker state updated: `2026-08-15T02:26:28.303157+00:00`
- tmux session: `reddit_tabletop_tv_wikipedia`
- runtime log: `data/logs/tabletop-tv-wikipedia-collection.log`
- destination: MongoDB `localhost:27019`, database `reddit`
- payload: submissions and comments
- queue policy: one low-priority worker, globally smallest expected capture first
- completion gate: both MongoDB collections and two decodable raw files per target

## Next tabletop targets

The shared queue may interleave targets from TV series and Wikipedia.

| # | Subreddit | Stratum | Status | Expected records | Existing raw |
| ---: | --- | --- | --- | ---: | ---: |
| — | Queue complete | — | — | — | — |

## Progress by stratum

| Stratum | Complete | Tracked | Progress | Expected records | Raw data |
| --- | ---: | ---: | --- | ---: | ---: |
| Classic and abstract games | 2 | 2 | `██████████` 100% | 7,117,011 | 912 MiB |
| Collectible card games | 7 | 7 | `██████████` 100% | 43,889,425 | 5.5 GiB |
| Design, publishing, crowdfunding, and print-and-play | 5 | 5 | `██████████` 100% | 1,704,760 | 343 MiB |
| Digital tabletop adaptations | 1 | 1 | `██████████` 100% | 125,002 | 20 MiB |
| Dungeons & Dragons | 9 | 9 | `██████████` 100% | 37,719,217 | 6.2 GiB |
| General tabletop gaming, discovery, and reviews | 4 | 4 | `██████████` 100% | 9,936,686 | 1.4 GiB |
| General tabletop RPGs and RPG design | 5 | 5 | `██████████` 100% | 8,092,168 | 1.4 GiB |
| Individual board games | 10 | 10 | `██████████` 100% | 2,707,916 | 429 MiB |
| Miniatures, terrain, and wargames | 9 | 9 | `██████████` 100% | 21,007,455 | 3.2 GiB |
| Pathfinder and other RPG systems | 8 | 8 | `██████████` 100% | 9,007,830 | 1.6 GiB |

## Selection boundary

The acquisition panel contains 60 reviewed communities; 5 catalogue candidates are outside it.

| Excluded catalogue status | Communities |
| --- | ---: |
| missing | 3 |
| restricted | 2 |

## All panel communities

Expand a stratum below. Use VS Code search to jump directly to a subreddit.

<details>
<summary><strong>Classic and abstract games</strong> — 2/2 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/chess` | 🟢 Complete | 6,646,795 | 2/2 | 838 MiB |
| `r/baduk` | 🟢 Complete | 470,216 | 2/2 | 74 MiB |

</details>

<details>
<summary><strong>Collectible card games</strong> — 7/7 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/magicTCG` | 🟢 Complete | 21,236,853 | 2/2 | 2.4 GiB |
| `r/EDH` | 🟢 Complete | 11,248,379 | 2/2 | 1.7 GiB |
| `r/spikes` | 🟢 Complete | 1,344,396 | 2/2 | 203 MiB |
| `r/pkmntcg` | 🟢 Complete | 880,076 | 2/2 | 121 MiB |
| `r/yugioh` | 🟢 Complete | 8,214,193 | 2/2 | 983 MiB |
| `r/FleshandBloodTCG` | 🟢 Complete | 292,479 | 2/2 | 46 MiB |
| `r/Lorcana` | 🟢 Complete | 673,049 | 2/2 | 97 MiB |

</details>

<details>
<summary><strong>Design, publishing, crowdfunding, and print-and-play</strong> — 5/5 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/tabletopgamedesign` | 🟢 Complete | 508,385 | 2/2 | 100 MiB |
| `r/BoardgameDesign` | 🟢 Complete | 139,371 | 2/2 | 29 MiB |
| `r/gamedesign` | 🟢 Complete | 657,487 | 2/2 | 138 MiB |
| `r/kickstarter` | 🟢 Complete | 376,883 | 2/2 | 71 MiB |
| `r/printandplay` | 🟢 Complete | 22,634 | 2/2 | 5 MiB |

</details>

<details>
<summary><strong>Digital tabletop adaptations</strong> — 1/1 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/tabletopsimulator` | 🟢 Complete | 125,002 | 2/2 | 20 MiB |

</details>

<details>
<summary><strong>Dungeons & Dragons</strong> — 9/9 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/DnD` | 🟢 Complete | 20,977,136 | 2/2 | 3.1 GiB |
| `r/dndnext` | 🟢 Complete | 9,161,993 | 2/2 | 1.5 GiB |
| `r/DMAcademy` | 🟢 Complete | 4,903,679 | 2/2 | 1012 MiB |
| `r/DnDBehindTheScreen` | 🟢 Complete | 516,952 | 2/2 | 108 MiB |
| `r/DnDHomebrew` | 🟢 Complete | 692,939 | 2/2 | 172 MiB |
| `r/UnearthedArcana` | 🟢 Complete | 1,285,316 | 2/2 | 278 MiB |
| `r/adnd` | 🟢 Complete | 123,504 | 2/2 | 23 MiB |
| `r/DungeonsAndDragons35e` | 🟢 Complete | 32,433 | 2/2 | 7 MiB |
| `r/4eDnD` | 🟢 Complete | 25,265 | 2/2 | 5 MiB |

</details>

<details>
<summary><strong>General tabletop gaming, discovery, and reviews</strong> — 4/4 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/boardgames` | 🟢 Complete | 9,105,156 | 2/2 | 1.3 GiB |
| `r/soloboardgaming` | 🟢 Complete | 521,242 | 2/2 | 83 MiB |
| `r/Boardgamedeals` | 🟢 Complete | 232,041 | 2/2 | 26 MiB |
| `r/tabletop` | 🟢 Complete | 78,247 | 2/2 | 16 MiB |

</details>

<details>
<summary><strong>General tabletop RPGs and RPG design</strong> — 5/5 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/rpg` | 🟢 Complete | 5,283,023 | 2/2 | 945 MiB |
| `r/RPGdesign` | 🟢 Complete | 809,290 | 2/2 | 201 MiB |
| `r/osr` | 🟢 Complete | 905,610 | 2/2 | 163 MiB |
| `r/NSRRPG` | 🟢 Complete | 2,264 | 2/2 | 755 KiB |
| `r/rpg_gamers` | 🟢 Complete | 1,091,981 | 2/2 | 152 MiB |

</details>

<details>
<summary><strong>Individual board games</strong> — 10/10 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/Catan` | 🟢 Complete | 282,998 | 2/2 | 40 MiB |
| `r/TerraformingMarsGame` | 🟢 Complete | 90,397 | 2/2 | 14 MiB |
| `r/spiritisland` | 🟢 Complete | 179,289 | 2/2 | 32 MiB |
| `r/Gloomhaven` | 🟢 Complete | 674,567 | 2/2 | 103 MiB |
| `r/arkhamhorrorlcg` | 🟢 Complete | 598,885 | 2/2 | 97 MiB |
| `r/rootgame` | 🟢 Complete | 167,642 | 2/2 | 27 MiB |
| `r/wingspan` | 🟢 Complete | 73,982 | 2/2 | 12 MiB |
| `r/twilightimperium` | 🟢 Complete | 390,119 | 2/2 | 66 MiB |
| `r/dominion` | 🟢 Complete | 205,600 | 2/2 | 32 MiB |
| `r/Carcassonne` | 🟢 Complete | 44,437 | 2/2 | 6 MiB |

</details>

<details>
<summary><strong>Miniatures, terrain, and wargames</strong> — 9/9 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/minipainting` | 🟢 Complete | 2,851,445 | 2/2 | 526 MiB |
| `r/PrintedMinis` | 🟢 Complete | 425,774 | 2/2 | 82 MiB |
| `r/TerrainBuilding` | 🟢 Complete | 512,898 | 2/2 | 88 MiB |
| `r/wargaming` | 🟢 Complete | 226,943 | 2/2 | 47 MiB |
| `r/Warhammer` | 🟢 Complete | 2,883,522 | 2/2 | 443 MiB |
| `r/Warhammer40k` | 🟢 Complete | 10,901,890 | 2/2 | 1.6 GiB |
| `r/ageofsigmar` | 🟢 Complete | 1,949,704 | 2/2 | 310 MiB |
| `r/killteam` | 🟢 Complete | 1,255,272 | 2/2 | 212 MiB |
| `r/historicalgaming` | 🟢 Complete | 7 | 2/2 | 6 KiB |

</details>

<details>
<summary><strong>Pathfinder and other RPG systems</strong> — 8/8 complete</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/Pathfinder_RPG` | 🟢 Complete | 3,167,390 | 2/2 | 565 MiB |
| `r/Pathfinder2e` | 🟢 Complete | 3,028,713 | 2/2 | 564 MiB |
| `r/callofcthulhu` | 🟢 Complete | 323,534 | 2/2 | 62 MiB |
| `r/WhiteWolfRPG` | 🟢 Complete | 1,023,531 | 2/2 | 201 MiB |
| `r/Shadowrun` | 🟢 Complete | 787,959 | 2/2 | 148 MiB |
| `r/traveller` | 🟢 Complete | 171,696 | 2/2 | 34 MiB |
| `r/cyberpunkred` | 🟢 Complete | 341,716 | 2/2 | 72 MiB |
| `r/40krpg` | 🟢 Complete | 163,291 | 2/2 | 34 MiB |

</details>

---

🟢 present in both MongoDB collections · 🟠 fetching/validating/loading · 🟡 one raw file present · ⚪ pending
