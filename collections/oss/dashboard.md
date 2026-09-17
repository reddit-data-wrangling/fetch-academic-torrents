# Open-source software subreddit collection dashboard

_Refreshed 2026-08-17 12:20 UTC from the OSS worker state, catalogue, `targets.txt`, MongoDB evidence, and `data/raw/`._

> Open with **Markdown: Open Preview** (`Ctrl+Shift+V` / `Cmd+Shift+V`). The tmux worker refreshes this file at each acquisition stage.

## Status

| Panel N | Available in MongoDB | Active/staged | Partial raw | Remaining | Expected records | Raw data | Workflow |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 120 | 120 | 0 | 0 | 0 | 66,377,368 | 8.9 GiB | `active` |

**MongoDB availability:** `████████████████████████` 100%

- worker activity: `complete`
- worker state updated: `2026-08-08T07:17:11.690554+00:00`
- tmux session: `reddit_oss_collection`
- runtime log: `data/logs/oss-collection.log`
- destination: MongoDB `localhost:27017`, database `reddit`
- queue policy: one low-priority worker, smallest expected capture first
- API priority: yields while the comics/movies worker is fetching

## Next in queue

| # | Subreddit | Category | Expected records | Existing raw |
| ---: | --- | --- | ---: | ---: |
| — | Queue complete | — | — | — |

## Progress by category

| Category | Available | Tracked | Progress | Expected records | Raw data |
| --- | ---: | ---: | --- | ---: | ---: |
| Adjacent package-manager comparator | 1 | 1 | `██████████` 100% | 57,472 | 7 MiB |
| Browsers and privacy tools | 7 | 7 | `██████████` 100% | 1,409,052 | 193 MiB |
| Contribution, collaboration, governance, and documentation | 10 | 10 | `██████████` 100% | 22,081,131 | 3.2 GiB |
| Databases and data systems | 6 | 6 | `██████████` 100% | 284,624 | 51 MiB |
| Editors and developer environments | 6 | 6 | `██████████` 100% | 1,848,593 | 286 MiB |
| Foundations and flagship projects | 8 | 8 | `██████████` 100% | 9,429,624 | 1.5 GiB |
| Graphics, video, and audio | 10 | 10 | `██████████` 100% | 1,405,495 | 235 MiB |
| Infrastructure, automation, and observability | 11 | 11 | `██████████` 100% | 1,077,231 | 190 MiB |
| Office, notes, and productivity | 3 | 3 | `██████████` 100% | 47,193 | 8 MiB |
| Open machine learning and scientific computing | 7 | 7 | `██████████` 100% | 2,228,598 | 375 MiB |
| Open-source and free-software movements | 6 | 6 | `██████████` 100% | 6,421,806 | 118 MiB |
| Open-source gaming | 2 | 2 | `██████████` 100% | 2,843,319 | 403 MiB |
| Package managers and reproducible systems | 2 | 2 | `██████████` 100% | 207,150 | 37 MiB |
| Programming languages and runtimes | 19 | 19 | `██████████` 100% | 10,743,102 | 1.3 GiB |
| Self-hosted applications and services | 8 | 8 | `██████████` 100% | 2,437,951 | 402 MiB |
| Virtualization, containers, and networking projects | 5 | 5 | `██████████` 100% | 1,075,325 | 180 MiB |
| Web frameworks and application platforms | 9 | 9 | `██████████` 100% | 2,779,702 | 452 MiB |

## Selection boundary

The active census contains all 120 catalogue-verified communities. Excluded unresolved candidates: 10 (3 missing, 7 restricted).

## All panel communities

Expand a category below. Use VS Code search to jump directly to a subreddit.

<details>
<summary><strong>Adjacent package-manager comparator</strong> — 1/1 available</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/homebrew` | 🟢 Complete | 57,472 | 2/2 | 7 MiB |

</details>

<details>
<summary><strong>Browsers and privacy tools</strong> — 7/7 available</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/brave_browser` | 🟢 Complete | 369,989 | 2/2 | 51 MiB |
| `r/LibreWolf` | 🟢 Complete | 28,569 | 2/2 | 4 MiB |
| `r/Floorp` | 🟢 Complete | 11,957 | 2/2 | 2 MiB |
| `r/Bitwarden` | 🟢 Complete | 329,323 | 2/2 | 49 MiB |
| `r/KeePass` | 🟢 Complete | 44,744 | 2/2 | 7 MiB |
| `r/signal` | 🟢 Complete | 266,888 | 2/2 | 35 MiB |
| `r/TOR` | 🟢 Complete | 357,582 | 2/2 | 45 MiB |

</details>

<details>
<summary><strong>Contribution, collaboration, governance, and documentation</strong> — 10/10 available</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/git` | 🟢 Complete | 176,617 | 2/2 | 30 MiB |
| `r/github` | 🟢 Complete | 229,544 | 2/2 | 39 MiB |
| `r/gitlab` | 🟢 Complete | 39,852 | 2/2 | 7 MiB |
| `r/coolgithubprojects` | 🟢 Complete | 96,465 | 2/2 | 18 MiB |
| `r/tinycode` | 🟢 Complete | 11,427 | 2/2 | 2 MiB |
| `r/programming` | 🟢 Complete | 9,079,458 | 2/2 | 1.2 GiB |
| `r/learnprogramming` | 🟢 Complete | 5,234,389 | 2/2 | 866 MiB |
| `r/devops` | 🟢 Complete | 927,982 | 2/2 | 153 MiB |
| `r/selfhosted` | 🟢 Complete | 2,139,762 | 2/2 | 332 MiB |
| `r/homelab` | 🟢 Complete | 4,145,635 | 2/2 | 635 MiB |

</details>

<details>
<summary><strong>Databases and data systems</strong> — 6/6 available</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/PostgreSQL` | 🟢 Complete | 125,145 | 2/2 | 22 MiB |
| `r/mysql` | 🟢 Complete | 89,532 | 2/2 | 15 MiB |
| `r/sqlite` | 🟢 Complete | 10,814 | 2/2 | 2 MiB |
| `r/redis` | 🟢 Complete | 8,972 | 2/2 | 2 MiB |
| `r/mongodb` | 🟢 Complete | 47,129 | 2/2 | 9 MiB |
| `r/Clickhouse` | 🟢 Complete | 3,032 | 2/2 | 781 KiB |

</details>

<details>
<summary><strong>Editors and developer environments</strong> — 6/6 available</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/vim` | 🟢 Complete | 476,156 | 2/2 | 64 MiB |
| `r/neovim` | 🟢 Complete | 532,203 | 2/2 | 83 MiB |
| `r/emacs` | 🟢 Complete | 560,048 | 2/2 | 93 MiB |
| `r/vscode` | 🟢 Complete | 229,079 | 2/2 | 37 MiB |
| `r/HelixEditor` | 🟢 Complete | 25,454 | 2/2 | 4 MiB |
| `r/ZedEditor` | 🟢 Complete | 25,653 | 2/2 | 4 MiB |

</details>

<details>
<summary><strong>Foundations and flagship projects</strong> — 8/8 available</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/apache` | 🟢 Complete | 13,885 | 2/2 | 3 MiB |
| `r/eclipse` | 🟢 Complete | 11,427 | 2/2 | 2 MiB |
| `r/firefox` | 🟢 Complete | 1,703,058 | 2/2 | 227 MiB |
| `r/kde` | 🟢 Complete | 748,192 | 2/2 | 106 MiB |
| `r/gnome` | 🟢 Complete | 361,169 | 2/2 | 51 MiB |
| `r/blender` | 🟢 Complete | 4,493,411 | 2/2 | 733 MiB |
| `r/libreoffice` | 🟢 Complete | 85,534 | 2/2 | 16 MiB |
| `r/godot` | 🟢 Complete | 2,012,948 | 2/2 | 359 MiB |

</details>

<details>
<summary><strong>Graphics, video, and audio</strong> — 10/10 available</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/krita` | 🟢 Complete | 389,742 | 2/2 | 72 MiB |
| `r/GIMP` | 🟢 Complete | 155,643 | 2/2 | 26 MiB |
| `r/Inkscape` | 🟢 Complete | 87,066 | 2/2 | 15 MiB |
| `r/kdenlive` | 🟢 Complete | 37,002 | 2/2 | 6 MiB |
| `r/obs` | 🟢 Complete | 501,033 | 2/2 | 73 MiB |
| `r/ffmpeg` | 🟢 Complete | 100,367 | 2/2 | 18 MiB |
| `r/audacity` | 🟢 Complete | 50,254 | 2/2 | 8 MiB |
| `r/Ardour` | 🟢 Complete | 2,391 | 2/2 | 491 KiB |
| `r/pipewire` | 🟢 Complete | 2,600 | 2/2 | 643 KiB |
| `r/linuxaudio` | 🟢 Complete | 79,397 | 2/2 | 15 MiB |

</details>

<details>
<summary><strong>Infrastructure, automation, and observability</strong> — 11/11 available</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/docker` | 🟢 Complete | 332,812 | 2/2 | 58 MiB |
| `r/podman` | 🟢 Complete | 14,544 | 2/2 | 3 MiB |
| `r/kubernetes` | 🟢 Complete | 398,826 | 2/2 | 69 MiB |
| `r/Terraform` | 🟢 Complete | 124,262 | 2/2 | 22 MiB |
| `r/opentofu` | 🟢 Complete | 254 | 2/2 | 90 KiB |
| `r/ansible` | 🟢 Complete | 131,379 | 2/2 | 23 MiB |
| `r/Puppet` | 🟢 Complete | 13,309 | 2/2 | 2 MiB |
| `r/PrometheusMonitoring` | 🟢 Complete | 13,239 | 2/2 | 3 MiB |
| `r/grafana` | 🟢 Complete | 26,754 | 2/2 | 5 MiB |
| `r/OpenTelemetry` | 🟢 Complete | 2,327 | 2/2 | 701 KiB |
| `r/Traefik` | 🟢 Complete | 19,525 | 2/2 | 4 MiB |

</details>

<details>
<summary><strong>Office, notes, and productivity</strong> — 3/3 available</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/OnlyOffice` | 🟢 Complete | 8,608 | 2/2 | 2 MiB |
| `r/joplinapp` | 🟢 Complete | 15,030 | 2/2 | 2 MiB |
| `r/logseq` | 🟢 Complete | 23,555 | 2/2 | 4 MiB |

</details>

<details>
<summary><strong>Open machine learning and scientific computing</strong> — 7/7 available</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/pytorch` | 🟢 Complete | 18,543 | 2/2 | 4 MiB |
| `r/tensorflow` | 🟢 Complete | 34,315 | 2/2 | 7 MiB |
| `r/JAX` | 🟢 Complete | 3,750 | 2/2 | 642 KiB |
| `r/LocalLLaMA` | 🟢 Complete | 2,056,695 | 2/2 | 340 MiB |
| `r/ollama` | 🟢 Complete | 105,131 | 2/2 | 20 MiB |
| `r/huggingface` | 🟢 Complete | 7,939 | 2/2 | 2 MiB |
| `r/Vllm` | 🟢 Complete | 2,225 | 2/2 | 708 KiB |

</details>

<details>
<summary><strong>Open-source and free-software movements</strong> — 6/6 available</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/opensource` | 🟢 Complete | 439,717 | 2/2 | 76 MiB |
| `r/foss` | 🟢 Complete | 27,232 | 2/2 | 6 MiB |
| `r/freesoftware` | 🟢 Complete | 50,103 | 2/2 | 9 MiB |
| `r/gnu` | 🟢 Complete | 15,632 | 2/2 | 2 MiB |
| `r/StallmanWasRight` | 🟢 Complete | 172,562 | 2/2 | 25 MiB |
| `r/linux` | 🟢 Complete | 5,716,560 | 0/2 | — |

</details>

<details>
<summary><strong>Open-source gaming</strong> — 2/2 available</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/opensourcegames` | 🟢 Complete | 14,764 | 2/2 | 3 MiB |
| `r/linux_gaming` | 🟢 Complete | 2,828,555 | 2/2 | 401 MiB |

</details>

<details>
<summary><strong>Package managers and reproducible systems</strong> — 2/2 available</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/NixOS` | 🟢 Complete | 202,629 | 2/2 | 36 MiB |
| `r/chocolatey` | 🟢 Complete | 4,521 | 2/2 | 914 KiB |

</details>

<details>
<summary><strong>Programming languages and runtimes</strong> — 19/19 available</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/rust` | 🟢 Complete | 1,758,457 | 0/2 | — |
| `r/golang` | 🟢 Complete | 902,755 | 2/2 | 148 MiB |
| `r/Python` | 🟢 Complete | 1,785,861 | 2/2 | 247 MiB |
| `r/javascript` | 🟢 Complete | 1,090,069 | 2/2 | 156 MiB |
| `r/node` | 🟢 Complete | 562,361 | 2/2 | 91 MiB |
| `r/cpp` | 🟢 Complete | 894,710 | 2/2 | 141 MiB |
| `r/C_Programming` | 🟢 Complete | 625,423 | 2/2 | 106 MiB |
| `r/java` | 🟢 Complete | 681,303 | 2/2 | 99 MiB |
| `r/swift` | 🟢 Complete | 379,505 | 2/2 | 61 MiB |
| `r/Zig` | 🟢 Complete | 49,585 | 2/2 | 9 MiB |
| `r/haskell` | 🟢 Complete | 554,312 | 2/2 | 91 MiB |
| `r/ocaml` | 🟢 Complete | 23,938 | 2/2 | 4 MiB |
| `r/elixir` | 🟢 Complete | 83,687 | 2/2 | 15 MiB |
| `r/erlang` | 🟢 Complete | 10,883 | 2/2 | 2 MiB |
| `r/lua` | 🟢 Complete | 68,728 | 2/2 | 12 MiB |
| `r/ruby` | 🟢 Complete | 291,041 | 2/2 | 47 MiB |
| `r/PHP` | 🟢 Complete | 837,812 | 2/2 | 121 MiB |
| `r/Julia` | 🟢 Complete | 48,750 | 2/2 | 8 MiB |
| `r/Rlanguage` | 🟢 Complete | 93,922 | 2/2 | 17 MiB |

</details>

<details>
<summary><strong>Self-hosted applications and services</strong> — 8/8 available</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/NextCloud` | 🟢 Complete | 148,605 | 2/2 | 24 MiB |
| `r/immich` | 🟢 Complete | 124,682 | 2/2 | 21 MiB |
| `r/Paperlessngx` | 🟢 Complete | 8,405 | 2/2 | 2 MiB |
| `r/Gitea` | 🟢 Complete | 1,746 | 2/2 | 378 KiB |
| `r/forgejo` | 🟢 Complete | 536 | 2/2 | 162 KiB |
| `r/vaultwarden` | 🟢 Complete | 5,882 | 2/2 | 1 MiB |
| `r/homeassistant` | 🟢 Complete | 2,126,527 | 2/2 | 350 MiB |
| `r/Syncthing` | 🟢 Complete | 21,568 | 2/2 | 4 MiB |

</details>

<details>
<summary><strong>Virtualization, containers, and networking projects</strong> — 5/5 available</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/Proxmox` | 🟢 Complete | 464,854 | 2/2 | 81 MiB |
| `r/qemu_kvm` | 🟢 Complete | 11,727 | 2/2 | 3 MiB |
| `r/LXC` | 🟢 Complete | 3,319 | 2/2 | 514 KiB |
| `r/opnsense` | 🟢 Complete | 118,764 | 2/2 | 21 MiB |
| `r/PFSENSE` | 🟢 Complete | 476,661 | 2/2 | 75 MiB |

</details>

<details>
<summary><strong>Web frameworks and application platforms</strong> — 9/9 available</summary>

| Subreddit | Status | Expected records | Raw files | Raw size |
| --- | --- | ---: | ---: | ---: |
| `r/reactjs` | 🟢 Complete | 990,669 | 2/2 | 162 MiB |
| `r/vuejs` | 🟢 Complete | 258,523 | 2/2 | 41 MiB |
| `r/angular` | 🟢 Complete | 92,720 | 2/2 | 16 MiB |
| `r/sveltejs` | 🟢 Complete | 171,407 | 2/2 | 28 MiB |
| `r/nextjs` | 🟢 Complete | 374,602 | 2/2 | 63 MiB |
| `r/laravel` | 🟢 Complete | 305,805 | 2/2 | 46 MiB |
| `r/django` | 🟢 Complete | 436,184 | 2/2 | 70 MiB |
| `r/flask` | 🟢 Complete | 126,123 | 2/2 | 22 MiB |
| `r/FastAPI` | 🟢 Complete | 23,669 | 2/2 | 4 MiB |

</details>

---

🟢 present in both MongoDB collections · 🟠 fetching/validating/loading · 🟡 one raw file present · ⚪ pending
