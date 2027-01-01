# PROWESS Admin — setup (D.L.)

Built Jan 1 2027. Game syncs signed-in runs to Firestore `prowessRuns`;
admin page is `admin.html` at the game root. Two setup steps remain —
they need D.L.'s Google email + a rules deploy, which Cliff cannot do:

1. **Allowlist email** — put D.L.'s Google email in BOTH:
   - `admin.html` → `ADMIN_EMAILS=['...']`
   - `backend/admin/firestore.rules` → replace `REPLACE_WITH_DL_GOOGLE_EMAIL`
2. **Deploy rules** from Cloud Shell:
   ```
   firebase deploy --only firestore:rules --project modals-270fa
   ```
   (point firebase.json firestore.rules at backend/admin/firestore.rules
   or copy the file to the project root rules path first)

Until rules deploy, run sync + ban check fail soft — game plays normally,
nothing collects. After deploy: players write only their own runs,
admin reads all, bans enforced at login/enter, delete-my-data works.

Admin: https://arkive2025.github.io/Prowess/admin.html
