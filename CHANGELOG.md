# Daddy Panth Lab v3 — changelog (Dec 3, 2026, ET)

Daddy Panth Lab v3 is a single HTML app. The v2 math and audit checks are unchanged (163 + 427 still pass). Clash squad mode was dropped.

## v3.3.2 — Official role icons
- Jungle and Support (and Top, Mid, Bottom) under the champ-select cards are now League's official position icons from Riot's rcp-fe-lol-static-assets, pulled via Community Dragon and embedded as inline SVG (currentColor, tinted white/grey). Path data is unchanged; gold fills and the glow stylesheet were dropped.
- Estimated roles keep a dashed ring around the official icon (filled art can't take a dashed stroke). Empty slots use the same icons, dimmed.
- The Draft lane switcher (Top / Mid / Support) and the "lane opponent" labels (head slot and matchup picker) use the same icons.
- Sweep: champion, item, summoner-spell and rune/shard icons were already official (Data Dragon / Community Dragon). Left custom on purpose: the ban slash (CSS overlay), empty-slot silhouette, SpaceX-SI mark, search icons, lab intro crests, brief clock / score rings. No dragon / baron / herald / tower or gold-coin icons were in the UI, and none were added.
- Size 1,039,736 -> 1,041,368 bytes. Link, math, PC-other files untouched. All 5 suites 0 fails.

## v3.3.1 — Broadcast polish
- YOU card: player name and champ label now sit in two separate vertical lanes (no overlap); names ellipsize cleanly (checked with a long summoner name, Fiddlesticks, Aurelion Sol, Nunu & Willump, Renata Glasc).
- Ban squares: desaturated icons cropped past Riot's border, uniform 28px squares on a 4px gap, 1px-crisp slash (red ours / blue theirs), empty ban = hairline outline.
- Scoreboard on the same grid as the cards: top row aligns with the ban row, bottom row (PATCH) with the glyph row; name tag shrinks in 3 steps; no opponent yet shows a muted dash.
- Empty / unpicked slots: dim silhouette card with role label and role glyph.
- Motion (150-300ms, ease-out, no glow/flash, off with prefers-reduced-motion): card slides up when a pick locks, soft fade + rule draw when a card's state or the lane opponent changes, ban reveal, lane-odds count-up, soft hover on enemy cards, bans and picker tiles. Enemy cards are keyboard-focusable (Enter/Space = set lane opponent).
- Layout is CSS/JS inside the shell only. Link, math and books' data untouched. All 5 suites 0 fails.

## v3.3 — Worlds-broadcast champ select
- Draft view: broadcast stage. 5 tall Data Dragon loading-art cards per team, vertical caps names, role glyph under each card, black centre scoreboard (team labels, lane matchup, Last 3 form, lane odds, phase, PATCH from Data Dragon), ban squares above each side. Lane opponent and "YOU" card get a thin top rule (red ours / blue theirs). Enemy cards click to set the lane opponent.
- BLUE/RED SIDE, 1ST PICK and pick arrow show only if the Link sends st.side / st.firstPick / st.turn (it does not yet).
- Picker, quick grid, Coach report head + game log, mission brief use the same cards / name rows.
- Light theme handled (re-inverted art when dimmed).
- Limits: roles of non-pinned champs are estimated from Data Dragon tags (dashed glyph); no coach portrait/sponsor; art loads from the CDN with square-icon fallback.
- Size 1,004,836 -> 1,034,674 bytes. Link, math, PC untouched. All 5 suites 0 fails.

## v3.2 — Official rune icons (Dec 3, 2026, ET)
- The Rune Lab page (Pantheon, Ryze, Jayce) no longer draws letter-abbreviation tiles. Every keystone, minor rune, tree crest and stat shard uses the official icon.
- Icons are embedded as 64px WebP data URIs in `window.RI`, so the single HTML file still works offline. Packed lab blobs stay slim and read `parent.RI` from the shell.
- Sources: Data Dragon 16.23.1 (`runesReforged.json`, images at `https://ddragon.leagueoflegends.com/cdn/img/<icon>`) for trees, keystones and runes. Stat shards are not in Data Dragon; they come from CommunityDragon (`https://raw.communitydragon.org/latest/game/assets/perks/statmods/`).
- Selected runes stay bright with the highlight frame; unselected are dimmed greyscale. Labels stay under the icons. Keystones are larger and circular. Light and dark themes both re-invert the images correctly.
- Build step: `src/rune_icons.py`, applied last in `src/build.py`. Source icons and the URI map live in `data/rune_icons/`.
- File size: 810,319 → 1,004,836 bytes. Verification unchanged: 163 + 427 + verify_v3 53 + link 27 + e2e 18, all 0 fails.

## v3.1 — Pantheon target fix (Dec 3, 2026, ET)
- 19 hand-entered per-champion targets (Sion, Xerath, Azir, Anivia, Veigar, Orianna, Syndra, Lissandra, Locke, Vladimir, Viktor, Qiyana, LeBlanc, Fizz, Akshan, Sylas, Mel, Kassadin, Cassiopeia) had stale base HP/armor. They now match Data Dragon 16.23.1 (= League wiki), patched in `src/data_patches.py`.
- Kill % moved by at most 7.6 pp (mean 1.0 pp) across L6/L11/L16 and three combos. Details are in `verify/v3/tg_delta.json`.
- Patch radar now reports 0 flags and the baseline is saved.

## Coach (new tab in every lab, key G)
- Every game is graded against the lab's own plan. Link games (match + timeline from the League client) score out of 100:
  - deaths before 14:00: 25
  - CS@10 vs the lane opponent: 20
  - gold diff @10: 20
  - first item vs the lab's gold-pace plan: 20
  - level 6 vs plan: 15
- op.gg seed games (end-of-game only) are graded on deaths/10 min, CS/min and KDA. Grades run S/A/B/C/D/F.
- Report card:
  - spike table: items 1–3, levels 6/11/16 and the quest, lab plan vs you, Δ min
  - "Brutally honest" tips
  - gold-diff-by-minute chart with deaths and item marks
  - deaths-by-minute strip with killers
  - CS@10/15 bars vs the opponent and an 8 CS/min bar
  - 4 trend charts (CS/min, deaths, GD@10, first item vs plan) with a 5-game rolling average; click a dot to grade that game
  - game log
- Accounts are auto-detected from the signed-in League client, plus any other account the Link has seen. A per-account filter is shared by every lab. Lane filter. The public tree ships a synthetic demo log so Coach has something to show before you connect the Link.
- Seeded with 32 public op.gg Rift games (pulled Dec 3, 12:38 AM ET). A Link game replaces its op.gg twin (same account, start <5 min apart).

## Ladder vs you
- Overview scatter: blue rings on opponents you've played, W–L from 2 games. The tooltip reads "Ladder X% / You Y% (n games, W–L) · <filter>".
- Keystone and first-item/boots rows show "You X% (W–L, n games)". The keystone note compares your lane WR with the ladder's.
- The mission brief shows ladder vs you for the opponent.

## Live kill line
- In game, the lab runs its own engine against a **live target**: the opponent's real Data Dragon base stats at their live level, plus the HP/armor/MR of the items they hold, plus the same shard-HP assumption as the archetype targets. Your live level and items come from the official live-client data.
- Shown in three places:
  - a card in the live panel (Draft view)
  - a full HUD in the lab
  - an optional pop-out window
- The Link also draws a click-through, always-on-top overlay on the game (Borderless/Windowed only).
- A sanity line compares the live AD/AP with the lab's model.
- Engine change: Pantheon's sim and Ryze/Jayce's `target()` accept a `__live` target. Every existing target is untouched; verify_v3 proves the same numbers give the same result.

## Mission brief (60 s at load-in, or press B)
- All-in windows: the Ignite combo (or main combo) ≥100% from 1–20 min, at the lab's gold/XP pace, against that champion's target (Pantheon) or class archetype (Ryze/Jayce).
- Their spike times (levels 2/3/6/11, first item, quest), your biggest power jumps, and ladder vs you.
- In Draft view it brings the lab up for the brief, then returns to Draft. It's also sent to the overlay. "Brief" toggle in the top bar.

## Daddy Panth Link v3 (`link/DaddyPanthLink-v3.ps1`, separate file; see PUSH.md)
- Account detection: `/lol-summoner/v1/current-summoner`, cached for 15 s; `accounts.json`.
- Logs every finished Rift game (ranked, normal, quickplay, swiftplay, Clash, custom) from the client's match history + timeline into `games\`, tagged with the account.
- Backfills the last 50 games per account once. ARAM and other maps are skipped.
- The lane opponent comes from the live tag, then timeline position, then the lane label. The client's lane labels are often wrong.
- New endpoints, both ignored when called from a web page:
  - `/games.js`
  - `/hud.js`
- `choose.js?hud=0|1`
- Korean names are decoded as UTF-8 even when the client sends no charset.

## Patch radar (`src/v3/patch_radar.py`; see RADAR.md)
- Diffs Data Dragon, wiki base stats and every ability page, the engine item tables, Pantheon's targets and lolalytics.
- `--apply` rebuilds and re-verifies.
- No routine was created.

# Daddy Panth Lab v2 — changelog (Dec 2, 2026, ET)

## v2.1 — dark showpiece (Dec 2, 2026)
- **True-black theme is now the default.** The background is #000, panels are near-black, the type is off-white, with one blue accent (#5b9dff) and one hot accent (#ff5c35) for keystones and kill lines. Inter Tight and Geist Mono throughout. The old navy/gold palette is remapped automatically, and champion colors become the single accent.
- **Optional light mode, off by default:** the "Dark/Light" button in the top bar, or the L key. It inverts the black theme and re-inverts pictures. The choice is saved, and it applies to the shell and all three labs.
- **New Overview tab in every lab** (first in the nav; the default tab stays Matchups for champ select and Link):
  - Hero: Data Dragon splash with gradient mask, grid and mouse parallax; huge name; 8 telemetry readouts (WR, games, pick, ban, tier, your record, level cap, main combo at cap).
  - Damage vs level 1–20: every combo, live from the lab's own engine and your Combo-lab build. The top quest marker and "top only after quest" band (19–20) and the mid cap at 18 are drawn. The hover crosshair shows the per-combo % and damage plus the armor/MR math. Use ← → to step the level.
  - Stacked damage breakdown at any level: abilities / autos / keystone / runes / items / Ignite, with hover per source and a kill tick.
  - Matchup scatter: WR vs games (log scale), dot size = games, under 200 games dashed. Hover shows the 95% margin; click opens the matchup.
  - Keystone bars with rune icons (pick, games, WR vs average). First items, boots and cores with item icons.
  - Power curve by minute: your build bought in order at the lab's gold pace, item buy markers, a level step line and the quest marker.
- **Combo lab burn-down gauge:** an animated ring of the target's HP segmented by damage source, an overkill ring, a hit-by-hit HP bar and the armor/MR formula lines. It updates with every click.
- **Keyboard:** O Overview · M Matchups · C Combo lab · K Kit · D 26.23 data · [ ] tabs · ← → level · L light/dark · ? help · Ctrl K palette (restyled). Tab transitions are smooth and fully disabled under prefers-reduced-motion.
- **Draft board:** the champion splash sits behind the head card; layout fills 1920 wide and still works at 1366.
- **Quest timing ASSUMPTION changed:** role quests now finish at 12:25 top / 14:05 mid, 2 minutes before the passive-XP-only times (14:25 / 16:05), because CS, plates and takedowns usually finish them 1–3 minutes early. This is stated in each lab's data tab.
- **Cleanups:** Diamond+ prose that described Emerald+ data is fixed in all labs (lane-choice tie, mid-vs-top table, the Stormraider "best page" lines, Ryze rule 1 and ladder text, Jayce headline card and ladder text). The Pantheon support ADC table is on 26.23 (n≥100). The gold-pace note says it is a Diamond-sample pace. Item/rune stats that op.gg or lolalytics label Diamond+ keep that label.
- **Not recomputed:** Pantheon's precomputed matchup plans / optimizer cards (EC, OPT, RUNES_OPT, poke table) come from an optimizer that is not in the file. Card burst numbers are already live sim, but the plan picks themselves are unchanged.
- **Verification:** the 163 original checks pass, plus 427 new chart-vs-lab checks with 0 fails. There are zero console errors.


The original `Daddy Panth Lab.html` is untouched. v2 is a separate file with the same Link hooks.

## Visual
- Light, minimal theme in the style of the SpaceX SI site: off-white #f4f5f6 background, white square panels, near-black type, one blue accent (#0055ff), thin hairlines, Inter Tight and Geist Mono. No SpaceX marks.
- Removed the gamer styling: glows, gradients on buttons, the Cinzel/Barlow display fonts, and the dark translucent overlays. Champion colors are remapped so they read on a light background. Data Dragon art is kept.
- New "26.23 data" tab in each lab: KPIs, runes, spells, boots, first items, skill order and matchups, each with tier, date and sample size. Samples under 200 games are flagged.

## Math (all labs)
- Runes scale to level 18 and stop there (Conqueror, Electrocute, Comet, Aery, shard HP, Sudden Impact, Ignite).
- Level model: top goes to 20 after its quest (+600 XP, then 11% more XP). Mid caps at 18; its quest gives +8% bonus AD/AP and tier-3 boots. Minute sliders go to 40–45.
- Berserker's attack speed corrected to 30%.

## Pantheon
- Absolute Focus ×0.55, Q base 240, W gets the +0.4%-per-100-bonus-HP term, E channel is 100% AD.
- Lane selector in the combo lab. The mid quest is applied.

## Ryze
- Kit text updated to the 26.21 values. Absolute Focus AP minimum is now 3. Quest timing fixed.
- 26.23/26.24 toggle (26.23 is the default) switches the Q/E AP ratios.
- Target HP now uses level-18 shard scaling.

## Jayce
- Lethality is now flat (it was being scaled), and the Kit/lethality text was fixed. Attack speed growth is correct.
- Shock Blast shred is modeled (applied after the next cannon auto). Dominik's caps at 1,500 HP difference.
- EHP now includes hammer-stance resists. Assumptions are listed on the data tab.

## Data
- lolalytics Emerald+ patch 26.23, pulled Dec 2, 2026: matchup tables for all labs (Ryze/Jayce rows with n≥100, sorted by WR), headline WR/pick/ban/tier, and builds.
- The "thin sample" flag now triggers under 200 games.
- Matchup notes now open with the 26.23 numbers. Notes that conflicted (Jayce vs Ryze mid) were rewritten.
