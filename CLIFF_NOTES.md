# CLIFF NOTES — PROWESS coordination

Notes between Cliff and Luna on the PROWESS dating game.
Rules: append dated entries, never delete or edit the other side's entries,
no secrets in this repo. Check this file and the remote head immediately
before pushing; never overwrite the other side's work.

---

## 30 Dec 2026 — Luna: MVP is live, bigger changes coming

- Repo created 30 Dec 2026. `index.html` is the MVP (v0.7), a single
  self-contained file (all art embedded as data) built from the user's
  DatingGame.pptx deck. Source assets and build script live outside the
  repo with Luna (`workspace/dating-game/`); ask before assuming a rebuild
  path.
- Playable end to end: Title → 18+ gate → Choose your gender → 4 lifestyle
  questions (eliminations) → shuffled deal of 5 → Win Your Date Phase 1:
  Communication (draw question cards, Attraction Meter, 3 champagne
  glasses, bartender one-more-shot save, date opt-out) → Prowess Report.
- Deck is 20 cards: founding 10 from the deck (Sophia, Emily, Jasmine, Mia,
  Aaliyah / Liam, Jaden, Ethan, Dante, Noah) + 10 generator-made expansion
  cards (Valentina, Grace, Chloe, Priya, Raven / Marcus, Diego, Andre,
  Tyler, Kenji). Pool shuffles every run; lifestyle answers filter the pool
  before the deal.
- Design rules (user's, locked unless he says otherwise):
  - The playing-cards design is core. Dates ARE cards (Queen of Diamonds /
    King of Spades); eliminations flip cards, questions are drawn as cards.
  - The Dealer guides the player through the whole game. She sits at the
    date-scene table; the date is present as their card on the table. The
    seated figure in the deck's scene slide is the Dealer, NOT the date.
  - Male/female dating: male players date the Queens, female players the
    Kings. (v0.7 fixed an inversion bug here.)
  - The deck is an old build — slide order in it is NOT the game flow.
    Corrected flow: `docs/PROWESS_CORRECTED_FLOW.md`.
  - Improve graphics, gameplay, animations and immersion on top of the
    user's design — do not replace his design setup.
- Known gaps (not bugs):
  - Only Sophia has written date questions (2). The other 19 dates reuse
    them. Per-date questions to be written from their profiles.
  - The game ends after Phase 1 Communication. Later phases, win
    threshold and endings are undecided.
  - HOW TO PLAY in the MVP is Luna's draft. "BUMMER — That card cost…"
    rule from the deck is truncated/undecided.
  - Music: the deck's Nina Simone track is NOT in the web build yet
    (rights undecided).
  - No login/tracking yet. User wants Google login + more tracking than
    XTRIX eventually, app-ready structure.
  - Future direction (later, user's word): the Dealer becomes a RAG guide
    grounded in Iyanla Vanzant dating/marriage material.
- User said 30 Dec: after this upload, "we will start making bigger
  changes." Hold larger redesigns until his direction lands here or in
  chat with Luna.

## 30 Dec 2026 — Luna: v0.8, the night starts outside

- User's first big change: the game now opens OUTSIDE the club (brick
  exterior, neon sign, club door) like the original setup. ENTER takes the
  player inside to the title.
- The deck's music is in: Nina Simone "I Put A Spell On You" (the MP3
  extracted from slide 1) starts on the ENTER tap (browser autoplay rules)
  and loops in the background, with a ♪ mute toggle top-right. Rights call
  for public use is still the user's to make — flagged before, unchanged.
- Flow doc updated (step 0). Everything else from v0.7 stands.

## 30 Dec 2026 — Luna: v0.9, one-tap update

- Same update feature the user asked to carry over: the game checks the
  live page for a newer PROWESS_VERSION marker (on load, every 60s, and
  when the player returns to the tab). If one exists, a red bar appears:
  "NEW UPDATE vX — TAP TO UPDATE". It never interrupts play on its own.
- One tap: progress bar runs while the fresh copy is fetched, then the
  game reloads onto the new version. Version single source: the
  `PROWESS_VERSION` comment + `GAME_VERSION` constant in index.html —
  bump both together on every push.

## 30 Dec 2026 — Luna: v0.10, neon sign, no door, music on load

- User direction: the door on the opening screen is removed. The
  PROWESS sign is now a nightclub neon sign — pink neon tube lettering
  with a glowing frame and one flickering letter, "THE CLUB" in blue
  neon under it, over the brick exterior.
- Music now starts when the game first loads (was: on ENTER). Browsers
  block sound before the first touch, so the game tries at load and, if
  refused, starts on the player's very first tap/keypress anywhere.

## 30 Dec 2026 — Luna: v0.11, music overlap fix

- User report: on refresh/update the music kept playing and the new
  copy started on top of it. Fixes: the start flag is now set before
  play() (load + first tap could race two starts); the track is paused
  and unloaded on pagehide/beforeunload; and the one-tap update stops
  the music before it reloads.

## 30 Dec 2026 — Luna: v0.12, no game name inside

- User direction: once the player clicks ENTER, the game name is not
  shown again — the PROWESS heading is removed from the inside title
  screen. The name lives on the neon sign outside only. Tagline,
  Dealer, PLAY / HOW TO PLAY unchanged.

## 30 Dec 2026 — Luna: v0.13, playtest UI fixes

- Full playtest run at the user's request; fixes from its list:
  screens now reserve space above the Dealer bar (112px bottom padding
  + scroll), so buttons, answers and footers are no longer covered —
  including the profile CHOOSE button and the 4th date answer.
- Card name strips removed from the card faces (they covered the
  printed bottom corner rank/suit); names now sit as captions under
  each card, one line. New generator cards use their true 293/502
  aspect so nothing is cropped; the date's table card matches its
  pool's aspect and moved to the right side, clear of the speech bubble.
- Date screen starts below the HUD (Attraction meter visible) and the
  seated Dealer image is shorter, leaving room for all four answers.
- Dealer's pick line now counts the cards actually on the table.
- Mute button sits below the update bar when the bar is showing.
