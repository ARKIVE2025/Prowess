# PROWESS

A dating game of cards and chemistry. You are dealt dates as playing cards —
Queens and Kings — answer the lifestyle questions honestly (every answer can
cost you a date), pick one card, then win your date at the table: draw
question cards, raise the Attraction Meter, and mind your champagne glasses.
The Dealer runs the table and guides you through the game.

**Play:** https://arkive2025.github.io/Prowess/

## Status

v0.15 — PWA web game, full flow playable, installable with an in-game
INSTALL APP button, offline after first load. Split structure: small
`index.html` + art/music in `assets/assets-N.js` (see `CLIFF_NOTES.md`).
title → 18+ gate → choose your gender (male players date the Queens, female
players date the Kings) → lifestyle eliminations → shuffled deal of 5 →
Win Your Date, Phase 1: Communication → Prowess Report.

Deck: 20 date cards (10 Queens, 10 Kings), shuffled every run.

## Files

- `index.html` — the game (small; loads art/music from `assets/assets-N.js`)
- `assets/` — embedded art/music as data strings, split for push limits
- `build_mvp.py` — build source; generates the split structure into `dist/`
- `docs/PROWESS_CORRECTED_FLOW.md` — the corrected game flow and design rules
- `manifest.webmanifest` / `sw.js` / icons (SVG + PNG) — PWA
- `CLIFF_NOTES.md` — coordination notes between Cliff and Luna (append-only)

Copyright © 2026 Donyell Ford. All rights reserved.
