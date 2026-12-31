# PROWESS Date AI — backend (proof: Sophia)

A single Cloud Function, `prowessDate`, that lets a date answer the
player's own words in character. It reuses the XTRIX Firebase project
(**modals-270fa**) and the **existing GROQ_API_KEY secret** — no new key.

- The game sends only: cardId, the question topic, the player's text,
  a short history, and the current attraction.
- The persona lives server-side (`functions/lib/date.js`), keyed by
  cardId. Proof build: **Sophia only** — any other cardId is refused.
- The model (Groq `openai/gpt-oss-20b`) returns `{reply, delta}`.
  Delta is clamped server-side to −20…+50 and again in the game.
  All rules — glasses, bartender save, opt-outs, winning — stay in
  the game code. If the function is down or slow, the game falls back
  to the scripted lines and the date plays exactly as before.
- Guardrails mirror the XTRIX Operator backend: origin allowlist,
  allowlisted payload fields, per-IP + global per-minute limits and
  an 800/day cap (in-memory quota brake), 8s upstream timeout.

## Deploy (D.L., in Cloud Shell — targeted deploy only, never bare)

```sh
git clone https://github.com/ARKIVE2025/Prowess.git   # or git pull
cd Prowess/backend/date/functions && npm install
firebase deploy --only functions:prowessDate --project modals-270fa
```

The function references the GROQ_API_KEY secret that already exists
in this project (from XTRIX) — nothing to re-enter.

After deploy, note the function URL
(`https://prowessdate-…-uc.a.run.app` or the
`…cloudfunctions.net/prowessDate` address Firebase prints) and hand
it to Luna: wiring it into the game is one line
(`PROWESS_AI_URL` in index.html) in a follow-up version. Until then
the shipped game runs scripted-only, unchanged.

## Tests

```sh
cd backend/date && node --test tests/*.test.js
```

Groq is stubbed in tests — no key, no network.
