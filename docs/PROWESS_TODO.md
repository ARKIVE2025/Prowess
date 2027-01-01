# PROWESS — To-Do

Open items only. Remove when done; phone verdict stays until D.L. confirms.

## Luna / backend
- [ ] Redeploy `prowessDate` (Cloud Shell) so Groq free-text at CONNECT/COMMIT (v0.98, whole cast except Aces) goes live — until then typed answers fall back to scripted lines
- [ ] Land binary `share.jpg` (1200×630, staged in `assets/reference/prowess-share/`) and swap og/twitter image + dimensions

## Art
- [ ] White-face card art pass: Sophia, Liam, Jasmine, Emily, Mia mismatch painted deck
- [ ] Dealer multi-shots (door/dealing/opt-out/date-toast) — wiring approval from D.L. pending
- [ ] Bartender / background-date character animation — needs sprite art + D.L. approval

## Cleanup
- [ ] Old unreferenced assets (assets-11.js, old Dealer a3/a5/a6, old Valentina a27), dead CSS, build_mvp.py parity

## Systems (future, D.L. direction)
- [x] Admin + data collection built BETA v1.01, admin email wired v1.02 — PENDING: Luna rules deploy from Cloud Shell: `firebase deploy --only firestore:rules --project modals-270fa` (backend/admin/README.md)
- [ ] Chips bigger plan — awaiting D.L.; keep CHIP_RULES extensible

## Phone verdicts owed (D.L.)
- [ ] BETA v1.02 admin: sign in admin.html (allowlist wired), after rules deploy run appears, ban test
- [ ] BETA v1.00 crash save/restore: close mid-date, reopen, RESUME restores beat
- [ ] BETA v0.99 music rotation (3 songs), v0.98 Groq CONNECT/COMMIT after redeploy
- [ ] Faith test, reshuffle, opt-out buttons, sign-in loop fix, install prompt
