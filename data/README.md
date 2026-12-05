# Data used by the build

- `dd/champion.json`, `dd_item.json`, `dd_runes.json`, `dd_spells.json` — Riot Data Dragon 16.23.1 (champion, item, rune, summoner-spell tables).
- `snap.json` — lolalytics Emerald+ patch 26.23 aggregates used to refresh matchup tables (not personal match history).
- `v3data.json` — packed champion/item/rune tables plus a **synthetic** demo game log (`seed_synth.json`) so Coach and the account filter have something to show in a fresh copy. These games are not real matches.
- `role_icons/` — official League position icons via Community Dragon (see `SOURCE.txt`).
- `rune_icons/` — official rune and shard icons, resized to 64px WebP and also stored as data URIs.
- `b_pantheon_support.html` — public lolalytics Pantheon support page, used only to refresh the support-vs-ADC table.

`fetch_opgg.py` is an optional helper if you want to rebuild a seed log from *your* Riot IDs. It is not run by the default build, and it is not required to use the lab.
