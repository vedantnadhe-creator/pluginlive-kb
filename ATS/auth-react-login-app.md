# auth-react — the shared sign-in app

`auth-react` is the Create React App that serves the single sign-in page for the
platform: `auth.pluginlive.com` (PROD), `auth.uat.pluginlive.com` (UAT),
`auth.dev.pluginlive.com` (DEV). Every portal (admin, corporate, institute,
student) bounces unauthenticated users here and back via
`REACT_APP_AUTH_PAGE_URL`.

Runtime per env:

| Env | How it runs | Deploy |
|-----|-------------|--------|
| DEV | `auth-react.service` (systemd), build served from the checkout's `build/` | push to `Development`; GitHub Actions self-hosted runner builds + restarts the unit |
| UAT | container `authreact` from image `auth-react:frontend`, port 3000 | `./auto_deploy.sh auth-react UAT` on the UAT box (builds in Docker with `.env.uat`) |
| PROD | K8s `deployment/auth-react` in namespace `frontend` | `~/autodeploy.sh auth-react <release-branch>` on `140.245.25.134` (copies `repositories/envs/ui/auth-react.env` → `.env.prod`, buildx, push to OCIR, `kubectl set image`) |

Its `.env.uat` is untracked on the UAT box — see
`Infrastructure/uat-deploy-traps.md`.

## No PWA install prompt (2026-09-02)

The repo still ships the **stock CRA `public/manifest.json`** — that is why the
Chrome install dialog said *"Create React App Sample"* with the React logo.

Chrome treated the sign-in page as an installable PWA purely because that
manifest had `"display": "standalone"`; there is no service worker and no
`beforeinstallprompt` handler anywhere in the app. Users on `auth.pluginlive.com`
got an "Install app" dialog (and the omnibox Install button) over the login card.

Fix: `public/manifest.json` → `"display": "browser"`. That drops the page out of
Chrome's installability criteria, so the dialog and the omnibox button are gone,
while the manifest is still there for icons/theme colour. Applied on **DEV, UAT and PROD on
2026-09-02.** PROD ships from `release-v1.35` (auth-react's PROD line; the repo
has no newer release branch) via `~/autodeploy.sh auth-react release-v1.35` on
the prod box → image `pl-auth-react:2026-09-02-11-02-13-release-v1.35`.

Verify after a deploy:

```bash
curl -s https://auth.uat.pluginlive.com/manifest.json | grep -o '"display": *"[a-z]*"'
curl -s https://auth.pluginlive.com/manifest.json     | grep -o '"display": *"[a-z]*"'
# must print "display": "browser"
```

Anyone who already installed the PWA keeps their installed copy — the manifest
change only stops new install prompts.

Note the manifest `name`/`short_name` are still the CRA defaults ("Create React
App Sample" / "React App"). They are no longer user-visible now that the install
dialog cannot open, but they are worth renaming if the app is ever made
installable on purpose.

## Password reset revokes the temporary password (2026-09-16, DEV+UAT)

`user_management.users` carries two credentials: `password` (sha256) and
`temp_password` (the encrypted invite/temporary password that corporate invites
and admin "temporary password" flows mint). Sign-in accepts either. Forgot-password
and change-password in `user-management-node` (`app/handlers/user.js`) used to
write only `password`, so the **old temporary password kept working after a
reset** — the candidate could log in with both. Both handlers now also null
`temp_password`. Covered by `test/handlers/passwordReset.spec.js` (reset → old
temp password refused, new password accepted).

## Session lifetime: 2-day access token + 30-day refresh cookie (2026-09-22 DEV, 2026-09-23 UAT)

Portal access tokens used to last **12 hours** with no way to renew — everyone
was signed out mid-day. (`LOGIN_TOKEN_EXPIRES_IN=43200000` reads as a *string*,
which `jsonwebtoken` parses as **milliseconds**, not the ~500 days a bare number
would mean.) Access tokens are now **2 days** and renew silently from a
**30-day refresh token**.

`user-management-node` is the only issuer; corporate/institute/student/admin-node
still just `jwt.verify` the access token and needed no change.

**Server** (`user-management-node`)

- `app/services/refreshToken.js` — 48 random bytes, stored only as a **SHA-256
  hash** in `user_management.refresh_tokens`, 30-day expiry.
- `POST /user/token/refresh` — authenticated *by the cookie only*. Rotates:
  the presented token is revoked and a replacement issued, and a new access
  token is returned in `data.token`.
- **Rotation safety.** A replay within 60s is treated as the two-tabs race and
  allowed (both tabs refreshed at once). A replay *after* that window means the
  token leaked, so **every session for that user is revoked**. Explicit
  revocation also back-dates `expires_at`, so a revoked token can never slip
  through the grace window.
- Revoked on sign-out (`POST /users/signout`, cookie forwarded), password reset
  and password change.
- The cookie `pl_refresh_token` is **httpOnly, Secure, SameSite=Lax**, scoped to
  the parent domain (`.uat.pluginlive.com`, `.pluginlive.com`) so every portal
  sub-domain sends it. `REFRESH_COOKIE_DOMAIN` defaults to the parent of
  `AUTH_FE_BASE_URL`.
- CORS changed from a blanket `origin: '*'` to a delegator: our own sub-domains
  (and localhost) get `credentials: true`; every other origin keeps the old
  wildcard, credential-less access.

**Clients**

- v1 webpack apps (`auth-react`, corporate/admin/institute/student-react,
  `Assessment-React`): `src/utils/sessionRefresh.js`, installed on every axios
  instance by `initApiServices.js`. It refreshes proactively when the token has
  <5 min left, and once more on a 401 before retrying the request. Invite-scoped
  candidate JWTs are deliberately left alone. `auth-react` needed
  `withCredentials: true` or the browser discards the sign-in `Set-Cookie`.
  The refresh POST must carry an **object** body (`{}`), never `null`: axios
  0.27 labels a null body `application/x-www-form-urlencoded`, which Fastify has
  no parser for, so the endpoint answered **415 before the handler ran** and the
  portal — which treats any refresh failure as "session over" — cleared the
  session and bounced the user to sign-in. Every v1 portal was affected until
  the first renewal after the 2026-09-23 fix; the v2 BFF routes never were,
  because `fetch` with no body sends no Content-Type at all.
- v2 Next apps (corporate/admin/institute/assessment-react-v2): the browser
  cannot reach `api-auth` with credentials, so a BFF route
  `POST <basePath>/api/auth/refresh` forwards the cookie server-side and relays
  the rotated `Set-Cookie` back. `lib/sessionRefresh.ts` runs it on mount, on tab
  focus and every 5 minutes; the new token is written to **both**
  `localStorage.token` and the redux-persist `auth` slice, because v1 reads the
  latter.
- **v2 401 handling (corporate/institute/admin v2, DEV+UAT 2026-10-15, PROD
  pending):** `installAuthFetch()` in `lib/sessionRefresh.ts` wraps
  `window.fetch` at import (not in an effect — child effects run before
  AppShell's). Every BFF call carrying the portal `Bearer` token (i.e. built
  with `authHeaders()`) renews the token first if it has <5 min left, and on a
  401 refreshes once and retries. If the refresh fails for any reason the
  session is cleared and the user goes to `NEXT_PUBLIC_LOGIN_URL`. A 401 that
  survives a successful refresh is returned to the caller (a permission error,
  not a logout). Calls with no / a foreign Authorization header pass through.
  Before this, the timer was the only renewal path, so PROD corp v2 logged
  `jwt expired` 401s on `/assessments/v2/usage` and `/users/v2/me/access` and
  pages failed silently instead of renewing or logging out.
  - Test: `institute-react-v2/src/lib/sessionRefresh.test.ts` (Node ≥ 22).
    E2E: log in via auth UI, then reload `/v2/...` with (a) a forged-signature
    copy of the token → expect 401 → `/api/auth/refresh` 200 → retry 200;
    (b) an `exp`-in-the-past copy → refresh before any call; (c) cookies
    cleared → redirect to auth. Seed the token with `addInitScript` on the v2
    URL — visiting a v1 route first bounces to sign-in and wipes `localStorage`.
  - (a) only exercises the 401 path on **corporate** v2: institute v2's BFF
    decodes the JWT without verifying it and calls institute-node
    `/institutes/dashboard/v2/*`, which are public routes, and admin v2
    `/api/assessments` also returned 200 for a forged signature (known
    security gap, 2026-10-15, unfixed).
- **Admin check-out** (`/api/checkout`) relays `portalSignin`'s `Set-Cookie`.
  Without that, the refresh cookie still belongs to the corporate/institute
  session and the next refresh silently resurrects the identity the admin just
  left.

**Operational notes**

- Schema: `DB-Scripts/Auth Refresh Tokens/20260922T093156Z__auth_refresh_tokens.sql`
  (DEV + UAT applied; PROD pending).
- Each env's UMS env file must carry `LOGIN_TOKEN_EXPIRES_IN=2d` — the code only
  falls back to `2d` when the variable is **absent**, so an env still holding
  `43200000` keeps 12-hour tokens even with the new build. PROD's value lives in
  the `auth-api-config` ConfigMap and is still 12h.
- `@fastify/cookie` was added, so the UMS image must be rebuilt, not restarted.
- On the deploy itself, everyone signed in beforehand has no refresh cookie:
  their current token runs out its clock, the first refresh 401s and they get one
  clean redirect to the login page. This happens once per rollout.

Verify after a deploy:

```bash
curl -s -o /dev/null -w '%{http_code}\n' -X POST \
  https://api-auth.uat.pluginlive.com/user/token/refresh    # 401 = route is live
# 415 instead of 401 means the caller sent a Content-Type the service cannot
# parse (urlencoded); the route only accepts application/json or no body:
curl -s -o /dev/null -w '%{http_code}\n' -X POST \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  https://api-auth.uat.pluginlive.com/user/token/refresh    # 415 by design
# sign in, then check the token really lasts 2 days:
#   the redirectLink's ?token= payload should have exp - iat == 172800
```

## Already signed in? The sign-in page skips the form (2026-11-17, DEV on / UAT off / PROD pending)

Opening the auth URL (or any app in a new tab with no local token, which bounces
to the auth URL) while this browser already has a live session goes straight to
the user's app, with no login form.

- **How:** on load (unless `?code=` from Google is present) `src/pages/login.js` calls
  `POST /user/session/resume` with credentials and a **5 s timeout**. The
  `pl_refresh_token` cookie is on the parent domain (`.dev.` / `.uat.` /
  `.pluginlive.com`), so a session started in any app is visible here.
  - 200 → `{ redirectLink }` (same hand-off link a fresh sign-in returns:
    `getLoginUrl(journey, access_level)` + `withLoginToken`) → `location.replace`.
  - anything else (no/expired cookie, flag off, timeout) → normal form.
- **Backend** (`user-management-node`): `exports.resumeSession` in
  `app/handlers/user.js`; it shares `rotateSessionUser` with `/user/token/refresh`, so
  the call rotates the cookie (same 60 s two-tab grace applies).
- **Per-env switch:** `SESSION_RESUME_ENABLED=true` in the UMS env. When unset, the
  endpoint returns **404 "Session resume is disabled."** and the page shows the form.
  - DEV: **on** (`.env.dev`).
  - UAT: **off by design.** Testers must be able to sign in as a different user
    without logging out. Code is deployed (UMS `b046d3e`, auth-react `37ea0d0`
    UAT port for the older UAT login UI).
  - PROD: intended **on**. Not shipped yet. Before enabling, confirm
    `REFRESH_COOKIE_DOMAIN` resolves to `.pluginlive.com`.
- **Logout must clear the cookie,** or a logged-out user is bounced straight back in.
  Legacy apps send `users/signout` with `withCredentials`. The v2 Next apps forward the
  browser `Cookie` header through `/api/logout`. On Development all apps do;
  the 2026-11-17 UAT checkouts of admin/corporate-react-v2 did not yet.
  The app must **wait for** `users/signout` before navigating: student-react used to
  redirect first, which cancelled the call, so the cookie survived and resume signed the
  student straight back in (QA 2026-12-02). Fixed 2026-12-08 (student-react DEV `bee9c338`,
  UAT `4c6f183e`): Logout and the idle logout await sign-out; the roleMetrics count no
  longer blocks it.
- **Limit:** with it on, switching user means logging out first. The multi-account
  `mat` token is not re-issued on resume, so the account switcher only appears
  after a password sign-in.
- **Verify:**
  ```bash
  curl -s -X POST https://api-auth.<env>.pluginlive.com/user/session/resume \
    -H 'Content-Type: application/json' -d '{}'
  # 404 "Session resume is disabled." = flag off (UAT); 401 "Refresh token missing" = on
  ```

## Sign in with a one-time code — email or mobile (2026-11-17, DEV + UAT, PROD pending)

The sign-in page (auth.<env>.pluginlive.com) now starts with **"Email or mobile number" → Send code → 6-digit
code → Sign In**. The answer is the same as a password sign-in: straight to the person's app, or **"Choose an
account"** when the email/mobile has several accounts — including the **LMS** (lmsv2) account, labelled "LMS".
"Sign in with a password instead" keeps the old email + password form.
The typed email is kept when switching between the two forms (2026-12-10: DEV, UAT `22e872c`, PROD `407a7a0` from `v2-hotfix-20261210`); before that it was wiped.
A mobile number is not carried over, because password sign-in takes an email only.
**PROD releases: branch from `v2-hotfix-20261210` (live), not `v2-release`, which still lacks the redesigned sign-in page.**

**PluginLive admins never get the LMS admin entry (2026-11-19, DEV `55f8e73`, UAT `bfd8914`):** in `finishSignIn`,
an LMS account with `surface = "admin"` is dropped when the person also has a PluginLive admin account — they open
the LMS from the admin menu's **LMS** tab instead (`POST /user/lms/handoff`). Admins given LMS access from Users are
no longer added to the list either (the old `lmsProvider.issue(email)` fallback is gone). LMS **candidate** accounts
still join "Choose an account" for people with no PluginLive student account, and LMS-only people still go straight to the LMS.

**Students get an LMS tab too (2026-11-30, DEV + UAT, PROD not deployed).** The rule is now "drop the LMS account
when the person's PluginLive account of the same kind has an LMS tab": an LMS **candidate** account is dropped for
a PluginLive **student** (same email), who signs straight in to student-react and opens the LMS from its **LMS**
tab. Who is what is decided by `lmsSurfaceFor(user)` in `app/handlers/user.js`: a real `student_id` (not the
`"OAuth User"` placeholder) → candidate, checked **first**; otherwise `admin_role_id` → admin; else none.
`admin_role_id` alone does **not** mean "PluginLive admin" — every account carries its role there (≈37k students
have the student role in it), which is why students are checked first.

| Student is… | Result |
|---|---|
| only on PluginLive | student-react, no LMS tab |
| on PluginLive **and** an LMS candidate (same email) | student-react with an **LMS** tab (top navigation, after Assessments); no "Choose an account" |
| only an LMS candidate | straight to `<LMS candidate URL>/oauth/callback` (unchanged) |
| an LMS candidate whose PluginLive student account's college has **no ATS subscription, or no college at all** (Tally / role-apply candidates given training through the ATS) | straight to the LMS, like LMS-only (2026-12-03, DEV `630deab`, UAT `d4b1bf2`) |

**LMS learners: the student portal only for ATS colleges (2026-12-03, replaces the same-day "never activated"
rule `151db74`/`f5eb963`).** Real ATS-assigned learners on UAT were Tally-form candidates with **no college**,
`is_corporate = false` (a Tally push flips corporate leads to false, see `Infrastructure/form-data-normalization.md`)
and `current_state 2`, so neither `is_corporate` nor "never activated" identified them. In `finishSignIn`, when the
LMS answered with a **candidate** account, each PluginLive student account is kept only if its college
(`instituteCampusId` from the student-node record already fetched) has an ATS subscription:
`institute.institute_subscription.accessLevel` **1 (ATS) or 3 (ATS + Assessment)**, read through institute-node
`GET /institutes/instituteCampus/:id` (`instituteSubscription.accessLevel`, 5 s timeout, helper `collegeHasAts`).
No college → not ATS. If institute-node cannot answer, the student is kept (today's landing). People **without** an
LMS account are never affected (UAT 12-03: applying it to everyone would have moved ~27k portal students).
So: ATS-college student + LMS → portal + LMS tab (a never-activated one gets the activation page first);
non-ATS / no-college student + LMS → LMS. Activation stays possible through the public
`https://student.<env>.pluginlive.com/onboarding/activate/<studentId>` link. Tests: `test/handlers/signInOtp.spec.js`.
Note: if the LMS lookup itself times out (4 s, `LMS account source unavailable`), sign-in treats the person as
having no LMS account and they land in the portal (seen on an overloaded DEV box 12-03).
UAT QA accounts (code sign-in, codes to Ravi's inbox): `ravi.kotadiya+ltd207tally@pluginlive.com` (no college +
LMS → LMS), `ravi.kotadiya+lt725enew@pluginlive.com` (ATS college, never activated + LMS → activation, then portal + tab).

- `GET /user/lms/access` → `{ hasAccess }` and `POST /user/lms/handoff` → `{ redirectLink }` serve admins **and**
  students; corporate / institute users get `hasAccess:false` / 403. Matching is by **email only** (a PluginLive
  student's mobile is not proven). `lmsProvider.issue(email, surface)` / `check(emails, surface)` pass
  `surface: "admin" | "candidate"` to the LMS (`pluginlive-oauth`, see `Infrastructure/lmsv2.md`).
- student-react: `src/modules/Page/Components/Partials/useLmsTab.js` (cached in `sessionStorage.studentLmsAccess`,
  the click posts `/user/lms/handoff` and leaves for the link) + `TopNavigation.js` + `components/icons/LmsIcon.js`.
- Commits: user-management-node DEV `2b0c90d` + `b856d83`, UAT `03b69d2` + `4bd3f3f`; student-react DEV `841d7060`,
  UAT `3adf2385`; lmsv2 DEV `579a13b72`, UAT `708655f6e`. Tests: `test/handlers/signInOtp.spec.js` ("LMS tab access
  and hand-off"), `test/services/lmsProvider.spec.js`.
- **UAT QA accounts (password sign-in, "Sign in with a password instead"; password with the QA team):**
  `qa.lmstab.both@pluginlive.com` (PluginLive student + LMS student → student-react with the LMS tab),
  `qa.lmstab.plonly@pluginlive.com` (PluginLive student only → no tab), `qa.lmstab.lmsonly@pluginlive.com` (LMS student
  only → straight to the LMS). The two PluginLive students are clones of an onboarded UAT student (MBA, campus "demo
  replica naralkar"); every LMS row carries `metadata.source = "qa-student-lms-tab"`. The mailboxes do not exist, so
  the one-time code cannot be received: use the password. **For code sign-in** (codes go to Ravi's inbox):
  `ravi.kotadiya+lt7d03both@pluginlive.com` (both → tab), `ravi.kotadiya+lt7d03pl@pluginlive.com` (PluginLive only),
  `ravi.kotadiya+lt7d03lms@pluginlive.com` (LMS only); the first two also take the same QA password. Also used once in testing: UAT
  `ravi.kotadiya+tnar100@pluginlive.com` (an LMS row was added for it), DEV `prabha+001feb19o1@pluginlive.com` (both),
  `blesston.samuel+10092@pluginlive.com` (PluginLive only).
  A student who has not finished PluginLive onboarding lands on `/onboarding/activate`, where the navigation (and
  the tab) is not shown yet.

| Piece | Where |
|---|---|
| Screen | auth-react `src/components/CodeSignIn.js` (+ `pages/login.js` toggle). DEV `0e2c159`; UAT `95a3cbd` (UAT now carries the same tree as Development, see below). |
| API | user-management-node `POST /user/signin/otp/request { identifier }` and `POST /user/signin/otp/verify { identifier, otp }` (DEV `5b51e1b`, UAT `56ff22b`). After the code, `finishSignIn` — the same code a correct password runs (student-record check, LMS account, single account → redirect + refresh cookie, several → sessionToken + accounts). Verify is audited like `/user/signin` (`AUTH_SIGNED_IN` / `AUTH_SIGN_IN_FAILED`). |
| Code rules | `app/services/otpService.js`, shared with the assessment / AI-interview invite code: 6 random digits, only an HMAC stored, 5-minute expiry, 30 s between codes, 5 tries per code counted atomically, single use. Sign-in codes also have **5 per hour and 10 per day per email/mobile**; an optional per-network cap is off unless `LOGIN_OTP_MAX_PER_NETWORK_HOUR` is set. |
| Storage | `user_management.assessment_invite_otps` with `purpose = 'login'` (`'invite'` for invite codes) and `network_hash`. DB-Scripts `Central OTP Sign-in/20261117T092054Z__otp_purpose_for_login_codes.sql` (DEV + UAT applied, PROD pending). The identifier key is the lower-cased email, or `mobile:<10 digits>`. |
| Delivery | Email identifier → email. Mobile identifier → SMS (MSG91 OTP template) when `SMS_ENABLED=true` (it is on UAT); with SMS off, the code goes to the account's email only when that number belongs to exactly one email, otherwise "sign in with your email". Mobile matching covers every stored phone form (encrypted or plain, with or without +91). |
| Password switch | `LOGIN_PASSWORD_ENABLED=false` in user-management-node `.env.<env>` makes `/user/signin` answer 403 and the page falls back to the code. Unset = password still works (both envs today). |

**Known trade-off:** like the password form, the request step says "No account found for …" for an unknown
email/mobile (account existence is visible). Kept for usability; the hourly/daily caps limit probing.

**Test accounts (DEV and UAT, same set-up):** `ravi.kotadiya+pl.only@pluginlive.com` (PluginLive admin only →
admin portal), `ravi.kotadiya+lms.both@pluginlive.com` (PluginLive admin + LMS admin → admin portal; LMS via the LMS tab),
`ravi.kotadiya+lms.only@pluginlive.com` (LMS admin only → LMS). Codes arrive in Ravi's inbox (plus-addressing).

## Redesigned sign-in pages on UAT (2026-11-17)

UAT auth-react now matches Development exactly (UAT `95a3cbd`, `git diff origin/UAT origin/Development` is empty):
the 2026-10-28 redesign (`5ebcfa5`) of sign-in, Choose an account, forgot password and reset password —
`AuthLayout` with the brand panel (testimonial carousel, client logos, hover-only WebGL background
`BrandShader`, static card without WebGL / with reduced motion), design-system tokens (`src/styles/ds-tokens.css`,
`auth.css`), Satoshi + JetBrains Mono fonts loaded from fontshare.com / Google Fonts in `public/index.html`,
Terms and Privacy dialogs plus the walkthrough form (see next section). Same React app, same `package.json`, same build and Docker image — no new stack;
Ant Design stays installed but these pages no longer use it. The earlier UAT-only ports (`37ea0d0` session resume,
`4872419` code sign-in) are replaced by the Development versions. Session resume still depends on
`SESSION_RESUME_ENABLED` in user-management-node (off on UAT), so UAT keeps showing the form.

## Brand panel, walkthrough form and legal pop-ups (2026-11-23, DEV + UAT, PROD pending)

DEV `f9beeb1` + `4279d42` + `932acb5`; UAT cherry-picks `3babdc8` + `635109a` + `287ce4f` (UAT `287ce4f`).

| Area | Current behaviour |
|------|-------------------|
| Testimonial carousel | Quote only, with no logo, name or designation. `TESTIMONIALS` in `src/components/AuthLayout.js` is a plain string array. It advances every 5 s (the active dot's `quote-fill` animation), pauses on hover/focus and does not auto-advance under reduced motion. **The four quotes are unattributed placeholders: replace them with approved quotes before PROD.** |
| Logo wall | 12 customer logos in a 3 / 4 / 5 pyramid: Google, TCS, KPMG · JM Financial, NSE, Lloyds Technology Centre, Delhivery · DLF, JBIMS, SRM, Graphic Era University, Swadha Foundation. (An 8-logo "top-tier" swap was reverted, so nothing changed here.) |
| "Schedule a Walkthrough — Talk to our team" | Replaces "New to PluginLive? Contact us" (the old `mailto` `ContactDialog.js` is deleted). It opens `src/components/WalkthroughDialog.js`, a native `<dialog>` ported from the website's `BookMeetingForm.tsx` with the same copy, validation and success/error states. Fields: Looking for (hiring / placements), Organisation, Name, Email, Mobile (+91, 10 digits), optional message (≤ 1000 chars). Closes with ✕ or Esc only. |
| Walkthrough backend | Same as the website: `POST {REACT_APP_AUTH_API}public/lead` (user-management-node `app/routes/lead.js`) through the `core/request` axios instance. Body `{ intent, organisation, name, email, dialCode: "+91", mobile, message? }`. It emails the visitor a confirmation and routes the lead to mandate@pluginlive.com. The endpoint and CORS for the auth hosts (with credentials) exist on DEV, UAT and PROD. `organisation` (≤ 200 chars, collapsed to one line) and `message` (≤ 1000) are optional in the schema (`app/schemas/lead.js`) and shown in the internal notification email (organisation also in its subject, message HTML-escaped with line breaks kept) — user-management `a67f4ef` DEV / `0465f1c` UAT, 2026-12-04, **PROD pending**. Before that, `additionalProperties: false` silently stripped both fields (200 OK, data lost), and PROD still does. No DB write: the lead exists only as the two emails, and the endpoint returns 200 even if both sends fail. **Each real submit sends email: test with a dummy address.** |
| Privacy Policy / Terms | The footer links and the "By signing in…" Terms link open `src/components/LegalDialog.js` (exports `LegalDialog`, `LegalLink({ doc: "terms" \| "privacy" })`) instead of a new tab. The dialog is 640 px wide and its body scrolls (max 60vh). Content is in `src/content/legal/terms.json` / `privacy.json`, copied from the website's /terms and /privacy pages. `TermsDialog.js` is deleted. |

**Copies to keep in sync (`ponytail:` markers):** `WalkthroughDialog.js` is a port, not shared code (the website is
Next + Tailwind + react-hook-form/zod, auth-react is CRA), and the legal JSON is a copy. When the website's form copy/rules or its
Terms/Privacy text change, mirror them here.
