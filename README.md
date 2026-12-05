# Daddy Panth Lab

[![Built with Grok Bot](https://img.shields.io/badge/Built%20with-Grok%20Bot-111111)](https://grok.com)

A League of Legends companion for Pantheon, Ryze and Jayce: a Worlds-broadcast-style champ select, a live kill-line HUD, and item-set + rune sync through the League client.

**Showcase:** [daddy-panth-lab-a-league-of-legends-q4u4.pages.grok.bot](https://daddy-panth-lab-a-league-of-legends-q4u4.pages.grok.bot/)

Built with Grok Bot.

<p align="center">
  <img src="docs/screenshots/champ-select-ryze.png" alt="Worlds-broadcast-style champ select in Daddy Panth Lab, Ryze mid vs Ahri" width="100%">
</p>

## What it is

Daddy Panth Lab is a single HTML app you can open locally. During champ select it looks like a broadcast stage: tall loading-art cards, official role icons, ban squares, a centre scoreboard, lane odds and a matchup picker. In game, a kill-line HUD tells you how much of the lane opponent's health your all-in actually does, using the [League Live Client Data API](https://developer.riotgames.com/docs/lol#game-client-api) on `127.0.0.1:2999`.

[Daddy Panth Link](link/DaddyPanthLink.ps1) is the optional Windows PowerShell bridge. It talks to the League Client (LCU) to write item sets and rune pages, logs your games, and can draw a click-through overlay (Borderless or Windowed mode). The lab works without it; Coach, the mission brief and the live HUD come alive when the Link is running.

<table>
  <tr>
    <td width="50%"><img src="docs/screenshots/kill-line-draft.png" alt="Live kill-line card on the draft view"></td>
    <td width="50%"><img src="docs/screenshots/mission-brief.png" alt="Mission brief at load-in vs Darius"></td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/screenshots/rune-lab-pantheon-context.png" alt="Pantheon rune lab with official rune icons"></td>
    <td width="50%"><img src="docs/screenshots/role-icons-on-cards.png" alt="Official League role icons under champ-select cards"></td>
  </tr>
</table>

## Features

- **Champ select** — Worlds-style 5v5 cards, official position icons, ban squares, empty-slot silhouettes, soft motion (honours `prefers-reduced-motion`), click an enemy card to set the lane opponent.
- **Kill line** — live all-in / poke percentages against the actual opponent, including their items and level, plus a pop-out window.
- **Mission brief** — opens at load-in with all-in windows and their spike timings.
- **Coach** — grades Link-logged games against the lab's plan (CS@10, deaths before 14, item/level spikes). A synthetic demo log is bundled so the page is not empty on first open.
- **Labs** — Pantheon (Spear Lab), Ryze (Rune Lab) and Jayce (Hextech Lab): combo math, rune pages, matchup tables, ladder-vs-you overlays.
- **Item sets and runes** — the Link writes them through the LCU.

## Architecture

```mermaid
flowchart LR
  subgraph Client["Your PC"]
    LCU["League Client\nLCU HTTPS"]
    Live["Live Client API\n127.0.0.1:2999"]
    Link["Daddy Panth Link\nPowerShell"]
    Lab["Daddy Panth Lab\nsingle HTML"]
    HUD["Click-through overlay\nWinForms, borderless"]
  end
  LCU -->|"item sets, runes,\nmatch history, session"| Link
  Live -->|"in-game stats"| Link
  Link -->|"/games.js /hud.js /state.js\nlocalhost only"| Lab
  Link --> HUD
  Lab -->|"file:// or local folder"| Lab
```

Everything stays on your machine. The Link never sends data anywhere. It only talks to the League client on localhost and to the lab on localhost.

## How to build and run

### Just open it

A prebuilt, scrubbed demo lives at [`releases/daddy-panth-lab.html`](releases/daddy-panth-lab.html) (produced by the build below). Download the file and open it in a browser. No install.

### Build from source

You need Python 3.10+.

```bash
python3 src/build.py
```

That writes `releases/daddy-panth-lab.html` and refreshes `src/books/*.html` (the per-champion labs the verify suites open directly).

### Use it with League (Windows)

1. In League, set **Video → Window mode → Borderless** (the overlay cannot draw over exclusive Fullscreen).
2. Put `releases/daddy-panth-lab.html` and `link/DaddyPanthLink.ps1` in a folder. The optional [`scripts/Daddy Panth Lab (live).cmd`](scripts/Daddy%20Panth%20Lab%20(live).cmd) launcher opens the lab and starts the Link. If you use it, name the HTML `Daddy Panth Lab v3.html` next to the script, or edit the launcher path.
3. On first run, Windows may prompt you to allow a local script and a local HTTP listener. The Link only binds to localhost.

The Link writes only inside its own folder (`games/`, `accounts.json`, `settings.json`). It does not touch rune pages or item sets except the ones it is asked to apply.

### Run the verify suites

The five suites are the regression bar (163 + 427 + 53 + 27 + 18 checks). You need Python 3.10+, [Playwright](https://playwright.dev/python/) with Chrome, and [PowerShell 7+](https://github.com/PowerShell/PowerShell) on `PATH` (or set `PWSH`) for the Link tests.

```bash
pip install playwright
playwright install chrome
./scripts/verify.sh
```

Windows-only pieces (PowerShell 5.1, `JavaScriptSerializer`, the WinForms overlay) are guarded when the Link script is run under pwsh on Linux; the overlay painting itself is untested off Windows.

## Honest limits

- **Side, first pick, and the pick arrow** in champ select need live Link fields (`st.side`, `st.firstPick`, `st.turn`) that the current Link does not yet send.
- Roles for champs that are not pinned to a lane are estimated from Data Dragon tags and shown with a dashed ring around the official icon.
- Champion, item, spell and rune art load from Riot's Data Dragon CDN, with a square-icon fallback.
- The in-game overlay is click-through and always-on-top, and only works in Borderless or Windowed mode.
- The LCU item-set upload has a size cap; if you have already saved a lot of custom item sets, new ones may not appear in game until some are removed.
- Clicking an enemy card to set the lane opponent is implemented and checked in screenshots; it has not been soak-tested in a long live session.

## What's in this repo

```
src/            Build pipeline, shell and book patches, champ-select CSS/JS
src/base/       Starting HTML the build patches (personal records stripped)
src/books/      Built per-champion labs (reproduced by src/build.py)
data/           Data Dragon tables, official icons, synthetic demo seed
link/           DaddyPanthLink.ps1 — LCU + live-client bridge
verify/         Five verify suites, fixtures, and a mock League client
releases/       Prebuilt single-file lab
docs/           Screenshots
```

## Disclaimer

Daddy Panth Lab isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing League of Legends. League of Legends and Riot Games are trademarks or registered trademarks of Riot Games, Inc. League of Legends © Riot Games, Inc.

See also Riot's [Legal Jibber Jabber](https://www.riotgames.com/en/legal).

Official champion, item, rune and role artwork comes from Riot's Data Dragon and Community Dragon. This project does not include a Riot API key; the live path uses only the local League client APIs.

## License

MIT © 2026 Adam Drury. See [LICENSE](LICENSE).
