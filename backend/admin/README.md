# PROWESS Admin — setup (D.L.)

Built Jan 1 2027. Game syncs signed-in runs to Firestore `prowessRuns`;
admin page is `admin.html` at the game root. Admin allowlist is wired
(`mywestin1@gmail.com` in admin.html ADMIN_EMAILS + firestore.rules).

**One step remains — Luna, rules deploy from Cloud Shell:**
```
firebase deploy --only firestore:rules --project modals-270fa
```
(point firebase.json firestore.rules at backend/admin/firestore.rules
or copy the file to the project root rules path first)

Until rules deploy, run sync + ban check fail soft — game plays normally,
nothing collects. After deploy: players write only their own runs,
admin reads all, bans enforced at login/enter, delete-my-data works.

Admin: https://arkive2025.github.io/Prowess/admin.html
