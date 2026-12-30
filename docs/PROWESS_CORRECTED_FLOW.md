# PROWESS — Corrected Flow (Draft)

Drafted 30 Dec 2026 from DatingGame.pptx (56 slides).
The deck is an old build: good data, wrong order in places. This draft keeps
the user's design setup — including the playing-cards design — and puts the
flow in the order the game actually plays. Nothing here replaces his design;
graphics, gameplay, animation and immersion improvements sit on top of it.

## What was out of order in the deck

- "CHOOSE Your Gender" repeats after almost every question (slides 5, 9, 13,
  17, 18, 23). It is asked **once**. The repeats are copies, not steps.
- Opt-out quote slides (6, 7, 10, 11, 14, 15, 21, 22) are scattered between
  questions. They belong to the question that caused them, shown on the
  date-choice screen as that date's card is replaced.
- Character profiles (slides 46–55) sit at the end of the deck. In play they
  belong **at the date choice** — tap a card to read the profile before you
  commit, because the pick is one chance only.
- Slides 37–45 are nine identical "Phase 1 Communication" welcome screens —
  one per remaining date. They are placeholders for each date's own scene,
  not nine steps in a row.
- Slide 56 "BUMMER — That card cost…" is the bad-pick result inside the date
  phase. It belongs there, not at the end of the game.
- Slide 3 "Please Exit" is the under-18 result of slide 2, not a title card.
- HOW TO PLAY (slide 1) has no content in the deck. Gap — to be written.

## The Dealer (added 30 Dec 2026 — was missing)

The game is run by **the Dealer**: she welcomes the player, asks the
lifestyle questions, shuffles and deals the date cards, flips the opt-outs,
and hosts the date phase. She is never a date card herself. The bartender
stays a separate character (the one-more-shot save). Generator brief:
DEALER_MD.md.

Correction (user, 30 Dec 2026): the seated figure in the deck's date-scene
slide **is the Dealer** — she sits at the table and guides the player
through the date phase ("Welcome. The first phase is communication…").
The date is present as their card on the table, not as the seated figure.
In the MVP the Dealer's generated dealing pose sits at the table, the
chosen date's card stands beside her, the bubble is labelled by speaker
(Dealer guides, the date asks/reacts, the bartender saves).

Future direction (user, 30 Dec 2026 — "later", not yet): the Dealer becomes
a RAG guide grounded in Iyanla Vanzant dating and marriage material that
can be found (public teachings, interviews, books) — she doesn't just run
the table, she coaches the player on dating from that body of knowledge.

## The corrected flow

### 0. Outside the club, then Title
- The game opens **outside the club** (user, 30 Dec 2026 — the original
  setup): brick exterior, neon PROWESS sign, the club door. ENTER takes
  the player inside.
- The deck's music (Nina Simone, "I Put A Spell On You") starts on the
  ENTER tap — browsers block autoplay, so the tap is what starts it — and
  plays in the background from there, with a mute toggle.
- Inside: PROWESS neon title over the bar. PLAY / HOW TO PLAY. Gold
  "PLAY MINDFULLY" shield, KLEARA studios badge.
- Improvement layer: living bar behind the title — patrons moving, glasses
  catching light — the deck's static bar, animated.

### 1. 18+ gate (slide 2)
- "OVER 18?" YES → continue. NO → "Please Exit" screen (slide 3).

### 2. Choose your gender — once (slides 5/9/13…)
- MALE / FEMALE, with the 3D figure art from the deck.
- The game is male/female dating (user, 30 Dec 2026): a male player is
  dealt the **Queens** to date, a female player the **Kings**. (The MVP
  first dealt the same gender — bug, fixed in v0.7.)

### 3. Lifestyle questions — the elimination round
Asked in this order, each answer removes dates **before** you ever pick:
1. Do you have kids? (slide 4)
2. Do You Smoke? (slide 8)
3. Do You Drink Alcohol? (slide 12)
4. Night owl or early riser? / Does Not Matter (slide 16)

- After each answer, cut to the date-choice table: the affected date's card
  flips over to the badge/opt-out card with their quote
  (e.g. kids → "I really don't want a ready made family…";
  smoking → "Health is a priority for me…").
- Eliminations stack. "2 Dates have opted out!" counter updates (slides
  19/20). "Does Not Matter" eliminates nobody.
- Improvement layer: this is a card mechanic, played as one — cards flip,
  slide out, the deck visibly shrinks. The player feels each answer costing
  them someone.

### 4. Choose your date — one chance (slides 19–25)
- The deck is **shuffled** (added 30 Dec 2026): the date pool is bigger than
  5, and the lifestyle answers filter the pool first. Five survivors are
  dealt face-up — not the same 5 every run.
- Dealt cards are playing cards: Queen of Diamonds for the women, King of
  Spades for the men. The user's original 10 (Sophia, Emily, Jasmine, Mia,
  Aaliyah / Liam, Jaden, Ethan, Dante, Noah) are the founding deck; new
  generator-made cards expand the pool (see CARDS_EXPANSION_MD.md). The
  exact cards he made do not have to be used.
- Tap a card → its full profile (slides 46–55) before committing.
- Pick one. "You only get one chance to choose your date. Choose wisely."
  No re-pick.

### 5. Win Your Date — Phase 1: Communication (slides 26–45)
- Bar table scene with your date. Attraction Meter on screen, 3 champagne
  glasses = lives.
- "Choose a card, but beware; one could cost you a glass" (slide 26):
  each question is presented as cards — pick a card, get a question,
  answer from 4 numbered responses (slides 27, 28 — Sophia's two written
  questions are the template).
- Good answer → attraction rises, date responds warmly (slides 30, 33, 34).
- Weak answer → "Hmm…" reaction (slides 29, 31), lose a glass (slide 32).
- Glasses out → the bartender steps in once: "You get one more shot"
  (slide 36). One save per date, not a refill loop.
- Date opts out → conversation ends (slide 35, Sophia's opt-out is the
  template): card greys out, game over for that run.
- Bad card pick → "BUMMER — That card cost…" (slide 56; deck text is
  truncated — cost rule to confirm).
- Slides 37–45 confirm the design: every date gets this same phase
  structure with their own questions. Only Sophia's are written; the other
  9 dates' questions/reactions are still to be written from their profiles.
- Improvement layer: date reacts with expressions, not text boxes alone;
  meter animates; glasses shatter/drain; bartender save is a scene, not a
  message.

### 6. End of Phase 1 — open in the deck
The deck stops at Communication. Phases beyond it, the win threshold on the
Attraction Meter, and the win/lose endings are not in the slides — they are
design decisions still to make, not order problems.

## Card design — kept, and how it carries the game
- Dates **are** playing cards (Queens/Kings, suits, card frames) — choosing,
  eliminating, and opting out all happen to cards: flip, badge-cover,
  grey-out.
- Question prompts in the date phase are also chosen as cards.
- Shield/badge cards mark eliminations and the Play Mindfully brand.

## Still needed from the user (decisions, not data)
1. HOW TO PLAY content — write it, or Luna drafts it for approval.
2. "BUMMER" cost rule — slide text is cut off in the deck.
3. What comes after Phase 1 Communication — more phases? Win threshold?
4. Bartender save: once per run confirmed? Any limit on replays?
5. Music: keep the Nina Simone track on a public game, or swap it?
