# lmsv2 — the separate v2 LMS app at `/v2` (DEV, UAT, PROD — 2026-11-16)

> **Backend changed 2026-12-21:** LMS v2 no longer uses the Supabase services on DEV and UAT. The API is
> `lmsv2-node` (see [lmsv2-node.md](lmsv2-node.md)); the Supabase services are stopped on DEV and UAT (2026-12-21). `~/lmsv2-sb/deploy.sh` still builds the frontend and applies migrations. **PROD moved to the v2 cluster on 2026-12-22** (pl-web/lmsv2-web + pl-api/lmsv2-node, DB `lmsv2_prod` on pl-v2-pg16) — see lmsv2-node.md › PROD; the VM rows below describe the pre-cutover PROD.


`lmsv2` is a **separate application**: its own repo, its own self-hosted Supabase stack, its own database and
its own file prefix. It started on 2026-11-16 as a full copy of Banking Job Readiness (code, data and files), and
the two now evolve independently. It is served under `/v2/` on the same host as the banking app, so it needs no
DNS or TLS of its own.

| Env | URL | Branch (repo `PluginLive-Technologies/lmsv2`) | Box |
|---|---|---|---|
| DEV | admins https://admin.dev.pluginlive.com/lms/, candidates https://student.dev.pluginlive.com/lms/candidate/ | `Development` | DEV box |
| UAT | admins https://admin.uat.pluginlive.com/lms/, candidates https://student.uat.pluginlive.com/lms/candidate/ (since 2026-11-18; `banking.uat/v2/*` redirects) | `UAT` | UAT box |
| PROD | admins https://admin.pluginlive.com/lms/, candidates https://student.pluginlive.com/lms/candidate/ (since 2026-11-18, release-v1.43; the old `lms.pluginlive.com/v2` build is stale, not served by design) | `release-lms-20261219` = `6f0db7c5e` (2026-12-19; before: `176c71ad4`, 2026-12-16; `release-v2.44-hotfix-1` = `f9398574d`, 2026-12-09; `03468ae32`, 2026-12-04; `39aec4b78` on `release/prod-v1.1`) | v2 cluster since 2026-12-22 (was `Pl-Prod-Banking` VM); live web image `prod-8490f235b` |

The lmsv2 student UI was explicitly approved for PROD on 2026-11-19 and deployed as `39aec4b78`, based on
`a650680df`. Its existing video-watch progress rule is included. Uncommitted designer work and the separate
AI video checker remain excluded. The separate banking application and its release holds are unchanged.

## PROD release 2026-12-11 (Sprint 44 hotfix 2)

`release-v2.44-hotfix-2` = `181b80ec3` (`f9398574d` + 7 cherry-picks; code identical to UAT `49ed87538`): missing session goes to sign-in, YouTube stays
in the LMS, video resume, session popup removed, course text links, own-work scoring, end card, quiz wording. No migrations. No PROD pack
switches on `own_words`, so the strict workbook rule has no effect there yet. Deployed with `~/pd-lmsv2-20261211/deploy.sh`; backup
`/data/backups/lmsv2/prod-20261211T150917Z`. Rollback: as for 2026-12-04, with `app-f9398574d` and this backup's `www/`.

## What is separate and what is shared

| | banking (v1, `/`) | lmsv2 (`/v2/`) |
|---|---|---|
| Repo | `bankingjobreadiness` | `lmsv2` (full mirror of all branches + tags on 2026-11-16, not a GitHub fork) |
| Stack dir | `~/banking-sb` (PROD `/opt/banking-sb`) | `~/lmsv2-sb` (PROD `/opt/lmsv2-sb`) |
| Containers | `banking-sb-*` | `lmsv2-sb-*` |
| Ports (127.0.0.1) | db 5442/5443, gateway 8200, rest 8201, auth 8202, storage 8203, functions 8204, realtime 8205, metabase 8210 | db **5444**, gateway **8220**, rest 8221, auth 8222, storage 8223, functions 8224, realtime 8225, metabase **8230** |
| Database | `banking_dev` / `banking_uat` / `banking_prod` | `lmsv2_dev` / `lmsv2_uat` / `lmsv2_prod` (+ own `metabase_app`) |
| JWT secret, anon + service keys, realtime secret | own | **own** (new, generated at clone; v1 keys get 401 on `/v2/sb` and vice versa) |
| Files (OCI bucket, same buckets) | prefix `banking/` (`TENANT_ID: banking`) | prefix `lmsv2/` (`TENANT_ID: lmsv2`); objects copied server-side on 2026-11-16 |
| Browser session key | default (`sb-<host>-auth-token`) | `sb-lmsv2-auth-token` (`VITE_AUTH_STORAGE_KEY`) — same origin, so the two logins must not share a key |
| Shared, not copied | — | mail relay (172.17.0.1:5010), third-party keys in `functions-secrets.env` (MSG91, Gemini, ElevenLabs, Google OAuth client), DB role passwords, `CERT_LINK_SECRET`, Metabase embed secret, `cert-renderer:2` image |

Bucket lifecycle rules only match `verification/`, `proctor/`, `videos/`, `audio/`, `_expired/`, so `lmsv2/`
objects are never auto-deleted (checked 2026-11-16 on `pl_dev_poc`, `pl-uat-assessment`, `pl-prod-assessment`).

## How `/v2` works

- Build: `VITE_BASE_PATH=/v2/ npx vite build` (vite `base`). The router gets `basename` from
  `import.meta.env.BASE_URL`; redirects and absolute links go through `src/lib/appPath.ts`
  (`appUrl`, `absoluteAppUrl`, `BASE`). Root builds (`VITE_BASE_PATH` unset) behave exactly as before.
  Commits: `bbada66dd` (Development), `5e734a098` (UAT), `99933b2ac` (release/prod-v1.1, hand port).
- Backend URL: `https://<host>/v2/sb`. Stack config: `SITE_URL=https://<host>/v2`,
  `API_EXTERNAL_URL=https://<host>/v2/sb`, functions `SITE_URL`/`PUBLIC_BASE_URL`/`SUPABASE_PUBLIC_URL`/`METABASE_URL`
  under `/v2`, `MB_SITE_URL=https://<host>/v2/metabase/`. Stored URLs in the DB were rewritten to `/v2`.
- nginx: one line `include snippets/lmsv2-v2.conf;` in the banking site (`banking-dev.conf`,
  `banking-react.conf` on UAT, `banking-prod.conf`), before `location /assets/`. The snippet holds every `/v2/`
  location (`^~` prefixes so the v1 regex locations never catch them): `/v2/sb/` → 8220 (realtime and stt-stream
  as WebSockets, functions unbuffered for SSE), `/v2/metabase/` embed paths → 8230, static app from
  `<root>/v2` with SPA fallback to `/v2/index.html`. Static roots: DEV `/var/www/lmsv2-dev`,
  UAT `/home/ubuntu/lmsv2-www`, PROD `/opt/lmsv2/www`. Backups of each site conf: `*.bak-20261116T*-pre-lmsv2`.

## Deploying

| Env | Command | Notes |
|---|---|---|
| DEV | `bash ~/lmsv2-sb/deploy.sh` (on DEV) | Fetches `github/Development` into `~/lmsv2-dev-app` (→ `/data/lmsv2/dev-app`), snapshot to `/data/lmsv2/snapshots/`, migrations (fixup-aware), grants, functions, two builds (`/lms/` admins, `/lms/candidate/` candidates), publish to `/var/www/lmsv2-dev/{admin,candidate}/` (see "Hosts, deploy and gotchas" below). |
| UAT | `bash ~/lmsv2-sb/deploy.sh` (on UAT) | Fetches `origin/UAT` into `~/lmsv2`, same two builds, publishes to `/var/www/lmsv2-uat/{admin,candidate}/` (since 2026-11-18; was `~/lmsv2-www/v2/`). |
| PROD | On the VM: `~/auto_deploy.sh lmsv2 release/student-ui-prod-20261119` for the approved 2026-11-19 release; prepare a pinned script for each subsequent release. | Backs up to `/data/backups/lmsv2/`, builds on PROD into `/opt/lmsv2/app-<sha>`, publishes `/opt/lmsv2/www/{admin/lms,candidate/lms/candidate}`, writes `/opt/lmsv2/DEPLOYED`. Uses the persisted PROD environment and explicit migration approval. See the 2026-11-19 release section below. The old single `/v2/` deploy is superseded. |

The app env is the deploy's local `.env` (DEV `~/lmsv2-dev-app/.env`, UAT `~/lmsv2/.env`, PROD
`/opt/lmsv2/app.env`). `VITE_STUDENT_LMS_V2_ENABLED`: DEV `true`, UAT `true`, PROD **`true`** since 2026-11-19. PROD students land at
`https://student.pluginlive.com/lms/candidate/lms/dashboard`; the old `/lms/candidate/candidate/home` route redirects there.

Checks (on DEV): `~/lmsv2-setup/checks/v2load.cjs <base> /v2/ /v2/login …` (headless: no page errors, every API
call under `/v2/sb`, none to v1 `/sb`), `~/lmsv2-setup/checks/authcheck.sh <backend> <service> <anon>`
(throwaway-user password sign-in round trip, cleans up). Setup scripts: `~/lmsv2-setup/` (`clone-stack.sh`,
`copy-storage.sh`, `rehost.sh`, `install-nginx.sh`, `lmsv2-v2.nginx.tmpl`).

## UAT branch = Development (sync 2026-12-04)

Until 2026-12-03 the lmsv2 `UAT` branch was fed by cherry-picks only and had drifted (~120 Development commits missing,
16 UAT-only commits). On 2026-12-04 `UAT` was synced to Development `db685f405` with merge commit `03468ae32`, whose
**tree is identical to Development** and deployed to UAT the same day (snapshot `~/lmsv2-sb/snapshots/20261204T131640Z`).
Migrations applied on UAT by that deploy: `20261116090000_lesson_task_uploads`, `20261116120000_sim_attachments`,
`20261120060000_video_watch_gate_90`, `20261204130000_task_uploads_media`.

Dropped from UAT by the sync (kept in git history, on `main`, and on branch `backup/UAT-pre-sync-20261204` = `876d24bf8`):
- **College mode phases 1–3** + fixes (Prakash, `6052cdbee`…`2bf2c0bc9`, 14–15 Nov). It was never on Development; its
  edge functions (`college-*`, `institute-trainer-actions`) are no longer served on UAT. Its DB tables remain on the UAT DB.
  To bring it back it must land on Development first.
- `2bf2c0bc9` trainer/institute rewrite, which had removed Development's trainer candidate edit and Inst/Corp-from-mapping
  (the "UAT trainer-edit regression") — UAT now has the Development behaviour.
- `28117a839` UAT-only `lesson_task_uploads` workaround in `ats-training` (the table now exists on UAT).

Rule from now on: changes reach UAT from Development (merge or cherry-pick of Development commits); do not commit
UAT-only code. Check drift with `git log --cherry-pick --left-right --no-merges origin/UAT...origin/Development`.

## Not carried over / open

- **Google sign-in** on `/v2` needs `https://<host>/v2/sb/auth/v1/callback` added as an authorised redirect URI on
  the Google OAuth client (same client as banking). Until then Google sign-in on `/v2` fails; OTP and password work.
- **Daily college parent alerts cron** (`college-alerts-daily.sh`, UAT + PROD) is NOT installed for lmsv2: the
  copied data has the same real parents/students, so it would send them every alert twice.
- **PROD backup**: `/usr/local/bin/lmsv2-backup` nightly 20:45 UTC (`/etc/cron.d/lmsv2-backup`), 14 days in
  `/data/backups/lmsv2/daily`. DEV/UAT: deploy snapshots only (like banking).
- Same origin as banking: `sessionStorage`/`localStorage` keys other than the auth session (e.g. the LMS tab
  cache `lms-cache:v2:<uid>`) are shared between `/` and `/v2` in one browser; user ids are the same in both
  copies. Harmless for different users; one person using both apps in one tab can see the other app's cached
  course list until it expires (5 min).
- Capacity: each stack adds ~2.3 GB RAM (Metabase ~1.3 GB). The DEV root disk was ~1.9 GB free on 2026-11-16;
  lmsv2 DEV lives on `/data` for that reason.

## Sign-in through auth.<env>.pluginlive.com (DEV + UAT 2026-11-17, PROD pending)

LMS people sign in on the PluginLive sign-in page, with a password or a one-time code (see
`ATS/auth-react-login-app.md`). The LMS's own login pages send signed-out visitors there
(`PluginLiveLoginGate`, on when `VITE_PLUGINLIVE_AUTH_URL` is set), and sign-out returns there.

Candidate account menu (bottom-left name in the student LMS rail, `src/student-lms/LmsShell.tsx`) has **Log out only** —
the Profile item was removed 2026-12-03 (lmsv2 Development 63f667434, UAT 601588d09; PROD still shows it). The
`/profile` route itself still exists.

| Env | LMS address | Callback |
|---|---|---|
| DEV | admins https://admin.dev.pluginlive.com/lms, candidates https://student.dev.pluginlive.com/lms/candidate (off `/v2` 2026-11-17; candidates moved from corporate.dev 2026-11-18, old links redirect) | `<address>/oauth/callback#code=…` |
| UAT | admins https://admin.uat.pluginlive.com/lms, candidates https://student.uat.pluginlive.com/lms/candidate (2026-11-18; `banking.uat/v2/admin*` → admin host, other `/v2/*` → candidate host) | `<address>/oauth/callback#code=…` |

How it fits together:
- user-management-node `app/services/lmsProvider.js` calls the LMS edge function **`pluginlive-oauth`**
  server to server (header `x-client-secret`): `/verify` (email + LMS password), `/lookup` (where to send a code),
  `/signin` (after user-management-node checked the code), `/issue` + `/check` + `/grant` + `/revoke` (LMS tab /
  LMS access for PluginLive admins — UI on DEV only). Every route answers 401 without the secret.
- A match comes back with a one-time **LMS code** (`oauth_login_codes`, SHA-256 stored, 5 min, single use).
  Picking the LMS account redirects to `<LMS>/oauth/callback#code=`; the LMS trades it at `pluginlive-oauth/token`
  for its own session. No PluginLive token or cookie is issued for an LMS pick.
- An LMS **admin** account is not offered at sign-in to someone who is also a PluginLive admin (2026-11-19): they
  land in the PluginLive admin portal and use its LMS tab. LMS-only admins and LMS candidates are unchanged.
- Likewise an LMS **candidate** account is not offered to a PluginLive **student** with the same email
  (2026-11-30, DEV + UAT): they land in student-react and use its **LMS** tab. `/issue` and `/check` take
  `surface: "candidate"` for this: the LMS student account by email (never mobile; ambiguous records = none,
  blocked/deactivated = none), set up exactly as `/signin` does (so a pre-provisioned ATS learner with no login
  yet gets one and its pending access is released), then a candidate code. Default surface stays `admin`.
  Details: `ATS/auth-react-login-app.md` "Students get an LMS tab too".
- `/signin` for a trainer or candidate runs the same account set-up as the LMS's own code login
  (`_shared/login-otp-session.ts`, shared with `candidate-otp-login`): trainer-row backfill, find/create the Auth
  user (mobile identity `<mobile>@bankready.app`), link records, institute plan sync, email confirm.
- With `PLUGINLIVE_AUTH_URL` set in the functions env, every LMS email links to auth.<env> and new admins get the
  code steps instead of a temporary password (`_shared/login-links.ts`, `onboarding-email.ts`).

Configuration (box-local, not in git):

| Where | DEV | UAT |
|---|---|---|
| user-management-node `.env.<env>` | `LMS_PROVIDER_URL=http://172.17.0.1:8240/functions/v1/pluginlive-oauth`, `LMS_PROVIDER_CLIENT_SECRET`, `LMS_PROVIDER_ANON_KEY`, `LMS_ADMIN_FE_URL`, `LMS_CANDIDATE_FE_URL` | same keys; `LMS_ADMIN_FE_URL=https://admin.uat.pluginlive.com/lms`, `LMS_CANDIDATE_FE_URL=https://student.uat.pluginlive.com/lms/candidate` |
| `~/lmsv2-sb/docker-compose.yml` gateway | extra port `172.17.0.1:8240:80` so the `auth` container reaches the LMS | same (added 2026-11-17) |
| `~/lmsv2-sb/functions-secrets.env` | `PLUGINLIVE_OAUTH_CLIENT_SECRET`, `PLUGINLIVE_AUTH_URL=https://auth.dev.pluginlive.com` | same, `https://auth.uat.pluginlive.com` |
| LMS app `.env` | `VITE_PLUGINLIVE_AUTH_URL=https://auth.dev.pluginlive.com` | `https://auth.uat.pluginlive.com` |

Gotcha: `docker restart lmsv2-sb-functions` does **not** reload `functions-secrets.env`; use
`docker compose up -d --no-deps functions`.

UAT commits (cherry-picked, lmsv2 `UAT` `407d67b44`): auth.pluginlive sign-in + `/oauth/callback`, no LMS landing
page / sign-out to auth, LMS tab handoff (backend only), LMS access check/grant/revoke, code sign-in. The LMS's
own code login (`candidate-otp-login`, `request-login-otp`) still exists and is reachable only by direct URL;
removing it is open. Migration `20261117090000_pluginlive_oauth_codes` (DB-Scripts `LMS v2 PluginLive Sign-in/
20261117T060901Z__oauth_login_codes.sql`) applied on DEV + UAT.

## ATS training assignment (`ats-training`, DEV + UAT 2026-11-17, PROD pending)

Edge function used by corporate-node to list trainings and enrol hires; see `ATS/Corporate/roles-v2.md` "Assign Training". Since 2026-12-02 (DEV + UAT) it also serves the corporate Trainings page: routes `structure`, `progress`, `learner`, `report`, `remind` and `catalogue {withStructure}`, computing progress with the student LMS rules in `supabase/functions/_shared/lms-progress` (see `ATS/Corporate/trainings-v2.md`). Chapter quizzes record `coach_quiz_sessions.scope`. Secret `ATS_SHARED_KEY` in `~/lmsv2-sb/functions-secrets.env` (DEV also `CANDIDATE_SITE_URL` for the welcome-email link; UAT falls back to `SITE_URL`). Reached by corporate-node on `172.17.0.1:8240`. Learners it creates carry `students.metadata.source = 'ats'`; corporates it creates have `notes` "Created from the PluginLive ATS".

## Hosts, deploy and gotchas after the 2026-11-18 move (DEV + UAT)

- **Two builds per deploy** (`~/lmsv2-sb/deploy.sh` on each box): `/lms/` for admins against `https://admin.<env>.pluginlive.com/lms/sb`
  (with `VITE_PLUGINLIVE_HANDOFF=true`) and `/lms/candidate/` against `https://student.<env>.pluginlive.com/lms/sb`. Static copies:
  DEV `/var/www/lmsv2-dev/{admin,candidate}`, UAT `/var/www/lmsv2-uat/{admin,candidate}`. The UAT script refuses a bundle with a
  DEV or localhost URL.
- **nginx**: `snippets/lmsv2-lms-admin.conf` is included in the admin host server block, `snippets/lmsv2-lms-candidate.conf` in the
  student host block (`stud-react.conf`). Each proxies `/lms/sb` to the gateway (127.0.0.1:8220) and `/lms/metabase` to Metabase
  (8230). DEV `corporate.dev/lms/*` and UAT `banking.uat/v2/*` are 301 redirects only.
- **Stack settings**: `SITE_URL` = admin address, `CANDIDATE_SITE_URL` = candidate address (both in `.env` and
  `functions-secrets.env`); GoTrue allow-list covers both; `API_EXTERNAL_URL`, `SUPABASE_PUBLIC_URL`, `METABASE_URL`,
  `PUBLIC_BASE_URL` and Metabase `MB_SITE_URL` use the admin host.
- **Gotcha (UAT):** after `docker compose up -d` recreates `auth`, `functions` or `metabase`, **restart `lmsv2-sb-gateway`** — its
  nginx keeps the old container addresses and answers 502 (LMS sign-in and functions down) until restarted.
- **Gotcha:** `docker restart lmsv2-sb-functions` does not reload `functions-secrets.env`; recreate with `docker compose up -d --no-deps functions`.

## LMS access per corporate / institute (Feature Access, DEV + UAT 2026-11-18, PROD pending)

Admin portal → Assign Subscription (Feature Access) has an **"LMS access"** switch for corporates and institutes, off by default.
It is the opt-in feature `LMS_ACCESS` in `admin.feature_config` (one row per journey, `journey_ids` = entities with access).

| Repo | What it does | DEV / UAT |
|---|---|---|
| admin-node | `FeatureAccessService.hasLmsAccess` / `setLmsAccess`; `GET /assessment/featureAccess` returns `LMS_ACCESS`; `POST /assessment/assignSubscription { lmsAccessEnabled }` saves it (omit = keep). Reader fails closed and propagates DB errors. | `53aac00` / `d0cb6a1` |
| admin-react | The switch, loaded from `LMS_ACCESS`, saved as `lmsAccessEnabled`. | `f4ba4df5` / `5caad8f1` |
| corporate-node | Trainings catalogue, assign and retry answer **403 "LMS access is not enabled for your company"** without it (read-only service, 60 s cache). | `8b0521f2` / `ce05fb13` |
| corporate-react-v2 | `/api/me/feature-access` returns `canUseLms`; Assign Training and Retry show only when it is true — also for PluginLive staff, because corporate-node enforces the corporate's own setting. | `a28ba8f` / `788a787` |

Initial data: CORPORATE row lists the corporates that had already used Assign Training (DEV: Prabha corporate Crew chennai;
UAT: the two corporates in `corporate.training_assignments`); INSTITUTE row empty. Institutes: the switch is stored but nothing
consumes it yet (no institute LMS flow).

Assign Training also needs corporate-node `LMS_ATS_URL`, `LMS_ATS_ANON_KEY`, `LMS_ATS_KEY` in `.env.<env>`. On 2026-11-18 these
lines were found **missing on both DEV and UAT** (Assign Training broken) and re-added — check `grep -c ^LMS_ATS .env.<env>` = 3
before a corporate-node deploy.


## AI interview runs on the PluginLive engine (DEV + UAT 2026-12-03, PROD 2026-12-04)

PROD 2026-12-04: `/opt/lmsv2-sb/functions-secrets.env` has `PLUGINLIVE_AI_ENGINE_URL=https://api-fast.pluginlive.com` and a
`PLUGINLIVE_SERVICE_TOKEN` (system / `_id: lmsv2`, signed with PROD fast-api's `LOGIN_SECRET_KEY`, exp 2031-12); loaded with
`docker compose up -d functions` (a plain `docker restart` does not re-read `env_file`). Verified 200 against PROD fast-api.

The LMS has no interview prompts or LLM calls of its own any more. The edge functions `ai-interview` (Interview
Practice page, `/practice/interview`) and `ai-practice-interview` (module video-interview runner) keep their exact
request/response contract — the frontend is unchanged — but call fastapi-ai-engine's **existing** endpoints directly
from `supabase/functions/_shared/pluginlive-interview.ts`. No new PluginLive endpoints were added.

| LMS action | PluginLive engine call |
|---|---|
| `generate` (N questions) | `POST /ai-interview/generate-question` once per question, in parallel (repeated focus/topic pairs go in a 2nd wave with `asked_questions`) |
| `transcribe` | `POST /ai-interview/stt` (multipart) |
| `grade` (full report) | `POST /ai-interview/score-final` with 5 LMS parameters (role fitment / technical depth, communication, logical reasoning, clarity, confidence) + `score-turn` per answered question; mapped to the LMS report shape (0–5 ratings → 0–10; verdict bands 80/50/40 as student-node) |
| `ai-practice-interview` `score` | `score-final` with the module's admin rubric (`ai_practice_rubrics`) as evaluation parameters, scaled to the rubric scale |
| `generate_jd` | fixed role-brief template (the engine has no JD writer) |

- Config (functions env, `~/lmsv2-sb/functions-secrets.env`): `PLUGINLIVE_AI_ENGINE_URL=http://172.17.0.1:8011` and
  `PLUGINLIVE_SERVICE_TOKEN` (PluginLive service JWT, `user.role: system`, `_id: lmsv2`, exp 2031-12). Missing → 503,
  no local fallback. After editing: `docker compose up -d functions` then restart `lmsv2-sb-gateway`.
- `ai-interview` now requires a signed-in caller (`requireCaller(signed_in)`); before it had no auth check.
- Practice limits/quota stay with the LMS admin's practice controls; nothing is written to PluginLive's assessment DB
  and no institute/corporate quota is charged. Sessions still save to `interview_sessions` / `ai_practice_*`.
- Not migrated: Interview Coach page (`/interview-coach`, calls the LLM from the browser) and
  `ai-interview-question-bank`.
- Commits: lmsv2 `0b679d2fc` + `9cb0523a8` (Development), `10dd64da6` + `301d2507d` (UAT, cherry-picks). Tests:
  `supabase/functions/_shared/pluginlive-interview.test.ts` (Deno). Verified on DEV and UAT through the deployed
  functions with a real learner session: generate ~3.5 s, transcribe ~2 s, grade ~10–12 s, rubric score ~8 s.
- UAT deploys with `bash ~/lmsv2-sb/deploy.sh` (queues itself); UAT `auto_deploy.sh` has no `lmsv2` entry.

## Quiz question reuse before generating (DEV + UAT + PROD 2026-12-04)

Every MCQ surface first serves **validated bank questions this learner has never been served**, and calls the LLM
only for the shortfall; new questions are banked for the next learner. Shared code `supabase/functions/_shared/learning-reuse.ts`;
tables `learning_reuse_bank` (questions) + `learning_reuse_exposures` (who got what, per learner + fingerprint).

| Surface (edge function) | Bank scope | Reuse rule |
|---|---|---|
| Topic / chapter quiz (`ai-quiz`) | module + topic; a chapter reads all its topics' banks (+ its old chapter set) | banked question must still have its `evidence_quote` in the current topic content (any content revision qualifies); new questions are banked under the topic whose text holds their evidence |
| Lesson video quiz (`generate-lesson-video-quiz`) | module + topic + video | same evidence re-check against the saved topic source |
| Practice MCQs (`ai-practice-generate-mcq`) | module (+ topic) | shared bank first (seen-tracked), then legacy/trainer `quiz_question_bank` rows, then AI; needs `module_content_visible_to` (403 otherwise) |
| Diagnostic, assigned modules (`generate-diagnostic-quiz {moduleIds}`) | kind `diagnostic`, per module | served from the bank only when **every** module has its share of 10 unseen questions; otherwise generated as before and banked |
| Diagnostic, no assigned modules (generic AI baseline) | kind `diagnostic`, module ref `generic:ai-baseline` | 10 unseen → from the bank; otherwise generated and banked |
| Reading content (`ai-content` expand) | module + topic + **exact content revision** | content is not re-checked, so it stays revision-locked |

- "Seen" buckets: `quiz` + `video_quiz` share one (a question seen in a quiz is never served in practice), `diagnostic` and `content` are separate.
- DB functions: `learning_reuse_candidates_v2` / `claim_learning_reuse_v2` (no revision match, topic list or NULL = any topic), `publish_learning_reuse_v1` (adds `diagnostic`: valid MCQ shape, no evidence, not mirrored into `quiz_question_bank`). v1 read/claim kept for content.
- Claim conflicts raise **`PT409`** (HTTP 409 → "already delivered, retry"), never `40001`: PostgREST retries 40001 forever.
- Responses carry `reusedCount` / `generatedCount` (quiz, video quiz, practice) or `source: "question_bank"` (diagnostic).
- 62 DEV modules exist in both `modules` and `admin_modules` with the same id; the diagnostic dedupes by id.
- Migration `20261204120000_learning_reuse_wider.sql` (DB-Scripts `LMS v2 Learning Reuse/`); commits Development `fe335a623`, `f01253267`, `246fdc83a`; UAT `15cd77561`, `41b1eb6df`, `876d24bf8`.
- Live check (two throw-away learners, cleans up): `node ~/lmsv2-checks/learning-reuse-20261204/live.cjs dev|uat`.
- Before this, on DEV only 50 of 1,111 banked questions (4.5%) had ever reached a second learner (revision lock + chapter hash).


### Quiz questions prepared in advance (DEV + UAT 2026-12-21, PROD pending)

A published module's topics get their quiz bank filled in the background, so learners are served from
`learning_reuse_bank` instead of waiting for the model. Runs in **lmsv2-node** (no Supabase function).

- **Switch:** module `metadata.quiz_pregen` (missing = on). Create form (`AIModuleCreator`) has "Prepare quiz questions
  in advance", ticked by default; Module Content Builder has a **Quiz questions** panel (`ModuleQuizBank`): the switch,
  per-topic state (Ready · n / Preparing / Waiting / Needs more content / Failed), "N of M topics ready", **Prepare now**.
  Ops `adminLib.quizPregenStatus` / `adminLib.quizPregenRequest` (DB functions check admin or can_manage_module_content).
- **Queue:** `learning_pregen_jobs` (one open job per topic). Triggers: module published or switch turned on → every topic
  (`publish`); topic content edited → that topic after 10 min (`content`); learners served banked questions → refill
  check after 2 min (`refill`). Edits and refills only follow modules already prepared by a publish or Prepare now.
- **Existing courses are not queued automatically.** Queue chosen ones with
  `select quiz_pregen_enqueue_module_v1('<module id>', 'manual');` or the module's Prepare now.
- **Worker:** `app/jobs/quiz-pregen.js` in every lmsv2-node process, **event-driven**: `quiz_pregen_enqueue_v1` sends
  `NOTIFY quiz_pregen`; the worker `LISTEN`s on its own connection (`application_name` `lmsv2-node-quiz-pregen`) and runs at
  once; a job due later (edit +10 min, refill +2 min, retry back-off) gets a timer for its `not_before`; a 10-minute safety
  check and a run on every (re)connect cover missed notifications. Up to 5 jobs per run (SKIP LOCKED);
  `QUIZ_PREGEN_WORKER=off` keeps it out of a process. Generation = `ai-quiz` `pregenerateTopic`: same prompt, generator
  and evidence/context checks as a learner's quiz; target 30 valid questions per topic and ≥ 20 unseen for the learner who
  has seen the most; 10 per pass, max 4 passes; published unclaimed. Gateway feature `quiz-pregen` (task pl/lms-general),
  150 s deadline. A failure retries after 10 / 20 min, then `failed`. Check: `npm run test:db` → `test/quiz-pregen.db.test.js`
  (a queued job is handled within seconds).
- **app_settings:** `quiz_pregen_enabled` ('false' stops the worker), `quiz_pregen_daily_llm_calls` (default 300 per UTC
  day; DEV 50), `quiz_pregen_backfill` (only for jobs with reason `backfill`; none are queued).
- **Cost:** ~3 model calls (~$0.06) per topic. Filling every existing topic ≈ 50k questions ≈ $100 per environment.
- Code: lmsv2-node Development `6cf5c53…6657926`; UAT deployed from branch `uat-quiz-pregen-20261221` (`26ca466`) because
  `origin/UAT` also carries the scoring commits (`0517ac4`) whose DB script is not on UAT yet; the same commits are on
  `origin/UAT` too. Frontend lmsv2 Development `efde7b371`, `1c829c08c`; UAT `ad58e9e81`, `8490f235b`.
  DB: lmsv2-node `db/070_quiz_pregen.sql` = DB-Scripts `LMS v2 Learning Reuse/*__quiz_pregen_jobs.sql`.
- Verified: DEV publish → 30 questions/topic for 3 calls, next quiz 10 reused / 0 generated; UAT throw-away module →
  30 questions, cleaned up. DEV admins lack the Module Content Builder tab; trainers reach it at
  `/journey/trainer?tab=lesson-builder`.

## Session loss, YouTube player and account menu (DEV + UAT 2026-12-10, PROD pending)

DEV `67f91031c`, UAT `f8c1f5439` (cherry-pick). Frontend only, no migration.

- **Session cleared by the portal:** the learner LMS shares its origin with student-react, which runs `localStorage.clear()`
  on its own logout and session timeout. That removes the LMS sign-in without any auth event, so reads ran signed out and
  came back empty ("No courses yet"). `AuthContext.verifyCurrentSession` (every 60 s, and when the tab becomes visible) now
  signs the tab out when the session is missing (`AuthSessionMissingError`, status 400) as well as on a 401, which leads to
  `auth.<env>.pluginlive.com`. Network errors do not sign anyone out. Applies to admins and trainers too.
- **YouTube in the student LMS:** every embed goes through `src/student-lms/YouTubeFrame.tsx`, an iframe sandboxed without
  `allow-popups` / `allow-top-navigation`. YouTube still draws its suggested videos (no player setting removes them), but
  those links and "Watch on YouTube" do nothing. The YouTube API attaches to this frame for watch progress.
- **Account menu:** shows "Signed in as <email>" (mobile number for accounts without an email) above Log out. There is no
  Profile entry (removed 2026-12-03 on request).
- **Check:** `node ~/lmsv2-setup/checks/session-video-email.cjs <email> dev|uat [course path] [inject]` on the DEV box. It
  signs in as that learner, which ends the account's other sessions.

## Video resume and token renewal (DEV + UAT 2026-12-11, PROD pending)

DEV `56e555845`, UAT `d86749f0e` (cherry-pick). Frontend only, no migration.

- **Videos open where the learner stopped.** `module_item_progress.watched` (int4multirange) holds the played stretches.
  `resumeAt` (`src/student-lms/watchRules.ts`) picks the first unwatched stretch of 10 s or more, so a skipped part comes
  first and one-second holes are ignored. YouTube uses `start=`, course films a `#t=` fragment. Completed videos open at
  0:00. The on-screen count starts from the saved seconds, so it rises at once. The 95% gate is unchanged.
- **No "Session Expiring Soon" popup.** The access token lasts 1 hour and supabase-js renews it about 90 s before the end;
  the popup fired at 5 minutes left, so everyone saw it every hour. `SessionTimeoutWarning` is deleted. The 2-day idle
  sign-out (`src/lib/authSessionPolicy.ts`) is unchanged.
- **Check:** `LMS_ENV=dev|uat QUIZ_DAY=<n> FILM=<95 s webm> node ~/lmsv2-setup/checks/video-resume.cjs <email>` on the DEV
  box. Video progress is simulated in the browser; it signs in as that learner and opens one real day quiz.

## Simulations and quizzes: end card, scoring, admin-marked attempts, questions (DEV + UAT 2026-12-11, PROD pending)

DEV `677fd55e2`, UAT `49ed87538` (code identical on both). No migration.

- **End card.** When the AI client closes a chat or call, `RunEndedCard` replaces the reply box / call controls and leads to
  the report. `state.decision` is read when an attempt is reopened, so a reload shows the card instead of a live screen
  whose replies the server refuses (409). When the clock runs out, a notice says so before the report opens.
- **Workbook-review scoring** (Week 4 packs). The `own_words` workbook check caps the score by the share of cells in the
  learner's own words; copied examples, pasted model answers and random typing score 0; `required` rows below 50 cap the
  total at 40. UAT had the packs since 2026-12-07 without this code. Proof:
  `~/lmsv2-setup/checks/scoring-proof/live-dev.sh` / `live-uat.sh <email>` (expected 0 / 0 / 85 or so).
- **Attempts marked complete by an admin** (`sim_attempts.state.marked_complete_by_admin`, written by the mark-complete
  scripts) keep the step done but give no score, report, attempt count or slot, in the learner LMS and in `ats-training`.
- **"Attempts made"** counts finished attempts when there is no limit; with a limit it is the slots used, which an
  unfinished attempt takes too.
- **Quiz questions** (`ai-quiz`). `_shared/quiz-source.ts` drops link lines and document pointers from the topic text and
  rejects questions about the lesson itself (links, how it opens or closes), new or banked.
- **Quiz explanations.** Options are shuffled per learner after the explanation is written, so `_shared/option-names.ts`
  replaces "Option 0" / "Option B" with the option's words in `shuffledQuestions`; this covers the saved bank.
- **Known issue:** the model behind `pl/lms-general` often returns empty or malformed quiz output, so a learner who has used
  up the saved questions can get "Only N of 10 source-grounded questions were generated".
- **Check:** `LMS_ENV=dev|uat node ~/lmsv2-setup/checks/run-ended.cjs <email>` (simulation calls answered in the browser; the
  report check needs a learner who played the Day 4.1 worksheet).

## PROD on the PluginLive hosts (2026-11-18, release-v1.43)

Same layout as DEV/UAT, but the PluginLive hosts are served by the PROD K8s ingress and LMS v2 runs on the
`Pl-Prod-Banking` VM, so the path is: ingress `/lms` (Ingress `frontend/lmsv2-admin-ingress` on `admin.pluginlive.com`,
`frontend/lmsv2-student-ingress` on `student.pluginlive.com`, existing `admin-tls`/`student-tls`) -> selectorless Service +
Endpoints `frontend/lmsv2-vm` -> VM nginx `10.0.1.129:8088` (`sites-enabled/lmsv2-pluginlive-hosts.conf`, snippets
`lmsv2-lms-{admin,candidate}-prod.conf`; unknown Host -> 444) -> gateway 8220 / metabase 8230 / static
`/opt/lmsv2/www/{admin/lms,candidate/lms/candidate}`. Host firewall: 8088 only from the cluster subnet `10.0.6.0/24`
(`/etc/iptables/rules.v4`). `lms.pluginlive.com` (banking) is untouched; its old `/v2` include still points at a stale build.

- Stack: `SITE_URL=https://admin.pluginlive.com/lms`, `API_EXTERNAL_URL=.../lms/sb`, `CANDIDATE_SITE_URL=https://student.pluginlive.com/lms/candidate`,
  GoTrue allow-list both hosts; functions secrets `PLUGINLIVE_OAUTH_CLIENT_SECRET`, `PLUGINLIVE_AUTH_URL=https://auth.pluginlive.com`,
  `ATS_SHARED_KEY`; app env `VITE_PLUGINLIVE_AUTH_URL`. Stored `/v2` URLs in `lmsv2_prod` were rewritten (4,574 rows).
- auth-node (PROD `auth-api-config` + `envs/api/auth-node.env`): `LMS_PROVIDER_URL=https://admin.pluginlive.com/lms/sb/functions/v1/pluginlive-oauth`,
  `LMS_PROVIDER_CLIENT_SECRET` (= `PLUGINLIVE_OAUTH_CLIENT_SECRET`), `LMS_PROVIDER_ANON_KEY` (lmsv2 PROD anon), `LMS_ADMIN_FE_URL`, `LMS_CANDIDATE_FE_URL`.
- corporate-node (PROD `corp-api-config` + env file): `LMS_ATS_URL=https://admin.pluginlive.com/lms/sb/functions/v1/ats-training`,
  `LMS_ATS_ANON_KEY`, `LMS_ATS_KEY` (= `ATS_SHARED_KEY`). Assign Training stays hidden per corporate until Feature Access "LMS access" is switched on.
- The 2026-11-18 integration initially retained the classic candidate home. The 2026-11-19 approved student release below enables the new LMS UI; unrelated UAT work remains excluded.
- Open: Google OAuth redirect URI `https://admin.pluginlive.com/lms/sb/auth/v1/callback` not added (Google button on LMS pages fails; auth.pluginlive.com sign-in works).
- Rollback: `kubectl delete -f ~/prod-release-143-k8s/lmsv2-ingress.yaml` (builder); VM backups `/opt/lmsv2-sb/backup-20261118-pre-lms-hosts/`, DB dumps `/data/backups/lmsv2/prod-20261118-*`.


## New student UI on PROD (2026-11-19)

- **Live release:** `39aec4b78` (`release/student-ui-prod-20261119`, promoted to `release/prod-v1.1`). Ports the committed student UI from Development `13ebaed50` onto `a650680df` with its required shared components and edge functions. Login and the classic candidate bookmark route to the new dashboard; staff keep their staff destinations.
- **Scope:** dashboard, courses and course steps, reading/video progress, chapter quizzes, role-play and voice practice, workbooks, attachment uploads, reports and certificates. Existing learner identities and assignments are reused.
- **Database:** all six migrations in `docs/releases/2026-11-19-student-ui-prod.md` applied in one transaction to `lmsv2_prod` after explicit user approval: live-session attendance counts, chapter quiz size, topic attachments across catalogs, lesson video marks, task uploads and simulation attachments. Learner table RLS and RPC grants were verified. Both new storage buckets are private with a 10 MB limit. DB-Scripts records **LMSV2 PROD** separately; banking PROD remains pending.
- **Deployment:** on the banking VM, `~/auto_deploy.sh lmsv2 release/student-ui-prod-20261119` dispatches under a lock to `/opt/lmsv2-sb/deploy-student-ui-20261119.sh`. This release-specific script pins the previous/new commits and archive checksum, backs up first, builds both variants on PROD with `VITE_STUDENT_LMS_V2_ENABLED=true`, checks environment URLs, applies the approved migrations, syncs functions with existing self-hosting fixups and publishes the static files. Old hashed assets remain available for open browser tabs. It refuses to rerun over an unexpected deployed version.
- **Current source/settings:** `/opt/lmsv2/app` -> `/opt/lmsv2/app-39aec4b78`, `/opt/lmsv2/DEPLOYED` = `39aec4b78`; the feature flag is persisted in `/opt/lmsv2/app.env` for subsequent builds. Both admin and candidate builds use their corresponding PROD `/lms/sb` URL.
- **Backup/rollback:** `/data/backups/lmsv2/prod-student-ui-20261119T111233Z` contains a checked `pg_dump` archive, previous static files, functions, environment and source pointer. Restore the app, functions and environment together if rolling back. Keep the additive migrations and any learner uploads created after the release; do not blindly restore the old database.
- **Release checks:** 164 tests passed before deployment; both PROD builds and environment URL audits passed. Existing TypeScript diagnostics matched the old release (24, no additions). Live browser checks passed for real PROD sign-in, dashboard, assigned course, reload, old bookmark, sign-out and staff handoff. The only 401 was a discarded student query during sign-out. The video gate, attendance RPC, private task upload and submission also passed with isolated QA identities. Evidence is in `/home/ubuntu/lmsv2-checks/prod-student-ui-20261119/` on DEV.

## PROD release 2026-12-04 (hotfix, whole UAT branch)

`03468ae32` (UAT = Development) deployed with a copy of `~/lmsv2-setup/prod-deploy-lms.sh` that also backs up `/opt/lmsv2/www`
and keeps old hashed assets (index.html last). 5 migrations applied by hand first in one transaction after a rolled-back dry run
(`module_group_assignments_read_speed`, `video_watch_gate_90`, `chapter_quiz_scope`, `learning_reuse_wider`,
`task_uploads_media` — the last is still pending on UAT). Backups: `/data/backups/lmsv2/prod-20261204T145658Z-pre-hotfix-migrations`,
`prod-20261204T152941Z` (+ `www/`). Includes the corporate `ats-training` functions, unused on PROD (corporate Trainings not released).
Function fixups `live-session-rsvp` + `mcp` still overlay the repo on PROD and UAT alike; `live-session-rsvp`'s fixup predates the
upstream rewrite — review it. Rollback: `ln -sfn /opt/lmsv2/app-39aec4b78 /opt/lmsv2/app`, `rsync -a --delete <backup>/www/ /opt/lmsv2/www/`,
`sync-functions.sh` from that app, `echo 39aec4b78 > /opt/lmsv2/DEPLOYED` (migrations are additive, keep them).

## PROD release 2026-12-09 (Sprint 44 hotfix)

`release-v2.44-hotfix-1` = `f9398574d` (`03468ae32` + the two Advanced-floor commits, same code as UAT `6ab00483e`). No migrations. Deployed with
`~/pd-lmsv2-20261209/deploy.sh` (copy of `prod-deploy-lms.sh`: backs up www + functions, keeps old assets, builds before syncing functions).
Backup `/data/backups/lmsv2/prod-20261209T162605Z`. Rollback: as for 2026-12-04, with `app-03468ae32` and this backup's `www/`.

## AI / LLM routing (2026-12-07)

lmsv2 edge functions pick providers from the `llm_provider_configs` table (Admin → AI & System → LLM and System Config)
through `_shared/llm.ts`: the feature's own rows → `global` rows (lowest priority first) → env keys → deterministic
placeholder. Rows reload every 30 s; no deploy needed.

| | DEV + UAT (gateway-only, 2026-12-07; DEV uses the UAT gateway + `banking-app` key) | PROD |
|---|---|---|
| Feature rows (ai-content, simulation, simulation-turn, college-assignment-writing, bulk-export-worker, ai-video-listen on UAT) | `litellm` → `uat.pluginlive.com/ai-gateway`, key `banking-app`, `pl/…` tasks | `litellm` → `ai-gateway.v2.pluginlive.com`, key `lmsv2-app-prod-v2` (moved off the frozen old-PROD gateway 2026-12-07) |
| Everything else (quiz, coach, assistant, MCQs, grading, recommendations, video ranking, transcript editing …) | global `litellm` row, priority 0, task **`pl/lms-general`** (gemini-2.5-flash no thinking → gpt-5.4-mini, 35 s) | still direct: OpenAI gpt-5 → NVIDIA → Gemini → DeepSeek → GLM |
| Direct chat rows | disabled (global lovable/openai/nvidia/deepseek/glm; ai-video-suggest openai; ai-video-checker, simulation-turn p2, transcribe-audio gemini) | enabled |

Exception kept on purpose: the global **gemini** row (default model gemini-2.5-flash) and `GEMINI_API_KEY` in
`functions-secrets.env`. Native Gemini calls read them directly (uploaded-video notes in `ai-content`, PDF curriculum in
`build-curriculum-from-content`, STT/TTS fallbacks). The same row and the env key also remain the last chat fallback
if the gateway is fully down; removing that needs a `_shared/llm.ts` change (drop non-litellm rows and `envFallbacks`
from chat chains). Voice (Sarvam/ElevenLabs), STT (Deepgram), YouTube and Google Books keys are not chat models.
UAT backup: `~/lmsv2-sb/snapshots/llm-gateway-only-20261207T063758Z`; DEV backup: `/data/backups/lmsv2-dev-llm-gateway-only-20261207T064727Z`; gateway policy backup
`~/litellm/policy-backups/tasks-20261207T063731Z.json`. PROD backup (gateway move):
`/data/backups/lmsv2-prod-llm-gateway-v2-20261207T060531Z` on the LMS VM.

## Reading read-aloud skips link lists (since 2026-12-14)

The course reading's Listen player (`student-lms/ListenButton`, text from `ReadingText.speakable` then
`linkify.withoutUrls`) leaves out list items that are links ("- MCA Services — https://…", "1. [SEBI](https://…)") and a
links heading ("Quick links", "Useful links", "Links", "References", "Further reading", "Useful/Helpful resources",
with or without `#`/bold/colon). A bare "Resources" heading is still read. Prose that mentions a link is read minus the
address (unchanged since 2026-11-23). Before, a "Quick links" block was spoken as a run of site names and dashes.
lmsv2 DEV `729d89c7c` / UAT `043248662`; PROD pending. LMS v1 (bankingjobreadiness) has the same code and is not
changed (src/student-lms hold).


## Student LMS design updates (DEV 2026-12-15, UAT 2026-12-16, PROD pending)

Designer work merged into Development as `1c1734d63` (DEV) and into `UAT` as `176c71ad4` (tree identical to
Development; UAT snapshot `20261216T053736Z`). Frontend only: no migration, env var or function behaviour change
(`_shared/lms-progress/types.ts` gained type-only `SimBriefView` / `SimPackRef.view`).

- **Lesson:** finished topics keep an outlined circle (green tick = done); collapsed index keeps the lesson width.
  "Documents" → **Additional resources** card grid; PDF opens in a `<dialog>` iframe, PPT/Word download only.
  "Films in this lesson" → **Videos in this topic** thumbnail grid with % watched (from `module_item_progress`;
  course films have no poster, thumbnail = frame at `#t=start`, so storage must serve range requests — it does).
  Previous/Next share the row; a locked Next shows a lock, reason in the tooltip.
- **Tasks (chat, workbook, call):** one **Task brief** card (`src/student-lms/ScenarioBrief.tsx`) on the start screen,
  folded accordion above a running chat/workbook. It reads `view` from `sim-attempt` `list`/`start`
  (`publicView(spec)`: `brief.role/goal/context/time_limit_min/untimed`, `persona.name/profile/gender`, `stages`) —
  packs must fill those (all DEV 197 / UAT 162 current versions do). Workbook or `brief.untimed` packs show
  "No time limit". Call screen: transcript card removed from the UI only (sim-voice still records and scores it).
- **Course index page:** each phase its own card, chapters folded accordions ("CH 01 · Title", status chip), index
  line with the active sub-chapter marked, chapter quiz as a numbered row (only when `quizRequired && !chapter.noQuiz`).

Open upgrades (not blockers): convert Word/PPT resources to PDF so they open in the pop-up; add a poster per course film.

## Open navigation per course (DEV 2026-12-19, UAT 2026-12-19, PROD pending)

By default the candidate course page unlocks strictly by progress: a step opens when the steps before it are
done, a chapter when the previous chapter's days are done and its chapter quiz is passed, and the chapter quiz when
every day of the chapter is done. A course can switch all of that off with **`admin_modules.metadata.lms.open_navigation = true`**:
every chapter, day, step, the chapter quiz and the Next button are open from the start. Progress, the video watch
gate (95% to count as watched), quizzes and completion still count exactly as before, so the progress ring and
"Course complete" stay real. Courses without the key behave as before.

- Code: `CourseDef.openAll` (from the metadata key, `_shared/lms-progress/lmsData.ts`) → `useProgress.openAll` in
  `src/student-lms/LmsCourseDetail.tsx` (`unlocked`, `chapterLocked`, `isOpen`, chapter `quizReady`, Next button) and
  the course index's chapter-quiz state. Test `src/test/lmsOpenNavigation.test.ts`.
- Commits: Development `36000b5fc`, UAT `7ed0d9c6b` (cherry-pick on top of `176c71ad4`).
- No schedule either (Development `945f7b1f5` + `cf4a53834`, UAT `49bab05ce` + `6f0db7c5e`, 2026-12-19): week-plan
  courses date every chapter one week apart from the Monday of the week the course was assigned (course index,
  course-index sheet, pace chart, On track / Behind badge, "Estimated end time" on the index and the dashboard card).
  A course with `open_navigation` shows none of that (the badge still says Completed when done) and its header reads
  "Chapter N of M" instead of "Week N of M". The dates were display-only; they never locked anything.
- Plans still apply: a step the learner's plan does not include (e.g. a voice call without the voice plan) stays out
  of the course for that learner, open navigation or not.
- Turned on for: **Client Relationship Associate** (`4a0458ef-6d11-5982-87d0-43a1b8e00fc7`) on DEV and UAT. To turn it
  on elsewhere: `UPDATE admin_modules SET metadata = jsonb_set(metadata, '{lms,open_navigation}', 'true') WHERE id = '<module>';`

## Client Relationship Associate course (DEV, UAT, PROD data 2026-12-19)

24-hour CRA job-readiness course (YES Securities role-aligned), module `4a0458ef-6d11-5982-87d0-43a1b8e00fc7`, course group
`0844aeee-c8ee-55e3-bed3-6152ecfea51f` "Client Relationship Associate (DEV)", domain Capital Markets. 11 chapters (one
topic each, no per-day quiz, one chapter quiz; chapter 11 = final assessment, Part A replaces the quiz).
- Steps per chapter: "About This Chapter" film → lessons (own lesson film + ~150-word quick summary where a film exists,
  else a Markdown reading with "Go deeper" and Azure Aarti narration, or a YouTube video + summary) → practice
  (AI-reviewed upload, chat role play, voice call preceded by a "Model Call" film) → "Chapter Recap" film → chapter quiz.
  Chapter 1 starts with "Welcome to the Course"; Final Part D is preceded by an Excel method film. 50 own films in
  `pl-uat-public-docs/cra-videos/v1/` (shared by all envs).
- Source of truth is DEV, built by `~/lmsv2-setup/cra/import.py` (content.py, formatted/, short/, videos/own_videos.json).
  UAT and PROD get an exact data copy with the same ids: `~/lmsv2-setup/cra/promote/cra-copy.sql` (rebuild from DEV,
  then dry-run and apply on `lmsv2_uat` / `lmsv2_prod`). No code deploy is needed for content.
- Learners are enrolled by a `module_group_assignments` row for the group. Before creating an account, look the email up
  in `profiles.email` (sign-in matches the profile email; `enforce_registered_email_identity_v1` blocks a second
  account for the same email).

## Wealth Management Trainee course, Chapters 1–2 (DEV, UAT, PROD data 2026-12-25)

WMT Private Banking course, module `ded46811-da25-53c2-8135-6dc208db6e16`, course group
`6fd9592e-534c-5746-ae4f-a769647782d1` "Wealth Management Trainee — Private Banking". UAT and PROD carry **only
Chapter 1 (Orientation & Wealth Sales Foundation, 1.1–1.5) and Chapter 2 (Core Investment Products & Indian Markets,
2.1–2.5)**: 10 topics, 14 chat role-play packs (+14 versions). DEV still holds chapters 3–16 (old/plan content).
- Each sub-chapter: Introduction reading → formatted readings with Azure narration → own explainer films (Before you
  watch → film → title → description) and vetted YouTube extracts → chat role-play → knowledge check. Each chapter has
  an overview film + ≤60-word summary on `admin_modules.metadata.lms.chapters[i].overview`. Films and narration are on
  `pl-uat-public-docs/wmt-videos/` and `…/wealth-management/reading-narration/` (shared by all envs); built with the
  `lmsv2-course-week` skill, rendered on the `pl-v2-render` VM.
- Source of truth is DEV. Copy: `~/lmsv2-setup/private-banking/promote/gen.py > wmt-ch12.sql` (same ids, one
  transaction, backups `_bak_wmt_promote_<ts>_*`). It **upserts** the group, module, group item, topics and packs —
  never delete-and-reinsert: deleting `module_groups` cascades `user_module_access`, deleting `sim_packs` cascades
  `sim_attempts`. It deletes the target's other topics of the module first (sort_order slots). The module's
  `chapters` array is cut to the copied chapters. Dry-run (`COMMIT`→`ROLLBACK`) then apply on `uat_pluginlive` /
  `prod_pluginlive`. No code deploy needed (lmsv2-web `6c6a846c3` has the overview film and video-step UI).
- 2026-12-25 copy: UAT replaced the 12-07 copy (72 old topics removed; enrolments kept: 2 `module_group_assignments`).
  PROD new, no learners yet; enrol by ATS "Assign training" or a `module_group_assignments` row.

## Every candidate gets the Enterprise plan (DEV + UAT 2026-12-19, PROD pending)

Plans (`menu_access_controls` free/beginner/advanced/premium/enterprise columns, role `student`) decide which course
steps a candidate sees: Videos/Quiz/Live need Beginner+, practice (`module_simulation`) Advanced+, voice calls
(`robo_assistant`) Premium/Enterprise. Since 2026-12-19 every LMS v2 candidate is read as **Enterprise** whatever is stored
(was "at least Advanced" since 2026-12-08), in the three places that apply plans and must agree: the learner app
(`src/student-lms/lmsApi.ts` loadAccess), the simulation server (`_shared/sim-core.ts` entitlement) and the progress server
(`_shared/lms-progress/server.ts`). Stored plans are not rewritten. Plans are due to be removed from LMS v2 altogether;
LMS v1 is a separate app and unaffected. The new learner screens only use the voice-call gate; AI Tutor, AI Chat and
Video Interview exist only on the old classic pages (`/modules/:id`, `/practice/interview`), which nothing links to.
Commits: Development `f07b10e80`, UAT `bf1492be9`. Test `src/test/lmsCandidateEnterpriseFloor.test.ts`.
To change a stored plan by hand, use the service role (`prevent_client_identity_control_mutation` blocks other writers).


## PROD release 2026-12-19 (CRA course release)

`release-lms-20261219` = `6f0db7c5e` = UAT `6f0db7c5e` = PROD `176c71ad4` + 4 commits. No migrations. GitHub Release / tag `lms-v2-20261219`:
https://github.com/PluginLive-Technologies/lmsv2/releases/tag/lms-v2-20261219. Changelog page:
https://bmv2bqg5gpcd.compat.objectstorage.ap-mumbai-1.oraclecloud.com/pl-uat-public-docs/changelogs/lmsv2/lmsv2-prod-changelog-20261219.html Deployed with
`~/pd-lmsv2-20261219/deploy.sh` (copy of the 12-16 script). Backup `/data/backups/lmsv2/prod-20261219T170806Z` (DB, www,
functions). The local ssh session died after both builds; the remaining steps (functions sync, publish, symlink, DEPLOYED)
were finished on the VM with `/tmp/lmsv2-finish-6f0db7c5e.sh` (log `/tmp/lmsv2-finish-6f0db7c5e.log`). Bundles checked:
right backend, no DEV/UAT/local URLs. Lesson: run long PROD deploy steps detached on the VM (nohup + log), not over one ssh.

### Changelog

| # | Change | Commit (Development / UAT=PROD) | Who sees it |
|---|---|---|---|
| 1 | **Open navigation per course** (`metadata.lms.open_navigation`): every chapter, step, chapter quiz and the Next button open from the start; progress, the 95 % watch rule and quizzes still count | `36000b5fc` / `7ed0d9c6b` | Courses with the setting on (CRA only) |
| 2 | **Every LMS v2 candidate gets the Enterprise plan** (was at least Advanced; PROD had no floor before): voice calls and every plan-gated step open to all candidates; stored plans unchanged | `f07b10e80` / `bf1492be9` | All LMS v2 candidates, all courses |
| 3 | **No week plan on open-navigation courses**: no chapter/phase date ranges, pace chart, On track / Behind badge or "Estimated end time" (index, index sheet, dashboard card) | `945f7b1f5` / `49bab05ce` | Open-navigation courses (CRA) |
| 4 | Course index header says "Chapter N of M" instead of "Week N of M" on open-navigation courses | `cf4a53834` / `6f0db7c5e` | Open-navigation courses (CRA) |

Data on PROD the same day: Client Relationship Associate course copied from DEV (`~/lmsv2-setup/cra/promote/cra-copy.sql`),
`open_navigation = true` on it, Jershini enrolled (learner account `bc114f47` and her admin-side account `96823b8f`, where a
PluginLive admin's sign-in lands). Checked on PROD as both accounts: index without dates ("Chapter 1 of 11"), Chapter 4, the
Chapter 7 voice call and Final Part D open directly, no page errors.

## UAT release 2026-12-29 (PROD pending)

- lmsv2-node UAT `1f8dcec`: simulation client rules, optional one-attempt quizzes (`metadata.lms.quiz_attempts = 1`), stored chapter
  quiz questions first, 60% video rule, Course Builder AI follows the course skill, publishing a copied course moves its learners.
- admin-react-v2 UAT `f884c63`: Course Builder format toolbar, Add section menu, copied tasks are never auto-written.
- lmsv2 UAT `5e29732d` + migration `20261229040000_video_watch_gate_60` (applied): 60% video rule, chapter / sub-chapter wording,
  mobile fixes.
- **Fixed 29 Dec:** after this deploy `/lms/` and `/lms/candidate/` on UAT answered 403 for every file, because the deploy created the two
  published folders readable by their owner only. Fix, on UAT: `sudo chmod -R a+rX` on both folders under `/var/www/lmsv2-uat`. Both pages load
  again (they go to sign-in). It can come back on the next `lmsv2-react` deploy until that deploy sets `umask 022`.
- Not released: Google Meet links.
