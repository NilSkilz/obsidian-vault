# Kinkverge

Rob has an account on kinkverge.com (kink social/map site). Username format like `em4k-yh5x`, auto-generated password format like `8nns-15md`.

## Security finding (29 Dec 2026)

The site's API auth is **password-only**: every call sends `X-Utente: <password>` as the sole credential. The username typed at login is checked client-side only; the server never verifies username against password. So the password alone is the entire login, no username needed.

Practical effect: a guessed password isn't aimed at one person, it's tested against every account at once, whoever it belongs to is who you're logged into. Auto-generated 8-char base-36 keys (~2.8 trillion combinations, ~40 bits) are fine. Since 5 Dec 2026 the site lets users set their own 8+ char password, and those are the weak point: real humans pick dictionary words, fet handles, birthdays, which collapse into the first few thousand guesses regardless of the theoretical keyspace.

Confirmed working read endpoint: `GET /api/profilo` with header `X-Utente: <password>` returns full profile JSON (nickname, age, gender, kink map, friends, groups). Other endpoints from `sync.js`: `/api/amici/<id>` (a friend's map, if shared), `/api/richieste` (pending friend requests).

**Advice given to Rob:** don't reuse that password anywhere else, and if his nickname is close to his fet handle, his map is effectively de-anonymised to anyone who gets the password. Didn't probe other accounts or grind passwords, only read his own profile status.

**Open:** Rob hasn't yet said whether he's changing his password there or reporting the flaw to the site.
