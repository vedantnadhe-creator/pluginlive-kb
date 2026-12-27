# EduSpeak: hosted Supabase → PluginLive PostgreSQL (UAT)

**Status:** UAT live on PluginLive PostgreSQL since 2026-08-05; current release `ce17e640` (2026-11-18).

Latest release: [Robo Teacher and shared female teacher voice playback](pilvidya-robo-teacher.md#audible-voice-and-recovery-uat-ce17e640-2026-11-18).
The frontend and speech service are deployed, with real UAT audio playback, Replay recovery and cancellation verified. No schema change; all 55 held functions remain excluded. The prior [reports, downloads, dropdowns and timetable release](pilvidya-reports-downloads-and-dropdowns.md) remains included. Full application QA remains unfinished; see each release's verification limits.
DEV still uses hosted Supabase. PROD does not exist yet. Historical release details follow below.

**UAT hostname is `pilvidya.uat.pluginlive.com` since 2026-08-06** — see
[Hostname rename](#2026-08-06--uat-hostname-renamed-to-pilvidya) at the bottom. `eduspeak.uat.*`
still resolves but only 301-redirects. Older sections below still say `eduspeak.uat.*`; read the
host as `pilvidya.uat.*` throughout.

EduSpeak (`pilvidya.uat.pluginlive.com`, repo `PluginLive-Technologies/eduspeak-india`) was a
Lovable-generated app whose real backend was a hosted Supabase SaaS project. UAT now runs entirely
on our own infrastructure: data in our OCI PostgreSQL, auth/REST/storage/functions in our own
containers. **Nothing in the app makes a request to `*.supabase.co` any more.**

**2026-11-16 library release:** `EduSpeak Postgres Migration/20261116T101241Z__pilvidya_library_operations_hardening.sql`
(`436cd4c`) is applied to `eduspeak_uat`. It adds school-scoped library vendor ownership and
atomic catalogue, issue, return, renewal, reservation and stocktake operations. PilVidya DEV is
hosted Supabase and remains marked `n/a` for this UAT-only migration; PROD remains pending.

## Why not a rewrite

The whole frontend reaches Supabase through **one module**, `src/integrations/supabase/client.ts`,
imported by 165 files, and `src/lib/databaseConfig.ts` already carried a provider switch
(`supabase | supabase_compatible | external_api`). So rather than rewriting 655 `.from()` queries,
89 `functions.invoke()` calls, 66 `supabase.auth.*` calls and 8 realtime channels, we kept the
supabase-js wire protocol and swapped the origin. The frontend diff was **3 environment variables**.

The Supabase pieces are open source, so self-hosting them removes the SaaS dependency without
removing the compatibility. If we later want EduSpeak on standard Express+Prisma, the
`external_api` provider allows a vertical-by-vertical strangler-fig with no big-bang cutover.

## Architecture

```
Browser  (unchanged @supabase/supabase-js)
  |
nginx pilvidya.uat.pluginlive.com   (/etc/nginx/sites-available/pilvidya-uat.conf)
  |-- /            -> eduspeakreact  :3008   Vite static
  |-- /api/        -> eduspeaknode   :8086   pre-existing Node adjunct, unchanged
  '-- /sb/         -> eduspeak-sb-gateway 127.0.0.1:8100  (nginx container)
                        |-- /rest/v1      -> postgrest      v12.2.3
                        |-- /auth/v1      -> gotrue         v2.158.1
                        |-- /storage/v1   -> storage-api    v1.11.13
                        |-- /functions/v1 -> edge-runtime   v1.58.2  (111 Deno fns)
                        '-- /realtime/v1  -> 501, not deployed
                                |
                    OCI PostgreSQL 16.14  140.238.245.202:5441
                         database: eduspeak_uat
```

Compose project lives on the UAT box at `~/eduspeak-sb/` (`docker compose ps` to inspect).
Ports 3000/4000/5000 were already taken on that box, so services are remapped to 810x and only
the gateway is published, on loopback.

## What was migrated

| Object | Count |
|---|---|
| Tables | 205 |
| RLS policies | 438 (199 tables with RLS enabled) |
| Foreign keys | 108 (103 validated, 5 grandfathered — see below) |
| Triggers | 82 |
| SQL functions | 28 |
| Edge functions | 111 deployed (100 were live on Supabase; the repo carries the rest) |
| `auth.users` | 2, bcrypt hashes intact, nobody forced to reset |
| Storage | bucket `pilvidya`, 0 objects |

Schema/roles/grants scripts are in `PluginLive-Technologies/DB-Scripts` under
**`EduSpeak Postgres Migration/`** (UTC-timestamp order, PROD marked pending).

## How RLS survives without Supabase

The 438 policies call `auth.uid()` 318 times. That is not proprietary: it reads the request's JWT
claims out of a session GUC. PostgREST verifies the JWT, sets `request.jwt.claims`, then `SET ROLE`s
to `anon` / `authenticated` / `service_role`. The database enforces the policies exactly as before.

GoTrue's own migrations install an `auth.uid()` that reads **both** the legacy singular
`request.jwt.claim.sub` GUC and the modern `request.jwt.claims` JSON, so it works with PostgREST
v12 (`PGRST_DB_USE_LEGACY_GUCS=false`). Do not hand-write a singular-only version over it.

Verified by negative tests (8/8), not just positive ones: two real users cannot read each other's
`student_profiles`; `anon` reads 0 rows from `student_profiles`, `student_test_history`,
`student_question_history`.

## Gotchas hit during the migration

**Roles are cluster-wide.** `anon`, `authenticated`, `service_role` are load-bearing names — the
restored policies say `TO authenticated` — so they cannot be prefixed. They now exist on the shared
UAT cluster but hold no privileges outside `eduspeak_uat`.

**GoTrue and storage-api expect roles we do not have.** Their migrations `GRANT` to `postgres`,
`supabase_admin`, `dashboard_user`, `supabase_realtime_admin`. Our superuser is `pluatadmin`, so
those are created NOLOGIN purely to let the vendor migrations resolve.

**GoTrue must own `auth.uid()`.** If you pre-create it as another role, GoTrue's
`CREATE OR REPLACE FUNCTION auth.uid()` fails with `must be owner of function uid`.

**storage-api needs `DB_INSTALL_ROLES=false`.** With `true` it tries `CREATE ROLE` and dies with
`permission denied to create role`. Both it and GoTrue also need `GRANT CREATE ON DATABASE`.

**5 foreign keys cannot be validated.** The source project bulk-loaded rows with
`session_replication_role = replica`, so it holds the same orphans while *claiming*
`convalidated = true`. Ours are honest: created `NOT VALID`, so the constraint is declared and
enforced for new writes while legacy rows are grandfathered. Do **not** delete the orphans —
all 57 `curriculum_content` rows are orphaned and the app renders them.

- `assessment_assignments_assessment_id_fkey`, `curriculum_content_curriculum_topic_id_fkey`,
  `student_profiles_user_id_fkey`, `student_progress_user_id_fkey`, `user_roles_user_id_fkey`

**`_shared/` is not downloadable.** `supabase functions download` returns only each function's own
entrypoint, so 73 of the 100 functions had unresolved `../_shared/*.ts` imports. The repo carries
`supabase/functions/_shared/` — use the repo as the source of truth; it is a strict superset of what
was deployed.

**There are TWO checkouts of this repo on the boxes, at different commits.** Deploy functions from
`~/frontend/eduspeak-india-react/supabase/functions` (commit `7370534`), **not**
`~/api/eduspeak-india-node/supabase/functions` (commit `a3e2935`, an ancestor). The older one is
missing `admin-dashboard-data` and `database-dump`, and without them the Admin Dashboard renders
all-zero stats plus a banner reading `function 'database-dump' not found`. Both are admin-gated
(anon gets 403) and need only `SUPABASE_URL` / `SUPABASE_SERVICE_ROLE_KEY`.

**Realtime is deliberately not deployed.** It needs cluster-wide `wal_level = logical`, currently
`replica`. Changing it restarts the cluster shared with `uat_pluginlive`, so it was not done. The
gateway returns **501** on `/realtime/v1/` so supabase-js fails fast instead of hanging on a
WebSocket that will never upgrade. 8 subscriptions are affected and fall back to refresh/poll.

**`public/schema.sql` leaked the DEV project.** That static admin-export artifact had 3
`cron.schedule` URLs pointing at `bniueuuegrsgrhjlybga.supabase.co` with a DEV anon key embedded.
The app never executes it, but it shipped in the bundle. Rewritten to the gateway with the key
placeheld. **Grep the built bundle for `supabase.co` before every cutover.**

## Security findings

**Fixed here.** The hosted project grants `anon` full `DELETE/INSERT/TRUNCATE/UPDATE` on 185 tables,
and 6 tables carry no RLS at all (`institute_users`, `institutes`, `profiles`, `question_bank`,
`student_progress`, `user_roles`). Net effect on the hosted project **today**: anyone holding the
public anon key can read and write `user_roles`, i.e. grant themselves `teacher`, or truncate it.
Verified live — `GET /rest/v1/user_roles` with only the anon key returns 200 with rows.

On our stack `anon` is **SELECT-only**. No app path writes as `anon`: student registration calls
`ensureAuthSession()` (anonymous GoTrue sign-in, which yields role `authenticated`) before writing,
and the signup-time `profiles`/`user_roles` inserts run against the session `signUp()` just returned.

**Also fixed.** `student_profiles.password_hash`, `student_profiles.active_session_token` and
`parent_profiles.active_session_token` were SELECT-able through the API. Replaced table-level SELECT
with column-scoped SELECT. Reads of those columns now 403; inserts and updates still work.
This required one app change: `AdminDashboard.tsx` used `.select("*")` on `student_profiles` and now
names its 5 columns. **If you add a `select("*")` on `student_profiles` or `parent_profiles` it will
403** — name the columns.

**Still open, pre-existing.** `integration_webhooks.secret` and `status_webhooks.secret` remain
readable, because admin screens read those tables with `select("*")`. Closing them needs the same
column-naming treatment first.

**Still open, upstream.** The 6 RLS-less tables above are unchanged from the source project.
`question_bank` being anon-readable is intentional; the other five deserve review.

## Function secrets

The hosted UAT project has **no third-party secrets set at all** — `supabase secrets list` returns
only the 7 auto-injected `SUPABASE_*` values. So Razorpay, WhatsApp, Resend, VAPID, YouTube and
Lovable-backed functions already fail on UAT and our deployment matches that. `functions-secrets.env`
in `~/eduspeak-sb/` is intentionally empty and documents this. Values are staged in
`~/eduspeak-uat-migration/env.sh` (`UAT_FUNCTION_SECRETS`) but were never applied; enabling them
would make UAT start sending real WhatsApp messages and minting real payment links, so it is a
product decision rather than a migration step.

## Verification performed

- 106/106 edge functions respond; status spread 67×200, 26×400 (payload validation), 12×401, 1×500.
  The 500 is `security-regression-scan` reporting findings, and the hosted project returns 500 too.
- Headless browser over `/`, `/auth`, `/student`, `/teacher`, `/status`: all 200, non-empty `#root`,
  **zero** `pageerror`, zero failed requests, and the only external hosts contacted are Google Fonts.
- Signup → `profiles` insert → `user_roles` insert → sign-in → wrong-password rejection → anonymous
  sign-in all pass. Student registration replayed exactly as `StudentEntry.tsx` issues it
  (`insert(...).select("id, display_name").single()`) returns 201.
- Row counts reconciled: `question_bank` 2233, `student_profiles` 28, `user_roles` 45.

## Rollback

Cheap while the hosted project still exists:

```bash
ssh ubuntu@uat.pluginlive.com
cd ~/frontend/eduspeak-india-react/frontend
cp .env.uat.pre-pg-migration.bak .env.uat
docker rm -f eduspeakreact
docker run -d --name eduspeakreact --restart unless-stopped -p 3008:3008 eduspeakreact:pre-pg-migration
```

`eduspeakreact:pre-pg-migration` is the pre-cutover image. Keep the hosted Supabase project alive
and unfrozen for the whole soak; rollback stops being possible once it is deleted.

## UAT test accounts (created 2026-08-05)

EduSpeak has **two unrelated login mechanisms** — do not confuse them.

**Admin** — GoTrue email/password (`supabase.auth.signInWithPassword`) at `/admin/login`.
Dashboard entry is granted by `getAdminAccess()`, which allows either a hardcoded address in
`PLATFORM_ADMIN_EMAILS` (`src/lib/adminAccess.ts`, currently only
`prakash.chinnadurai@gmail.com`) **or** a `staff_ops_roles` row with `ops_role = 'ops_admin'`.
The second route is the one to use for new admins; the allow-list is compiled into the bundle.

| Email | Password | Grants |
|---|---|---|
| `eduspeak.admin@pluginlive.com` | `EduSpeak@Admin#2026` | `user_roles.admin` + `staff_ops_roles.ops_admin` |

**Students** — *not* GoTrue email/password. `/student-entry` takes **mobile + password**: the client
opens an anonymous GoTrue session, then calls the `student_authenticate(p_mobile, p_password_hash)`
RPC. The hash is computed client-side in `src/lib/studentSession.ts` as
`sha256("pilvidya:v1:" + password)` hex, so any seeded row must use exactly that:

```sql
-- python3 -c "import hashlib;print(hashlib.sha256(b'pilvidya:v1:Student@001').hexdigest())"
INSERT INTO public.student_profiles
  (display_name, mobile_number, password_hash, board, class_level, school_name, location, user_id)
VALUES ('Aarav Sharma','9000000001','<sha256 hex>','CBSE','8','Scott School','Chennai', NULL);
```

| Mobile | Password | Name | Class | Board |
|---|---|---|---|---|
| `9000000001` | `Student@001` | Aarav Sharma | 8 | CBSE |
| `9000000002` | `Student@002` | Diya Patel | 9 | CBSE |
| `9000000003` | `Student@003` | Rohan Iyer | 10 | ICSE |
| `9000000004` | `Student@004` | Ananya Nair | 11 | State Board |
| `9000000005` | `Student@005` | Kabir Menon | 12 | CBSE |

Seeding gotchas:
- `password_hash`, `board` **and** `class_level` must all be non-NULL. If any is NULL,
  `student_authenticate` takes the "incomplete profile" branch and returns success *without
  checking the password*.
- Leave `user_id` NULL. The RPC binds it to the caller's anonymous uid on first login and rebinds
  on later logins, so a row bound to a stale uid is not locked out — but seeding it NULL is cleanest.
- `mobile_number` is UNIQUE.

These are UAT-only credentials on non-production data. Rotate or delete before any production use.

## 2026-08-06 update — app rolled forward to `deacd151`

Pulled 410 commits (`7370534` → `deacd151`) and rolled the database forward with the repo's
141 `supabase/migrations/*.sql`.

**Migrations.** There is no `supabase_migrations.schema_migrations` ledger in our database (the
original dump was `--schema=public` only), so the migrations were replayed in filename order and
judged by their errors. 69 applied clean, 72 raised only `already exists` (204 such errors) meaning
they were already reflected in the dump. The only non-benign errors are structural and expected:

| Error | Count | Why it is fine |
|---|---|---|
| `schema "cron" does not exist` / `pg_cron is not available` | 7 | We do not run pg_cron. Those migrations only schedule jobs. |
| `publication "supabase_realtime" does not exist` | 5 | Realtime is not deployed here. |
| `pg_net is not available` | 2 | Only used by the cron HTTP calls above. |
| `no unique or exclusion constraint matching the ON CONFLICT` | 1 | `20260709143000` seeding `admin_notification_settings`; the 8 default rows already exist, so it was a no-op. |

Net schema change: 205 → **210 tables**, 438 → **494 policies**, 28 → **35 functions**.
Take a `pg_dump -Fc` backup before replaying (one is at
`~/eduspeak-pg-migration/backups/` on the DEV box).

**Re-run `03_grants.sql` and `05_sensitive_columns.sql` after any migration batch** — new tables
arrive without grants, and the column-scoped SELECT has to be re-applied.

**The student auth flow changed.** `20260713093000_student_mobile_auth_without_anonymous.sql`
moves student login off the "anonymous GoTrue session + direct table write" model onto
`SECURITY DEFINER` RPCs (`student_register_profile`, `student_authenticate`,
`student_complete_profile`, `student_claim_device_session`, `student_verify_device_session`),
each `REVOKE`d from `PUBLIC` and granted `EXECUTE` to `anon, authenticated, service_role`.
Students now authenticate as plain `anon`; no anonymous session is minted. This is a better model
and it did **not** reopen the `user_roles` write hole — `anon` remains SELECT-only there. The only
tables `anon` can now write are `assessment_alt_submissions` and `assessment_imports`, both
intentional upstream. Seeded accounts kept working unchanged.

**Upstream bug found and patched locally: blank `/student` page.** Commit `019db980`
("Restore lovable student landing") uses `GraduationCap` at `StudentDashboard.tsx:275` and `:322`
but never adds it to the `lucide-react` import, so the whole route died with
`ReferenceError: GraduationCap is not defined` and rendered an empty `#root`. Vite does not fail
the build on this, and `npm run typecheck` does not catch it either — only loading the route does.
Patched on the UAT checkout by adding `GraduationCap` to the line-9 import. **This fix is not yet
upstream**; a `git pull` will reintroduce the bug until it is committed.

**`mcp` function returns 500 and that is not a regression.** It is a Lovable auto-generated MCP
server (`npm:@lovable.dev/mcp-js`), never deployed on the hosted project (which 404s it), and not
called by the frontend.

**Verification after the roll-forward:** 22/22 routes render with zero page errors and zero
`supabase.co` requests; RLS negative suite 8/8; 111 functions probed (66×200, 27×400 validation,
13×401, 2×403 admin-gated); admin and all student logins pass end to end.

### Two runtime defects found during the 2026-08-06 roll-forward

**Sign-in 500s after an idle period — `idle_session_timeout`.** The shared UAT cluster sets
`idle_session_timeout = 600000` (10 min). PostgREST, GoTrue and storage-api hold long-lived pooled
connections that sit idle far longer than that on a low-traffic box, so PostgreSQL closes them and
the pool hands out a dead socket on the next request. Symptom: the **first** sign-in after a quiet
period returns `500: Database error querying schema`, and an immediate retry succeeds. The GoTrue
log is definitive:

```
error finding user: FATAL: terminating connection due to idle-session timeout (SQLSTATE 57P05)
```

Fixed by disabling the timeout for the four EduSpeak service roles only
(`authenticator`, `supabase_auth_admin`, `supabase_storage_admin`, `eduspeak_owner`). It is a
per-role setting, so the cluster default and every `uat_pluginlive` role are untouched. Script is in
DB-Scripts as `*__eduspeak_pg_service_role_idle_timeout.sql`. **Restart the pools after applying.**
Watch for this on any other service pooling against this cluster.

**Long functions killed mid-flight — edge-runtime supervisor limits.** The supervisor enforces CPU
and wall-clock limits *independently* of the `workerTimeoutMs` passed to
`EdgeRuntime.userWorkers.create`. With only `workerTimeoutMs` set, `principal-morning-brief` (called
from `PrincipalDashboardPanel.tsx`) logged `CPU time soft limit reached` then
`wall clock duration reached`, and the request hung until the gateway returned 502:

```
worker failure in 'principal-morning-brief': WorkerRequestCancelled: request has been cancelled by supervisor
```

Fixed in `functions/main/index.ts` by also passing `cpuTimeSoftLimitMs: 180_000` and
`cpuTimeHardLimitMs: 300_000` (and raising `memoryLimitMb` to 512). The function then returns 200.

It still takes **~172 s**, which is an upstream inefficiency rather than a migration problem: the
run issues **205 REST calls, 170 of them repeated `app_secrets` lookups** from
`_shared/llm-resolver.ts`. Individual queries are fast (~3 ms) and container egress is fine
(<0.5 s to the LLM providers), so the cost is purely the call count. Caching the secret lookups
would take it to a few seconds. The hosted project answers the same endpoint in 11.5 s only because
it still runs a much older build of that function.

## 2026-08-06 — UAT hostname renamed to `pilvidya`

`eduspeak.uat.pluginlive.com` → **`pilvidya.uat.pluginlive.com`**. The old host still resolves and
**301-redirects** to the new one (it is not a second copy of the app); remove it once nothing
references it.

DNS is **OCI Cloud DNS**, zone `uat.pluginlive.com` (not Route53 — the apex `pluginlive.com` is on
Route53, but this subzone is delegated to OCI). Added an `A` record `pilvidya` →
`129.154.248.225`, the same UAT box IP `eduspeak` already pointed at.

The hostname was baked into four places — all four had to change, and the frontend one needs a
**rebuild**, not a restart, because Vite inlines `VITE_*` at build time:

| Where | Change |
|---|---|
| `/etc/nginx/sites-available/pilvidya-uat.conf` | new vhost, copied from the eduspeak one (`/` → :3008, `/api/` → :8086, `/sb/` → :8100) |
| `/etc/nginx/sites-available/eduspeak-uat.conf` | reduced to a 301 to pilvidya on both :80 and :443 |
| `~/eduspeak-sb/.env` | `SITE_URL`, `API_EXTERNAL_URL` → pilvidya; `docker compose up -d auth` |
| `~/frontend/eduspeak-india-react/frontend/.env.uat` | `VITE_SUPABASE_URL`, `VITE_SITE_URL` → pilvidya; rebuild image |

Cert: `sudo certbot certonly --webroot -w /var/www/html -d pilvidya.uat.pluginlive.com` (expires
2026-11-04, auto-renew registered). The webroot flow needs a plain `:80` vhost answering
`/.well-known/acme-challenge/` **before** the cert exists — that block is kept in the final config
so renewals keep working.

**Gotcha — `vite preview` host allow-list.** `vite.config.ts` has
`preview.allowedHosts: [...]`. It did not include the new host, so the first rebuild served
**HTTP 403 on every route** while `/sb/*` (proxied straight past the Vite server) answered 200 —
i.e. the backend looks perfectly healthy and only the app shell is dead. Add the host there and
rebuild. This file is **committed source**, not env, so the fix belongs in the repo.

**Not a problem, but checked:** `public/schema.sql` still contains three
`https://eduspeak.uat.pluginlive.com/sb/functions/v1/...` URLs in `cron.schedule` calls
(`wellbeing-followup-reminders`, `learning-alert-scan`, `outbox-dispatch`). Those would break on a
301 — `pg_net` does not follow redirects on POST — but **neither `pg_cron` nor `pg_net` is installed
on `eduspeak_uat`**, so no such job exists. If those extensions are ever enabled, fix the URLs first.
No function body in the database references the old host.

Do **not** rename `VITE_SUPABASE_PROJECT_ID` / the JWT `ref` claim (both still `eduspeak-uat`) —
they are baked into the anon and service-role keys and the GoTrue/PostgREST `JWT_SECRET` pairing.

Verified after the rename: `/`, `/auth`, `/student`, `/teacher`, `/status` all 200 with non-empty
`#root`; headless Chromium reports **zero** `pageerror` and zero failed requests; the only hosts the
browser contacts are Google Fonts and `pilvidya.uat.pluginlive.com` (no `eduspeak.*`, no
`*.supabase.co`); anon REST read 200; GoTrue sign-in returns a token and a wrong password is still
rejected; `outbox-dispatch` edge function 200; `eduspeak.uat.*` 301s.

Rollback: `/etc/nginx/sites-available/eduspeak-uat.conf.bak-*`, `~/eduspeak-sb/.env.bak-*`,
`~/frontend/eduspeak-india-react/frontend/.env.uat.bak-*` on the UAT box, plus the previous image
`eduspeakreact:deacd151-fix`.

---

## 2026-08-12 — Convex curriculum master catalogue loaded into `eduspeak_uat`

pilvidya was handed a "Supabase SQL dump" that is in fact a **Convex JSONL export**
(`static-masters-data-dump.zip` and `prod-export-final.zip`, byte-identical for the six master
collections). It carries the curriculum catalogue that the Supabase-derived schema never had a
place for.

### What the export actually contains

| Collection | Rows | Notes |
|---|---|---|
| `boards` | 13 | CBSE, ICSE, NIOS + 10 state boards; each with `classes[]` and `subjects[]` |
| `subjects` | 942 | board × class × subject, with chapter count and weightage |
| `topics` | 5,075 | real NCERT chapter names, learning objectives, prerequisites |
| `questions` | 24,000 | 4,800 each of MCQ / TRUE_FALSE / FILL_BLANK / SHORT_ANSWER / LONG_ANSWER |
| `questionSets` | 600 | 120 each of PRACTICE / QUIZ / UNIT_TEST / MOCK_TEST / BOARD_EXAM |
| `videos` | 30,450 | 5,075 topics × 2 languages (`en-IN`, `hi-IN`) × 3 |
| **total** | **61,080** | 100% referential integrity, zero duplicate `_id` |

The other 21 collections in `prod-export-final` (assessments, subscriptions, practiceSessions,
paymentHistory, streaks, topicMastery, messages, …) are **all empty**. The only non-master rows are
7 Convex auth users — 4 anonymous, 3 email-OTP (`prakash.chinnadurai@gmail.com`,
`alwar.consulting.services@gmail.com`, `prakash@example.com`) — with no password material and no
associated data. They were deliberately **not** imported: they would be dead identities in GoTrue.

### Where it landed

Six additive tables in `public`, one per collection, every source field preserved —
`boards`, `subjects`, `topics`, `questions`, `question_sets`, `videos`. Schema:
`DB-Scripts/EduSpeak Postgres Migration/20260812T171000Z__pilvidya_curriculum_masters.sql`.
Loader: `~/pilvidya-data-import/load_masters.py` on the DEV box.

Primary keys are **`uuid5(6f1b4d2a-1f4e-5c8b-9a3d-70f2c1e4b8a1, convex_id)`**. That is the trick
that makes this cheap: cross-collection references resolve in the loader with no lookup round-trip,
and the upsert is on `convex_id`, so re-running the load updates instead of duplicating (proven —
a second run left all six counts identical). `boards` went 210 → 216 public tables; ~80 MB on disk,
almost all of it `questions` (40 MB) and `videos` (34 MB).

RLS is on for all six: read for `authenticated` only (**`anon` revoked**), write for admins via the
existing `has_role(auth.uid(),'admin')`. Verified through PostgREST, not just in SQL — anon **401**
on every table, non-admin SELECT 200 / INSERT **403**, admin INSERT 201 / DELETE 204.

Field-level verification: all 61,080 rows compared attribute-by-attribute against the source JSONL
(`~/pilvidya-data-import/verify_masters.py`) — 0 missing, 0 extra, **0 field mismatches**. All six
foreign-key relationships (including `question_sets.topic_ids[]`) have 0 orphans.

### What was deliberately NOT done, and why

The two live application tables were left untouched: `question_bank` (2,238 rows) and `topic_media`
(52 rows). Projecting the export into them is a one-command follow-up, held back because the
**content is template-generated placeholder data**, and both surfaces are user-facing:

- All 24,000 `correct_answer` values are literally `"Option 1 for <topic> (MCQ)"` /
  `"Answer for <topic> (LONG_ANSWER)"`; `source` is `"AI Generated"` on every row. `TeacherPortal`
  loads the bank as `order(created_at desc).limit(50)` with no `validation_status` filter, so
  24,000 new rows would **take over the teacher's default view** of a 2,238-row real bank.
- All 30,450 `video_url` values are YouTube **search** links (`youtube.com/results?search_query=…`),
  only **341 distinct**, and every `thumbnail_url` is literally `.../vi/placeholder/...`.
  Projection would create ~10,150 `topic_media` rows against a table that currently holds 52.
- `question_bank.board` is filtered by the app through `normalizeBoard()`, whose `BoardType` is only
  `cbse | icse | state | ib`. All 10 state boards **and NIOS** collapse into one bucket the app
  cannot tell apart — so board fidelity survives only in `public.boards`.

Related pre-existing bug worth knowing: `normalizeBoard()` returns `"state"`, but 75 existing
`question_bank` rows are stored as `"state board"` — those rows are unreachable by the app's own
board filter today.

Backup taken before the load:
`~/pilvidya-data-import/backups/eduspeak_uat-pre-masters-20260812T170953Z.dump`.

---

## 2026-08-13 — app rolled forward to `0f347d74` (111 commits)

Pulled `deacd151` → `0f347d74`. Backups first: `pg_dump -Fc` on the DEV box at
`~/pilvidya-data-import/backups/eduspeak_uat-predeploy-20260813T055338Z.dump`, image tagged
`eduspeakreact:predeploy-20260813T055338Z`, and `.env.uat` + the local-patch diff saved to
`~/pilvidya-predeploy-20260813T055338Z/` on the UAT box.

### Local patches: one retired, two still needed

- **`StudentDashboard.tsx` `GraduationCap` import — now fixed upstream.** The patch documented in
  the 2026-08-06 section can be dropped; upstream imports it correctly. Nothing to re-apply.
- **`vite.config.ts` `allowedHosts` still does NOT list `pilvidya.uat.pluginlive.com`** upstream —
  it lists only the dev and old `eduspeak.uat` hosts. This patch **must** be re-applied on every
  pull or the vite preview server 403s every route while `/sb/*` still looks healthy.
- **`public/schema.sql` still ships DEV URLs** upstream; patch re-applied. (The three remaining
  `eduspeak.uat.pluginlive.com` strings in that file are `cron.schedule` URLs and are inert —
  neither `pg_cron` nor `pg_net` is installed here.)

### Upstream shipped a build-breaking missing file

`AdminDashboard.tsx:42` does `import RolePlanAssignmentView from "@/components/admin/RolePlanAssignmentView"`
and renders it at `:1349` for the `role-plans` tab, but **that file has never existed in any commit
or branch** — `git log --all -- 'frontend/src/components/admin/RolePlanAssignmentView*'` returns
nothing and `git ls-files` has no match. `vite build` fails outright with
`Could not load .../RolePlanAssignmentView: ENOENT`, so **no bundle is produced at all** — this is a
hard stop, not a runtime bug like the `GraduationCap` one.

Unblocked with a local placeholder component at the same path that renders a "not available in this
build" card. It is **not upstream**; delete it as soon as the real file is committed. The admin
`role-plans` tab therefore shows that notice instead of the role/plan assignment UI. Everything
else in the console is unaffected — the backing edge function (`admin-manage-users`, which gained
`ASSIGNMENT_ROLES` / `normalizeAssignmentFilters` / `pickAssignmentRole` in this release) is
deployed and waiting for the real view.

### Database

All **8 new migrations applied clean, zero failures**, in filename order. Pre-checks that mattered:

| Migration | Risk | Pre-check result |
|---|---|---|
| `20260812152243` | bare `CREATE TABLE topic_practice_progress` (no `IF NOT EXISTS`) | table absent → safe |
| `20260812160816` | new `plan_menu_catalog_role_check CHECK (role IN ('student','teacher','parent'))` | existing roles are exactly those three → safe |
| `20260813040037` | `ALTER TYPE app_role ADD VALUE 'parent'` inside a `DO` block | PG16 allows it in a transaction → applied |

Net: 210 → **217 tables**, 494 → **523 policies**, 35 functions. New: `topic_practice_progress`,
`student_curriculum_progress`, `assessment_assignments.due_at`, `parent_profiles.plan_override`,
`app_role.parent`.

**Re-ran `03_grants.sql` and `05_sensitive_columns.sql`** after the batch, as required. Note that
`03_grants.sql` is blanket and re-grants `anon SELECT` on every public table — including the six
curriculum master tables added on 2026-08-12, which must stay anon-free. They were re-revoked
immediately afterwards. **Any future migration batch must repeat that re-revoke.**

**Restart the pools after a migration batch.** The first admin sign-in straight after the batch
returned `Database error querying schema` even though `idle_session_timeout=0` is set on all four
service roles; the immediate retry succeeded. Stale pooled connections, same class of symptom as
the 2026-08-06 finding, different cause.

### Upstream re-opened permissive RLS — harmless here, dangerous on hosted

`20260812000000_fix_missing_columns_and_rpc_access.sql` adds five policies with unrestricted
`true` predicates and no `TO` clause, all **new in this release**: `Public can read/insert/update
student profiles` and `Anyone can insert/update progress`. The app's own
`security-regression-scan` edge function flags them (53 criticals total).

On our stack they are **not exploitable**, because grants — not policies — are the binding
constraint. Verified live with the anon key:

| Probe | Result |
|---|---|
| `GET student_profiles.password_hash` | **401** |
| `GET student_profiles.active_session_token` | **401** |
| `PATCH student_profiles` | **401** |
| `POST user_roles` (role escalation) | **401** |
| `GET boards / topics / questions` (masters) | **401** |

`anon` holds only *column-level* SELECT on `student_profiles` (19 columns, excluding the two
sensitive ones) — that is `05_sensitive_columns.sql` doing its job. On the hosted project, where
`anon` gets blanket table grants, those same policies would be wide open.

The other 6 criticals (`rls_disabled` on `user_roles`, `profiles`, `institutes`, `institute_users`,
`question_bank`, `student_progress`) are **pre-existing, not caused by this deploy** — confirmed by
diffing `ENABLE ROW LEVEL SECURITY` in the pre-deploy dump. `anon` has SELECT-only on all six, so
the exposure is read, not write; writes are refused.

### Verification

| Check | Result |
|---|---|
| Migrations | **8/8 clean** |
| Edge functions | 112 synced, **0 boot failures** (66×200, 28×400, 14×401, 2×403) |
| Bundle | no `*.supabase.co`, no `*.dev.pluginlive.com`, `/sb` base baked in |
| Routes (headless Chromium) | 5 anon + 3 authed, all render |
| Page errors / failed requests | **0 / 0** |
| Requests to hosted Supabase | **0** |
| `/sb` responses ≥ 400 | **0** |
| Admin login | works → `/dashboard`, console renders live data (33 students with names, boards, scores) |
| Student login (`student-authenticate-profile`) | `ok:true` for 9000000001 and 9000000003 |
| Curriculum masters | 24,000 questions / 30,450 videos / 5,075 topics intact, 0 FK orphans |

The snap `chromium` on both boxes refuses to launch from an ssh cgroup
(`is not a snap cgroup for tag snap.chromium.chromium`). Use playwright's own build at
`~/.cache/ms-playwright/chromium-1208/chrome-linux/chrome`. Harness:
`~/pilvidya-data-import/e2e.cjs` on the DEV box.

Rollback: `docker run` `eduspeakreact:predeploy-20260813T055338Z` on port 3008; the previous
container is still on the box, stopped, as `eduspeakreact-old-20260813T055338Z`.

## 2026-08-14 — Pilvidya redeployed to `84d5a78b`

Advanced Pilvidya UAT by 21 commits from `0f347d74` to `84d5a78b`. Upstream now includes the real
609-line `RolePlanAssignmentView`, so the temporary placeholder was retired. The three remaining
UAT patches (`vite.config.ts` allowed host, `public/schema.sql` self-hosted URLs, and the
`DashboardHub.tsx` local adjustment) reapplied cleanly.

Applied `20260813050000_security_hardening_school_scoped.sql` transactionally with one self-hosted
compatibility correction: PostgreSQL has no `min(uuid)`, so `MIN(sp.school_id)` was replaced in the
deployment copy by `(array_agg(sp.school_id ORDER BY sp.school_id))[1]`. Upstream was not edited.
The migration scopes student progress and transport access by user/school and restricts security-
definer helpers. Re-ran `03_grants.sql` and `05_sensitive_columns.sql`, then re-revoked anon access
to all six curriculum-master tables. The 61,080 imported master rows remain intact.

Synced the TTS, translation, question-generation and secret-management functions. Important
operational correction: a raw `rsync --delete` removed the stack-only `functions/main` dispatcher,
causing temporary 502s. It was restored from the predeploy functions snapshot and must be excluded
from future syncs, like Banking's sync script does. After restoration, recent function logs show
zero boot errors and `status-public-api` returns 200.

Verification: image `eduspeakreact:84d5a78b` built with route-manifest checks passing and is live;
both sites return 200; all Pilvidya stack containers are up. Browser E2E passed five anonymous
routes, admin login, and three authenticated routes with 0 page errors, 0 failed requests, 0
hosted Supabase requests, and 0 `/sb` responses >=400. Full DB backup:
`~/pilvidya-data-import/backups/eduspeak_uat_predeploy_20260814T044541Z.dump` on the DEV box.
Rollback image: `eduspeakreact:predeploy-20260814T044541Z`; prior container retained as
`eduspeakreact-old-20260814T044541Z`.

### 2026-08-14 — ElevenLabs primary + Gemini TTS fallback enabled

`ELEVENLABS_API_KEY`, `ELEVENLABS_PIL_API_KEY`, and `GEMINI_API_KEY` are set server-side in
`~/eduspeak-sb/functions-secrets.env` (mode tightened from `664` to `600`). The global
`public.app_secrets.GEMINI_API_KEY` row was also updated because Pilvidya resolves database secrets
before environment variables. The functions container was force-recreated after the changes.

Verified ElevenLabs directly (`audio/mpeg`, non-empty MP3) and Gemini directly through
`ai-coach-tts` with `provider: "gemini"` (`audio/wav`, non-empty audio). During validation an older
invalid Gemini key in `app_secrets` initially masked the valid environment value and caused a
silent fall-through to ElevenLabs; updating the database-level secret resolved it. Secret values
are not stored in this repo.

## 2026-08-17 — redeployed to `3cf91104`

Advanced Pilvidya UAT by 110 commits from `84d5a78b` to `3cf91104`, applying five new migrations
and syncing 115 edge functions. Image `eduspeakreact:3cf91104` built on the UAT box with
`--build-arg ENVIRONMENT=uat`; route-manifest check passed all five required routes. Prior
container retained as `eduspeakreact-old-20260817T083719Z`, rollback image
`eduspeakreact:rollback-20260817T083719Z`, DB dump and `.env.uat`/functions snapshot in
`~/pilvidya-predeploy-20260817T083719Z/`.

The three local patches (`vite.config.ts` `preview.allowedHosts`, the `DashboardHub` role-badge
guard, `public/schema.sql`) survived the pull; `vite.config.ts` auto-merged because upstream only
touched the PWA icon hunk. The stack-only `functions/main` dispatcher was again excluded from the
`rsync --delete`, per the 2026-08-14 lesson.

**Dumping this database needs `pluatadmin`, not `eduspeak_owner`.** All 217 public tables are owned
by `pluatadmin`, so `pg_dump` as `eduspeak_owner` fails at `LOCK TABLE ... IN ACCESS SHARE MODE`.

### A privilege gap between two of the new migrations broke student approval reads

`20260815033259` (security hardening) **replaces** `student_profiles`' table-level SELECT for
`authenticated` with a fixed column allow-list, to keep `password_hash` and session tokens out of
reach. `20260817031435` then adds five approval columns — and they were never added to that
allow-list. The result on this stack:

```
set role authenticated; select approval_status from public.student_profiles;
ERROR:  permission denied for table student_profiles     -- 42501
```

`teacher_profiles` is unaffected because it kept table-level SELECT, so its later approval columns
were covered automatically. The client cannot degrade around this: `isMissingStudentApprovalColumn`
in `StudentEntry.tsx` only recognises `42703`/`PGRST204` *missing column* errors, and a 42501
permission denial mentions neither the column nor a schema-cache miss — so the student entry flow
hard-errors instead of falling back. Fixed by granting SELECT on the five approval columns
(`approval_status`, `approval_requested_at`, `approved_at`, `approved_by_role`, `approval_note`) to
`authenticated`. Any future migration adding a `student_profiles` column must extend that grant.

### The other four migrations

`20260816053411` adds `assessments.due_at`, backfills `student_question_history.created_at` from
`answered_at` (61 rows), and adds two indexes — fully idempotent. `20260817031435` /
`20260817082618` add the student/teacher approval columns, defaulting existing rows to `approved`.
`20260816124641` **resets a real account's password** (`prakash.chinnadurai@gmail.com`) to a value
committed in plaintext upstream; it needs `pgcrypto` in the `extensions` schema, which this stack
has. That account exists here, so the reset took effect — it is the platform-admin login, and its
new password now matches what upstream publishes.

### Edge-function auth posture

The self-hosted `functions/main` dispatcher performs **no JWT verification**, unlike hosted
Supabase, where `verify_jwt` defaults to true. Sensitive functions guard themselves and were
confirmed to return 401 unauthenticated: `database-dump`, `admin-manage-users`,
`admin-dashboard-data`, `teacher-register`, `udise-plus-export`. `parent-dashboard` is also safe —
it uses its own `requireParentSession` token check rather than the JWT.

Seven LLM-backed generators have **no auth check at all** and are callable by anyone who can reach
the host: `curriculum-generate`, `iep-goal-suggest`, `lesson-plan-generate`, `mock-test`,
`rubric-generate`, `rubric-mastery-suggest`, `timetable-generate`. On hosted Supabase the platform's
default JWT gate covers them; self-hosted, that protection is simply absent. The exposure is LLM
spend rather than data. Not changed in this deploy — adding a dispatcher-level gate (as Banking has)
risks breaking the pre-session student/parent auth flows and should be done deliberately.

Verification: all Pilvidya containers up; `/sb/rest/v1` and `/sb/auth/v1/settings` 200; zero
function boot errors; both new functions (`teacher-register`, `student-question-history-record`)
load and return 401 unauthenticated. Admin login succeeds with the migration-set password, and
authenticated reads of `student_profiles.approval_status`, `teacher_profiles.approval_status` and
`assessments.due_at` all return 200 through PostgREST. `ai-coach-tts` returns a 495 KB ID3/MPEG
MP3 (ElevenLabs). Browser E2E passed `/`, `/student`, `/teacher`, `/admin`, `/status` with 0 page
errors, 0 hosted Supabase requests, and 0 `/sb` 4xx/5xx. The bundle's only `supabase.co` match is
the literal input placeholder `https://project.supabase.co` in `DatabaseConfigPanel.tsx`.

### 2026-08-17 (later) — redeployed to `94a80e32`

Advanced Pilvidya UAT by 8 commits from `3cf91104` to `94a80e32`. **No migrations in this
release** — it is a frontend change plus one new edge function, so this was a function sync and a
frontend rebuild only. Image `eduspeakreact:94a80e32` built on the UAT box with
`--build-arg ENVIRONMENT=uat`; route-manifest check passed all five required routes. Rollback image
`eduspeakreact:rollback-20260817T110924Z`, prior container retained as
`eduspeakreact-old-20260817T110924Z`, DB dump and `.env.uat`/functions snapshot in
`~/pilvidya-predeploy-20260817T110924Z/`.

The release adds bulk student upload: `AdminStudentBulkUpload` at `/admin/students/bulk`,
`AdminBulkStudentUploadView`, a reworked `TeacherPortal`, and the edge function
`teacher-bulk-upload-students` (116 functions now deployed). The three local patches survived the
pull unchanged and the stack-only `functions/main` dispatcher was again excluded from the
`rsync --delete`.

`teacher-bulk-upload-students` is **not** affected by the `student_profiles` column allow-list
documented above: it requires an `Authorization` header, verifies the caller holds the `teacher`
role via `user_roles`, then performs every `student_profiles` read and insert through a
`service_role` client, which bypasses RLS and column privileges. It inserts `display_name`,
`mobile_number`, `class_level`, `school_name`, `location`, `board` and `school_id` only — note it
sets **no `password_hash`**, so bulk-uploaded students cannot sign in through
`student-authenticate-profile` until a password is set separately. `approval_status` falls to its
`approved` default.

Verification: unauthenticated call returns 401 `Missing Authorization header`; authenticated as
`teacher@pilvidya.in`, an empty roster returns 400 and a malformed row returns
`{"inserted":0,"duplicates":0,"invalid":1}`, so validation and the dedupe path work without writing
test rows — `student_profiles` still holds 37 rows. All Pilvidya containers up, zero function boot
errors, `/sb/rest/v1` and `/sb/auth/v1/settings` 200, and the 2026-08-17 approval-column grant
still resolves. Browser E2E passed `/`, `/student`, `/teacher`, `/admin`, `/status` and the new
`/admin/students/bulk` with 0 page errors, 0 hosted Supabase requests, and 0 `/sb` 4xx/5xx.

### 2026-08-17 (third) — redeployed to `45705df5`

Advanced Pilvidya UAT by 6 commits from `94a80e32` to `45705df5`. **No migrations** — a function
sync and a frontend rebuild. Image `eduspeakreact:45705df5`, route manifest 5/5. Rollback image
`eduspeakreact:rollback-20260817T130013Z`, prior container `eduspeakreact-old-20260817T130013Z`,
DB dump and snapshots in `~/pilvidya-predeploy-20260817T130013Z/`.

Two changes: "Fixed bulk import approvers" reworks `teacher-bulk-upload-students`, and "Fixed logo
duplication in app" touches `AppLayout.tsx` and `PluginLiveLogo.tsx`.

The bulk-upload function now stamps each inserted student with `approval_status: 'approved'`,
`approved_at`, `approved_by_role` (`teacher` or `admin`) and `approval_note`, and inherits
`school_name` / `location` / `board` / `plan_override` from the uploading teacher's profile when the
CSV omits them — with a case-insensitive match so a school typed in different casing still collapses
to the teacher's own school rather than creating a parallel one. `plan_override` falls back to the
teacher's most recent `teacher_subscriptions.plan` when the profile has none.

This still does **not** interact with the `student_profiles` column allow-list: every read and
write goes through the `service_role` client, which bypasses RLS and column privileges, and
`20260815033259` granted `ALL` on the table to `service_role`. Preconditions verified before the
sync: `teacher_subscriptions` has `teacher_profile_id` / `plan` / `started_at`, `student_profiles`
has all five approval columns plus `plan_override`, and `service_role` holds INSERT.

The `password_hash` gap noted in the previous entry is unchanged — bulk-uploaded students are now
explicitly approved but still have no credential, so they cannot sign in through
`student-authenticate-profile` until one is set.

Verification: 116 functions synced, dispatcher intact, zero boot errors; unauthenticated call 401;
authenticated as `teacher@pilvidya.in` a malformed row returns
`{"inserted":0,"duplicates":0,"invalid":1}`, so the new approver path runs without writing test rows
— `student_profiles` still holds 37. Approval columns still readable by `authenticated` (the
2026-08-17 grant holds). Browser E2E passed all six routes with 0 page errors, 0 hosted Supabase
requests, 0 `/sb` 4xx/5xx; each page renders a single logo mark, consistent with the duplication fix.

### 2026-08-18 — redeployed to `aefb9cf5`

Advanced Pilvidya UAT by 30 commits from `45705df5` to `aefb9cf5`, applying three migrations. 116
functions synced (only `admin-manage-users` changed), image `eduspeakreact:aefb9cf5`, route
manifest 5/5. Rollback image `eduspeakreact:rollback-20260818T113553Z`, prior container
`eduspeakreact-old-20260818T113553Z`, snapshots in `~/pilvidya-predeploy-20260818T113553Z/`.

The release adds admin user creation, a static PWA manifest, a language-button visibility fix, and
an `admin-manage-users` 400 fix. All three migrations applied clean, no fixup needed.

**`20260817135623` looks alarming but is a no-op here.** It loops every `public` table and, where
`authenticated` holds no table-level SELECT/INSERT/UPDATE/DELETE, grants all four. The worry was
that it would blow away the `student_profiles` column allow-list from `20260815033259` and make
`password_hash` readable again. It does not: `information_schema.role_table_grants` returns a row
when the grantee holds the privilege on *any column*, so the column-level grants satisfy the guard
and the table is skipped. Measured before applying — 0 tables of 217 would have received new
grants — and confirmed after: SELECT is still the 18-column allow-list (13 hardened + the 5
approval columns), and `set role authenticated; select password_hash from student_profiles` still
returns `permission denied for table student_profiles`.

**Pre-existing, unrelated to this release:** `authenticated` does hold table-level
`INSERT, UPDATE, DELETE, TRUNCATE, TRIGGER, REFERENCES` on `student_profiles`, including write
access to `password_hash`. Confirmed against the pre-deploy dump — the grants are byte-identical
before and after, so nothing today caused it; `20260815033259` only ever revoked SELECT. Writes are
still filtered by RLS, and `20260817135722` now adds `student_self_update`, which lets a teacher
update any student matching their `school_id` *or* their `school_name` (case-insensitive) — so a
teacher can write to those rows' `password_hash`. Worth tightening deliberately; not changed here.

`20260817135722` also adds `current_teacher_school_name()` and rewrites `student_self_select` /
`student_self_update` to match students by school name as well as `school_id`, which is what makes
bulk-uploaded students visible to the uploading teacher. `20260817135739` revokes that helper from
`anon` — verified: `anon` cannot execute it.

Verification: all containers up, zero function boot errors, admin login OK, `admin-manage-users`
401 unauthenticated and 200 with `action: list` as admin, approval columns still readable,
`student_profiles` still 37 rows. Browser E2E passed all six routes with 0 page errors, 0 hosted
Supabase requests, 0 `/sb` 4xx/5xx.

## 2026-08-20 — redeployed to `73990337`

Advanced PilVidya UAT by 18 commits from `aefb9cf5` to `73990337`. Applied both new migrations:
`20260819013857` adds the already-known `admin` enum label idempotently, and `20260819013918`
creates `is_platform_admin(uuid)` plus four admin policies across `user_roles`, `profiles`, and
`staff_ops_roles`. The enum migration required the database-admin role because `eduspeak_owner`
does not own `app_role`; it was applied on the PostgreSQL host and committed before the second file.

After the standard grant and sensitive-column scripts, the six curriculum-master tables were again
revoked from `anon`. The blanket grant script also re-granted the new helper to `anon`, overriding
the migration's explicit revoke; this was corrected after verification. Final helper permissions:
`anon=false`, `authenticated=true`, `service_role=true`. All four policies exist and the six master
tables have zero anon table grants. PostgREST/Auth/Storage pools were restarted.

The release shipped a runtime regression in `TeacherPortal.tsx`: the new Student Progress menu used
`TrendingUp` without importing it, blanking `/teacher`. A local UAT import patch was added and the
image rebuilt; preserve it until upstream adds the import. Final image: `eduspeakreact:73990337`.

Verification: route manifest 5/5; site and REST/Auth roots return 200; unauthenticated
`admin-manage-users` returns 401; all active containers are up with zero function boot errors;
browser E2E passed five anonymous routes, admin login, and `/admin`, `/teacher`, `/student` with
zero page errors, failed requests, hosted-Supabase traffic, or `/sb` responses >=400. Rollback
container/image and source/function snapshot use stamp `20260820T092140Z`; full pre-migration dump
is retained on the DB host as `~/eduspeak_uat-predeploy-20260820T092140Z.dump`.

## 2026-08-24 — redeployed to `56b821a4` (closing a deployed-vs-checkout gap)

**Git was already current; the running container was not.** `~/frontend/eduspeak-india-react` sat at
`origin/main` = `56b821a4` with 0 commits behind, but `eduspeakreact` was still serving an image
built from `73990337` — three commits back (`c4a6b6cb` JSX syntax fixes in `StudentsListView`,
`2a374721` merge-conflict resolution, `56b821a4` `useCallback` for `fetchProgress` in
`StudentProgressOverview`). A `rollback-20260822T073612Z` image tag exists with no matching
`~/pilvidya-predeploy-*` directory, so a 08-22 deploy attempt tagged its rollback and then never
swapped the container. **Check the running image tag, not just `git log`** — `git rev-list --count
HEAD..origin/main` returning 0 does not mean the box is serving that commit.

**No migrations.** `git diff 73990337..HEAD -- supabase/migrations/` is empty; the repo's 160 files
are unchanged since the last deploy. Spot-checked the newest ones against the live database:
`is_platform_admin` exists and all four `Admins …` policies on `user_roles`, `profiles` and
`staff_ops_roles` are present, so `20260819013857` / `20260819013918` remain applied.

**Edge functions were already in sync** — `diff -rq --exclude=main` between the repo's 116 functions
and the 117 in `~/eduspeak-sb/functions` (116 + the local `main` dispatcher) reported no differences,
so no function sync was needed. Only a frontend rebuild was required.

The three standing local patches survived and were built in: `vite.config.ts` `preview.allowedHosts`
including `pilvidya.uat.pluginlive.com` (without it every route 403s while `/sb/*` still looks
healthy), the `TrendingUp` import in `TeacherPortal.tsx`, and the `roleBadge` fallback in
`DashboardHub.tsx`.

Built on the UAT box as `eduspeakreact:56b821a4` with `--build-arg ENVIRONMENT=uat`; route manifest
5/5. Note the image's build output is at **`/dist`, not `/app/dist`** — the Dockerfile's `npm run
build` writes one level up, so bundle greps against `/app/dist` silently find nothing and look like
a clean result.

Verification: bundle has **no hosted `*.supabase.co` URL** and 10 self-hosted
`pilvidya.uat.pluginlive.com/sb` references; site 200 (79 ms); `/admin`, `/teacher`, `/student`,
`/status`, `/observability` all 200; `/sb/rest/v1` and `/sb/auth/v1/settings` 200; the
`student_profiles` `approval_status` read still returns 200 (the 2026-08-17 grant fix holds); all
eduspeak containers up; zero edge-function boot errors. Chromium rendered `/teacher` and `/admin`
fully — no blank screen, no page errors.

Rollback: image `eduspeakreact:rollback-20260824T035756Z`, plus `.env.uat` and a functions archive
under `~/pilvidya-predeploy-20260824T035756Z/`.

## 2026-08-24 — Virtual Tutor audio playback fixed (`64628ef7`)

Fixed the Virtual Tutor error `Failed to load because no supported source was found`. The live
ElevenLabs provider was healthy and returned valid ID3/MPEG audio, but two client-side MIME issues
corrupted it: `functions-js` parsed `audio/mpeg` responses as text, and the browser Cache API code
then labelled the MP3 bytes as `audio/wav`.

Commits `f79df747` and `64628ef7` preserve/detect the real MP3 or WAV type, repair already-mislabeled
cache entries on read, and transport edge-function audio as binary-safe `application/octet-stream`
with the actual format in `X-Audio-Content-Type`. The same binary normalization was applied to both
Virtual Tutor and AI Coach. No database migrations were added or required.

Deployed frontend image `eduspeakreact:64628ef7` and synced only
`functions/ai-coach-tts/index.ts`; the stack-local `functions/main` dispatcher remained intact.
Live Chromium verification received three ElevenLabs responses with
`application/octet-stream` / `X-Audio-Content-Type: audio/mpeg`, cached valid ID3 data as
`audio/mpeg`, decoded a 31.36-second clip (`readyState=4`), and advanced playback with no error.
Site and route smoke passed with no page errors or hosted Supabase traffic; all EduSpeak containers
are up and function logs have no boot errors.

Rollback/snapshots: `~/pilvidya-predeploy-20260824T090606Z/`; the immediately previous frontend
container is retained as `eduspeakreact-old-20260824T090606Z` and the earlier image rollback is
tagged `eduspeakreact:rollback-20260824T090039Z`.

## 2026-08-27 — redeployed to `8e58cf54` (16 commits, 7 migrations, AI proctoring + MSQ + student assessments menu)

16 commits forward from `64628ef7`. Notable: `f65db285` ships complete Student/Teacher/Admin/Parent
journeys with JEE Advanced, MSQ (multi-select) questions, file upload and AI proctoring; later
commits fix JEE Advanced exam-generation compatibility, route it around a stale exam endpoint, and
add a `student.assessments` sidebar entry with RBAC.

Frontend rebuilt on the UAT box as `eduspeakreact:8e58cf54`; served bundle `assets/index-DvTd8Ht1.js`
matches the fresh build. Local patches (`vite.config.ts` `pilvidya.uat.pluginlive.com` in
`allowedHosts`, the `DashboardHub.tsx` crash guard for `hod`/`principal` roles, `schema.sql`) all
survived the pull, staged but not committed — same pattern as prior deploys.

**7 new migrations, all idempotent (`IF NOT EXISTS` / `ON CONFLICT` / `DROP POLICY IF EXISTS`),
no destructive statements**: `fix_plan_menu_access_rls`, `add_ai_proctoring` (proctoring columns
on `assessments`, `proctoring_events`/`proctoring_sessions`/`proctoring_rules` tables, 34 seeded
rules), `add_msq_support` + `add_msq_columns` (multi-select question type on `question_bank`), two
`add_student_assessments_menu` revisions, and a bare `GRANT`.

**Trap hit while applying:** `eduspeak_owner` (the role in `~/eduspeak-sb/.env` /
`SUPABASE_DB_URL`) does **not** own the application tables — `pluatadmin` does (the same shared
OCI-cluster admin role documented in [[project_pilvidya_uat_demo_logins]] for `auth.*`/`user_roles`).
Running migrations as `eduspeak_owner` fails with `must be owner of relation` / `permission denied
for table` on every DDL statement. Connect as `pluatadmin` instead (creds in
`~/scripts/rw-query.sh` on the ops box, `uat` case — same host/port/user/password, just override
`-d eduspeak_uat` since that script defaults to `-d uat_pluginlive`).

**`add_ai_proctoring` is not idempotent** — its `CREATE POLICY` statements have no `DROP POLICY IF
EXISTS` guard (unlike the sibling `fix_plan_menu_access_rls` migration, which does this correctly).
It had already fully applied in a prior partial deploy attempt (all 3 tables, 8 indexes, 8 policies,
34 rules present before this run); re-running it inside `--single-transaction` hit `policy ... already
exists` on the second `CREATE POLICY` and rolled back harmlessly (everything it touches is otherwise
`IF NOT EXISTS`/idempotent, so the rollback lost nothing — the DB was already in the target state).
Confirmed via direct column/policy/row-count queries rather than trusting the rollback message. Not
fixed upstream; worth a `DROP POLICY IF EXISTS` pass if this file is ever replayed from empty.

PostgREST (`eduspeak-sb-rest`) was restarted to pick up the new columns/tables immediately rather
than waiting on `NOTIFY pgrst`. Verification: site/`/admin`/REST/Auth all 200, all containers up,
live parent OTP login (`9100000010` / `1234`) reached the Dashboard Hub with a "Welcome to
NovaFamily" toast and zero page/network errors. No PROD — EduSpeak/PilVidya has no PROD.

Rollback snapshot: `~/pilvidya-predeploy-20260827T023826Z/` (DB dump, function set, `.env.uat`,
local-patch diff).

## 2026-08-28 — the three local patches are now upstream (`d7836bb3`)

The three standing local patches on `~/frontend/eduspeak-india-react` were committed and pushed to
`origin/main` as `d7836bb3`. **There are no source local patches left to reapply after a pull.**

| File | What it fixes |
|---|---|
| `frontend/public/schema.sql` | three `cron.schedule` blocks embedded a **live hosted-Supabase anon JWT** plus the hosted project URL — in a file served publicly out of `frontend/public`. Key replaced with an `<ANON_KEY>` placeholder, URLs repointed at the self-hosted `/sb` gateway |
| `frontend/src/pages/DashboardHub.tsx` | `roleBadge[currentRole]` used a `\|\| "dashboard"` fallback that only catches an *empty* role, not an unknown one — signing in as `hod` or `principal` returned `undefined` and the next `.icon` access threw, **blanking the page**. Both roles added; the fallback now applies to the lookup result, not the key |
| `frontend/vite.config.ts` | adds `pilvidya.uat.pluginlive.com` to `preview.allowedHosts`; without it Vite 403s every route after the host rename while `/sb/*` keeps returning 200 and looks healthy |

`frontend/package-lock.json` still shows as modified on the box — that is npm-version noise (`libc`
fields dropped by the older npm on the UAT host), not a real change. Leave it uncommitted.

Post-pull check is now: **`git status` shows only `frontend/package-lock.json`.** Anything else
modified means a patch regressed. Earlier sections of this doc that describe these three as
permanent uncommitted patches are superseded by this entry.

## 2026-09-02 — Virtual Tutor voice: 14s wait and "reads the whole page" were one bug (`37ad29a2`)

Two reports against `/tutor` — "Preparing voice" took far too long, and pressing **Tutor voice** on a
card seemed to read the whole page instead of that card. Both had the same cause.

`requestElevenLabsSpeech` in `supabase/functions/ai-coach-tts/index.ts` injected the persona and
pronunciation paragraph **into `text`** for `eleven_v3`. **v3 only honours short bracketed audio tags
like `[warm]`; a full instruction paragraph is treated as content and spoken aloud.** Transcribing
the generated MP3 back through Gemini proved it — every clip opened with:

> "Read this aloud entirely in English with a warm Indian female school teacher voice. Use the en-IN
> speech locale for pronunciation, rhythm, numbers and local language phonemes. … Speak in Indian
> English."

…before a word of the lesson. A 120-character sentence produced **36.4 seconds of audio instead of
~7**, so most of the wait was the model narrating its own configuration, and to a listener it sounded
like the tutor was reading the page rather than the card.

Accent/persona already come from the configured voice ID and `voice_settings`. The injection is
removed.

Two further cuts:

- **Model order is now per language.** `eleven_turbo_v2_5` answers in ~0.5s vs `eleven_v3` at ~4s,
  but the fast models only cover ElevenLabs' 32-language set — of the languages this app ships **only
  English, Hindi and Tamil are in it.** Telugu, Kannada, Malayalam, Gujarati, Marathi, Bengali, Odia,
  Assamese, Urdu, Nepali and Punjabi exist **solely in eleven_v3**, so those keep v3 first rather
  than silently getting a model that cannot speak them. Do not "simplify" this back to one list.
- **Output format `mp3_44100_128` → `mp3_22050_32`** — indistinguishable for speech, ~¼ the bytes.

Measured on UAT, same sentence:

| | time | size | audio |
|---|---|---|---|
| before | 14.0s | 583 KB | 36.4s, opens with the instruction paragraph |
| after | **0.9s** | **29 KB** | 7.2s, opens with the actual sentence |

Verified by transcribing the output back: English 0.9s, Hindi 0.5s, **Telugu still routes through
v3 (5.3s) and returns correct Telugu with no preamble.**

**Per-card playback was never miswired** — `VirtualTutor.tsx` already calls
`speakMessage(msg.content, idx)` per bubble. The one genuine "whole page" case left is **lesson
mode**, where `setLessonMessages([{ role: "assistant", content: lessonText }])` puts the entire
lesson in a *single* message, so its one button legitimately reads all of it.

The Gemini and OpenAI providers build a similar prompt string, but a natural-language style prefix is
their documented TTS interface rather than a defect — left alone.

## 2026-09-02 — "YouTube key is wrong" on /student/curriculum: the key is valid, the quota is gone

The curriculum page showed *"YouTube videos could not be fetched; search links are shown as
fallback."* The key is **not** wrong. Proven by splitting the two failure modes:

| Call | Quota bucket | Result |
|---|---|---|
| `search.list` | Search Queries per day | **429 quota exceeded** |
| `videos.list` | general | **200, returns the video** — so the key authenticates fine |

An invalid key fails *both* with 400/403. Only `search.list` is blocked, which means daily search
quota, not a bad credential. **Always test `videos.list` before concluding a YouTube key is wrong.**

**PilVidya and Banking share the same key and therefore the same 10,000-unit/day project quota.**
PilVidya reads it from `public.app_secrets` (`name='YOUTUBE_API_KEY'`, `school_name IS NULL`, with a
per-school override and `Deno.env.get("YOUTUBE_API_KEY")` as last resort); Banking reads the same
value from `llm_provider_configs`. The Banking module-video backfill run earlier the same day
consumed the entire daily search allowance, so PilVidya's curriculum videos started failing as a
side effect — the two apps starve each other.

**Give the two apps separate Google Cloud projects/keys.** Otherwise any bulk job in one silently
breaks video fetching in the other, and the surfaced message ("could not be fetched") gives no hint
that quota is the cause — the same silent-429 trap documented for Banking.

Quota resets at midnight Pacific.

**Resolved 2026-09-02 — the two apps now have dedicated keys:**

| App | Key | Project | Stored in |
|---|---|---|---|
| **PilVidya** | `AIzaSyAYeE6qO1…` | `167734609581` | `app_secrets` (`name='YOUTUBE_API_KEY'`, `school_name IS NULL`) |
| **Banking** | `AIzaSyBKcVhGAp…` | `438222755561` | `llm_provider_configs` (`provider_key='youtube'`) |

They were previously the other way round *and* sharing, so a Banking backfill drained PilVidya.
Each app now has its own 10,000-unit/day bucket and cannot starve the other. Verified there is no
per-school `app_secrets` override and no `YOUTUBE_API_KEY` in the container env, so the global row is
the only source — the edge function reads it per request, so **no redeploy or restart is needed** to
change it.

## 2026-09-02 — 403 on `student_curriculum_progress` upsert: 19 students had no auth user

`POST /sb/rest/v1/student_curriculum_progress?on_conflict=…` returned **403** for some students. Not
a policy bug and not a grants bug — both were verified correct first:

- Grants: `authenticated` already holds `SELECT/INSERT/UPDATE/DELETE` on the table.
- Policies: `scp_student_write_own` allows `student_profile_id = current_student_profile_id()`.

The helper is the weak link:

```sql
CREATE FUNCTION public.current_student_profile_id() RETURNS uuid AS $$
  SELECT id FROM public.student_profiles WHERE user_id = auth.uid() LIMIT 1
$$;
```

**19 of 38 `student_profiles` rows had `user_id IS NULL`** (all seeded/created before the binding
code existed — March to 2026-08-05). For those students the helper returns NULL, so
`student_profile_id = NULL` is never true and *every* write 403s while reads still work.

Login already fixes this going forward — `mintStudentSession()` in
`supabase/functions/student-authenticate-profile/index.ts` creates the auth user
(`student.<mobile>@eduspeak.local`) and writes `student_profiles.user_id`. The legacy rows simply
predate it. Backfilled all 19 the same way (find-or-create by that deterministic email, then bind);
**19 linked, 19 auth users created, 0 failures.**

**Also found and fixed: two different students shared one `user_id`** — `Rahul Sharma`
(`9876543211`) and `Pratam` (`9702999791`) were both bound to `72c6dba3…`, an orphan auth user with
**no email and no metadata**. Because the helper is `LIMIT 1` with no `ORDER BY`, one of the two
would always 403 and the resolution could flip between them — a data-isolation hazard, not just an
availability one. Each now has its own auth user.

Final state: **38 profiles, 38 distinct `user_id`, 0 unlinked, 0 shared.** Verified end-to-end by
minting a real magic-link session for a previously-broken student (`9000000002`) and replaying the
exact upsert — **HTTP 201**. Test rows were deleted afterwards.

**Worth adding: a unique index on `student_profiles.user_id`.** Nothing currently stops two profiles
pointing at the same auth user, which is how the orphan-binding above went unnoticed. That is a
schema change and so needs the `db-script-push` flow; not applied here.

Diagnostic recipe for this class of 403: check grants, then policies, then **the SECURITY DEFINER
helper the policy calls** — the helper returning NULL looks identical to "policy denies you".

## 2026-09-03 — `/teacher#assessments` crashed: `ReferenceError: Switch is not defined` (`e8a1ae40`)

The Teacher Assessments tab hit the error boundary ("This screen needs to restart"). Console:

```
ReferenceError: Switch is not defined
  at TeacherPortal-Di3e0YVI.js
[react-render-failure] ReferenceError: Switch is not defined
```

`TeacherPortal.tsx` renders `<Switch>` for the **AI Proctoring** toggle but **never imported it** —
the file contained exactly one occurrence of the word `Switch`, the JSX tag itself. Three other
pages (`CompetitiveExam`, `Compliance`, `ParentDashboard`) import it correctly; this one was missed.
Undefined identifier → render throws → the whole tab unmounts.

A repo-wide scan comparing JSX tags against the ui-kit's exports found **one more of the same
defect**: `src/components/teacher/StudentsListView.tsx` uses `<Label>` in the bulk-reject dialog
without importing it, which would blow up that dialog identically. Both fixed; the scan now reports
zero.

**Why nothing caught it before runtime — worth fixing at the tooling level:**

- Vite/esbuild strips types and never type-checks, so the bundle builds and ships happily.
- **`npx tsc --noEmit` at the repo root checks *nothing*.** The root `tsconfig.json` is
  `{"files": [], "references": [...]}` — it delegates to `tsconfig.app.json`. A bare `tsc --noEmit`
  exits 0 having examined zero files, which reads exactly like "no type errors". Use
  **`npx tsc --noEmit -p tsconfig.app.json`** (that run surfaces 3 real syntax errors in
  `src/test/staffAuth.principal.test.tsx`).

**Build gotcha:** `npm run build` runs `eslint src/pages/Observability.tsx --max-warnings 0` before
`vite build`, and the checkout was missing `eslint-plugin-react`, so the build died with
`ERR_MODULE_NOT_FOUND` before compiling anything. `npm install` first. The build also ends with
`scripts/check-route-manifest.mjs`, which confirmed all 5 required routes including
`/teacher → TeacherPortal`.

**Not deployed.** The fix is committed and pushed, and the bundle builds clean, but the running
`eduspeakreact` container is still `eduspeakreact:8e58cf54` — **57 commits behind** the checkout.
Rebuilding the image to ship this two-line fix necessarily ships those 57 previously-undeployed
commits too, which is a far larger release than the bug warrants and needs an explicit decision.

## 2026-09-03 — "Publish failed: there is no unique or exclusion constraint matching the ON CONFLICT specification"

Teacher Portal → Create Test → **Publish to students** failed every time with Postgres **42P10**.

`TeacherPortal.tsx` upserts the generated questions with

```ts
.from("question_bank")
.upsert(insertRows, { onConflict: "question,subject,class_level,board,language,mode" })
```

but `question_bank` carried **only a primary key on `id`**. The nearest index,
`idx_question_bank_unique`, covers **five** of those columns and **omits `board`**, so it does not
satisfy the ON CONFLICT target — Postgres rejects the whole statement, no questions are written, and
publish fails. The other upsert in the same flow (`assessment_assignments` on
`assessment_id,student_profile_id`) was always fine; its unique constraint exists.

Fixed by adding the matching index:

```sql
CREATE UNIQUE INDEX IF NOT EXISTS question_bank_natural_key_idx
  ON public.question_bank (question, subject, class_level, board, language, mode);
```

**Safe to add with no cleanup** — checked first: 2388 rows, **no NULLs** in any of the six key
columns, **zero duplicate groups** over them, and max combined key size 738 bytes (btree limit is
~2704, so the `text` question column indexes fine at current lengths).

Verified through PostgREST with a real teacher session: the same upsert returns **201 then 200** on a
repeat, i.e. the conflict target resolves and the operation is idempotent. Probe row deleted after.

**This one needed no frontend deploy.** The failure was server-side, and the running
`eduspeakreact:8e58cf54` bundle already sends exactly
`question,subject,class_level,board,language,mode` (confirmed by grepping the container's built
assets), so the index fixes the deployed app immediately.

Pushed to `DB-Scripts` as
`EduSpeak Postgres Migration/20260903T095110Z__pilvidya_question_bank_natural_key_unique_index.sql`
(`a681fad`) and into the app repo's `supabase/migrations/` (`e82c3028`) so a fresh environment gets
it too. PROD marked pending — no PilVidya PROD exists.

**Left deliberately in place: `idx_question_bank_unique`.** It is *stricter* than the new index
because it ignores `board`, so the same question text cannot exist for two different boards. Whether
that is intended is a data-model decision, not a bug fix. While it stands, a legitimately cross-board
insert raises a duplicate-key error that the calling code swallows (`if (uploadError &&
!/duplicate key|unique constraint/i.test(...)) throw`), so the row is **silently skipped rather than
reported**. Worth a decision.

## 2026-09-09 — redeployed to `f85e3340` (123 commits, curriculum/video schema rollout)

PilVidya UAT was rebuilt on the UAT host from `PluginLive-Technologies/eduspeak-india` `main` and is
serving image `eduspeakreact:f85e3340`. The self-hosted function tree was synchronized from the same
revision (140 repo functions plus the edge runtime's `main` entrypoint), then the functions and
PostgREST containers were restarted.

The release adds the student lesson/portal journey, expanded foreign-language delivery, competitive
exam modes and persisted attempts, AI curriculum artifacts, governed video assembly/provider health,
topic-media search/cache, and hardened student/teacher login failure handling.

**Migration reconciliation was required.** The checkout had accumulated both real incremental
migrations and Lovable baseline/cleanup files. Cleanup/consolidated scripts were deliberately not
run. Each relevant incremental file was run in its own transaction so an incompatible file could not
partially apply. The foundational 2026-08-28 through 2026-08-31 migrations were applied before their
September dependants. New release tables now present include `ai_content_jobs`,
`curriculum_artifacts`, `video_provider_attempts`, `ai_generation_cost`,
`competitive_exam_attempts`, `foreign_language_skill_attempts`, `video_assembly_jobs`,
`provider_health_checks`, and `video_verification_audit`.

The latest `20260909013823` migration assumed a fresh hosted-Supabase schema: `topic_media` already
existed with fewer columns, and helper functions `is_staff(uuid)` / `set_updated_at()` did not exist.
`CREATE TABLE IF NOT EXISTS` does not add missing columns, so replaying it verbatim rolled back at the
trigger. UAT was reconciled by adding the eight intended topic-media governance columns, installing
enum-compatible helper functions, then replaying the migration transactionally. `topic_media` now has
25 columns and the verification audit table, RLS policies, grants, index, and update trigger are live.

After the batch, the self-hosted grant baseline (`03_grants.sql`) and sensitive-column restrictions
(`05_sensitive_columns.sql`) were reapplied. A predeploy public-schema dump, function archive, env
copy, source SHA, and rollback image are under
`~/pilvidya-predeploy-20260909T070827Z/`; rollback image tag is
`eduspeakreact:predeploy-20260909T070827Z`.

Verification: production bundle built successfully and its route-manifest check passed all five
required routes. The test suite retains one known Wan2GP compatibility assertion failure; all other
tests pass. Public root, student entry, teacher auth, teacher, student, status, REST and Auth endpoints
return 200; frontend and all five Supabase-compatible containers are healthy. Empty-payload probes of
`student-authenticate-profile`, `curriculum-videos`, and `topic-media-curate` return their expected
400/400/401 validation/auth responses, confirming the deployed handlers load.

### Post-deploy fix: student login succeeded, then device-session claim failed

The first live student login after this rollout displayed the misleading message *"Student password
is not synced with login yet"*. The password was accepted: the authenticate function returned 200,
the magic-link exchange returned 200, and GoTrue created the session. The following
`student_claim_device_session` RPC returned 400 because migration
`20260907021742_2cc71722-babe-4bf2-89e3-645e6678518f.sql` had replaced the function with a version
that writes `student_profiles.updated_at`; that column does not exist in the migrated UAT schema.

The RPC now updates only `active_session_token` and `session_updated_at`, retains the `auth.uid()`
ownership check and non-empty-token validation, and is executable only by `authenticated` and
`service_role`. Verified with the affected profile (`9820065335`) using a freshly minted real user
JWT: the exact RPC now returns **HTTP 200 / `true`**. The durable follow-up migration is
`20260909T090007Z_fix_student_claim_device_session.sql`.

## 2026-09-12 — redeployed to `0c8d30fc` (school tenancy and journey repairs)

PilVidya UAT advanced 26 commits from `f85e3340` to `0c8d30fc`. The release adds school branch/board
management, teacher content reach reporting, lesson completion and assessment-journey repairs,
parent-login navigation, competitive-exam persistence repairs, and updated student/staff RLS.

Nine new migration files were preflighted transactionally. Six applied directly. The school
foundation required a UAT-compatible function replacement preserving the existing
`can_access_school(_school_id uuid)` parameter name and using `parent_student_links.verified_at`.
The storage policy migration applied without its drifted student-profile column grant; sensitive
column grants remain governed by the self-hosted baseline. The final question-set policy was not
applied because this schema has no `question_sets.teacher_profile_id`, so applying it would have
failed and provided no valid ownership predicate.

The frontend was rebuilt from `frontend/.env.uat` and is serving image
`eduspeakreact:0c8d30fc-uat`; using the repository-root `.env` is unsafe because it still contains
the hosted development project. The final image contains the PilVidya UAT `/sb` origin and no DEV
or hosted-project URL. Functions were synchronized and restarted. Root, student entry, teacher
auth, status, REST/Auth, and representative function probes are healthy.

Rollback assets: `~/pilvidya-predeploy-20260912T090241Z/` on the app host, plus
`~/pilvidya-public-predeploy-20260912T090241Z.dump` on the UAT database host.

## 2026-09-15 — outage recovery + redeployed to `e32c835b` (12 commits from `0c8d30fc`)

**Outage:** all `eduspeak-sb-*` containers (gateway, rest, auth, functions, storage) and the
`eduspeakreact`/`eduspeaknode` app containers had been fully removed from the UAT box — not
stopped, gone from `docker ps -a` entirely — most likely due to the box sitting at 93% disk
(9.0G free on `/`). The external OCI Postgres (`eduspeak_uat`) was untouched throughout, so no
data was lost; this was purely a container-layer outage.

**Recovery:** `docker compose up -d` in `~/eduspeak-sb` recreated gateway/rest/auth/functions/
storage from the existing compose file (this stack has no local `db` service — data lives on
`140.238.245.202:5441`). `eduspeaknode` had no image at all; rebuilt from the (stale, `73990337`)
`~/api/eduspeak-india-node/backend` checkout with `--build-arg ENVIRONMENT=uat` — deliberately
**not** pulled forward, since this legacy Node adjunct has been "pre-existing, unchanged" through
every redeploy cycle in this doc; jumping it 935 commits to match the frontend repo's head was out
of scope for an outage-recovery restore.

**Redeploy:** frontend advanced from `0c8d30fc` to `e32c835b` (12 commits: role-scoped navigation,
final demo flow, Class 12 demo portal, lesson coach + school oversight, preview-recovery/language
video hardening, regression coverage). No local patches remain to reapply (retired 2026-08-28).

One new migration, `20260913115748_38b9246f...sql`, seeds a demo Class 12 student + three
curriculum_content rows for a hosted-dev schema shape. **Not applied** — the demo student's
`school_id` FK targets a school that doesn't exist in UAT (`schools` is still empty, same drift as
2026-08-27), and the curriculum_content columns it writes (`title`, `resources`, `is_global`,
`content_standard`, `origin`, `state_code`) don't exist on UAT's actual `curriculum_content` table
(which instead has `curriculum_topic_id NOT NULL`, `videos`, `qbank_quiz_refs`, etc. — a materially
different shape, not a simple missing-column patch). Skipped per the standing precedent of not
force-applying migrations written against a schema UAT has diverged from; this is pure demo seed
content, not required functionality. Applied as `pluatadmin` via the ops box's `rw-query.sh`
pattern (`-d eduspeak_uat` override), same as the 2026-08-27 lesson requires.

Edge functions synced (141 function dirs, `rsync -a --delete --exclude='main/'`, dispatcher
untouched) and the functions container restarted. Frontend rebuilt from `frontend/.env.uat`,
image `eduspeakreact:e32c835b-uat`, verified clean of hosted/DEV Supabase URLs (only a
`project.supabase.co` placeholder string in an admin settings form input, not a live endpoint).

Verification: root, `/student-entry`, `/auth`, `/admin/login`, REST, Auth-health all 200;
`eduspeaknode` healthy at `:8086/health` directly (note: nginx only proxies `/api/`, not a bare
`/health`, so probing through the vhost 404s — pre-existing routing shape, not a regression);
`student-authenticate-profile` with an empty payload returns HTTP 200 with `{"ok":false,"error":
"mobile and passwordHash are required"}` (this function reports validation failures in the body
rather than via HTTP status — confirms the handler loads).

Backups: `~/eduspeak-sb/functions.bak-20260915T053205Z/` (pre-sync function tree).

**Open item:** the UAT box is at 93% disk (9.0G free), which most plausibly explains why the
container layer was wiped out from under both PilVidya and Banking on 2026-09-14/15. Worth a
disk-cleanup pass (`docker builder prune`, old `*-predeploy-*`/`*-dist-backup-*` directories) —
not done as part of this recovery since it wasn't asked for.

## 2026-09-19 — restored after the 09-16 teardown + redeployed to `8c042971` (33 commits, 7 migrations)

PilVidya UAT had been deliberately torn down on 2026-09-16 (vhosts unlinked, containers **and
images** removed; the OCI database untouched). Brought back on request and advanced from
`e32c835b` to `8c042971` in the same pass. Predeploy dump
`~/pilvidya-data-import/backups/eduspeak_uat_predeploy_20260919T015136Z.dump` (DEV box);
env/functions snapshot `~/pilvidya-predeploy-20260919T015136Z/` (UAT box); the exact SQL applied
is in `~/pilvidya-data-import/newmigs/20260919T015136Z/*.uat.sql` next to the `*.upstream.sql`
originals (DEV box).

**Restore recipe** (nothing was scripted before; this is the whole thing): `docker compose up -d`
in `~/eduspeak-sb`; `rsync -a --delete --exclude='main/'` the repo's `supabase/functions/` into
`~/eduspeak-sb/functions/`; frontend image built from `frontend/` with the three `VITE_SUPABASE_*`
values from `frontend/.env.uat` passed as `--build-arg` (the Dockerfile declares only those three;
`.env*` is dockerignored, so build-args are the only way in — `VITE_API_URL` is unused outside a
`.bak` file, `VITE_SITE_URL` is unread) → `docker run -p 3008:80`; `eduspeaknode:uat` rebuilt from
the still-stale `~/api/eduspeak-india-node/backend` (`--build-arg ENVIRONMENT=uat`) → `-p 8086:5001`;
re-symlink `pilvidya-uat.conf` + `eduspeak-uat.conf` (301) into `sites-enabled`, reload nginx.

**Release content:** Trainer Journey (RBAC, `trainer-register` function, trainer profiles/
subscriptions/institute mappings, skill growth), Foreign Language P1–P6 (unified
`learning_content` repository + `resolve_learning_pack()`, per-skill `student_skill_progress` +
`record_skill_attempt()`), CEFR/AI-adaptive FL framework, competitive exams + 3D video generation
columns, quiz→`student_progress` wiring via `save_lesson_progress`, teacher Lessons tab, logo text
cleanup, and two "comprehensive repair" migrations written against the hosted-dev schema.

**Migration reconciliation (all seven applied, each in its own transaction, as `pluatadmin`):**

| File | On UAT |
|---|---|
| `20260914050000_trainer_journey_core` | **Partial.** `module_mappings` skipped — it FKs `curriculums`, `modules`, `departments`, none of which exist here (this is a schools-tenancy app; `institutes` does exist). The `skill_growth` "trainers can view their students" policy skipped — joins `student_institute`, also absent. `trainer_institutes`, `trainer_plans`, `assessment_mappings`, `skill_growth` created. |
| `20260914060000_trainer_profiles_and_subscriptions` | Verbatim. |
| `20260916090000_unified_learning_content_model` | Verbatim (all six helper functions it calls already existed). |
| `20260916110000_fl_p3_p6_support` | Verbatim. |
| `20260916120000_repair_missing_core_tables` | Effectively a no-op — every table it "repairs" already existed from 09-09. Its two `USING (true)` policies on `student_question_history` were **not** applied; UAT keeps the scoped `sqh_*` policies. |
| `20260916150000_comprehensive_repair_v2` | **Adapted.** `CREATE EXTENSION pg_cron / pg_net` removed (not installable on this cluster). Because every table it targets pre-existed, `CREATE TABLE IF NOT EXISTS` could not add the columns the rest of the file assumes, so these were added explicitly: `schools.is_public` (needed by its own "Public can read public schools" policy — note `anon` already holds SELECT on `schools` via `03_grants.sql`, so anonymous school listing is now live, which is what the signup school-picker wants), `curriculum_artifacts.deleted_at`, `ai_video_assets.deleted_at`. `student_progress.deleted_at` / `teacher_profile_id` came from its own DO blocks. The `UPDATE assessment_assignments SET deleted_at` was dropped (the file never adds that column). **Deliberately not applied:** its policies on `student_progress`, `student_curriculum_progress` and `curriculum_artifacts` — each is "any row where the caller has *a* teacher profile", i.e. any teacher reads every school's data, which would silently undo the 09-12 school-tenancy policies (`can_access_student`, `can_access_school`). The `fee_invoices` student/parent read-own and `live_classes` class-scoped read policies were applied. The unique index on `curriculum_artifacts (topic, board, class_level, subject)` applied cleanly (0 duplicate groups). |
| `20260919120000_populate_user_roles` | Upstream file is **syntactically broken** — it contains literal `\$\$` (escaped dollar quotes, from the "remove backticks" fix-up commits) and will not parse anywhere. Fixed in the deployment copy. Its admin seed then inserted 0 rows because it guards on "any `user_roles` row for this user" and `prakash.chinnadurai@gmail.com` already held `principal`; added the `admin` row manually (`UNIQUE (user_id, role)` allows both), which is the file's stated intent. Its three new policies were added alongside the existing `is_platform_admin`-based ones. |

`03_grants.sql` and `05_sensitive_columns.sql` reapplied afterwards; `password_hash` is still not
SELECT-able by `authenticated`.

**Upstream defect found:** `calculate-skill-growth` reads `ai_practice_sessions`, a table no
migration in the repo creates, so it returns 500 (`42P01`) on every call. Nothing in the frontend
or other functions invokes it, so it is dead code rather than a live break. Not patched.

Verification: `/`, `/student-entry`, `/auth`, `/admin/login`, `/status`, `/sb/rest/v1/`,
`/sb/auth/v1/health` all 200; `eduspeak.uat` 301 → pilvidya; `eduspeaknode` `/health` ok; bundle
contains no hosted/DEV Supabase URL (only the `project.supabase.co` placeholder string); all eight
new tables reachable through PostgREST (200, not 404); 147 function dirs synced, dispatcher intact,
0 boot errors; `trainer-register` → 401 unauthenticated, `student-authenticate-profile` → its
validation body. Browser E2E (`~/pilvidya-data-import/e2e.cjs`): 5 anonymous routes + admin login
+ 3 authed routes, 0 page errors, 0 failed requests, 0 `supabase.co`, 0 `/sb` ≥400.

Images: `eduspeakreact:8c042971-uat`, `eduspeaknode:uat`. Banking remains down (stopped 09-18,
volumes intact).

### 2026-09-19 (later) — `de0bbdb5`: DB-only delta, no rebuild

Upstream grew `20260916150000_comprehensive_repair_v2.sql` by 249 lines (11 admin-dashboard /
notification / OTP tables). Every one of those tables already existed on UAT, so the delta is
grants + policies only; applied from `~/pilvidya-data-import/newmigs/20260919T015136Z/*.delta_de0bbdb5.*`
with two omissions: the `mobile_otps` policies (`INSERT TO public WITH CHECK (true)` and a read
policy whose predicate ends in `OR true` — any signed-in user could read every OTP hash; the table is
only touched by the `parent-request-otp` / `parent-verify-otp` functions via `service_role`, so no
client needs either) and the `app_usage_events_staff_read` replacement (UAT keeps the
`can_access_sprint_school`-scoped version from 09-12; upstream's is admin-only). Grant baseline
reapplied, PostgREST `SIGUSR1`'d, checkout fast-forwarded. No frontend or function files changed.

**Nightly prune, for the record:** the 09-16 image loss and the 09-19 banking container loss are
both `/usr/local/bin/system-cleanup.sh` (root cron 03:00: `docker image prune -af`,
`docker container prune --filter until=24h`). Rollback images tagged `eduspeakreact:predeploy-*` do
**not** survive the night unless a container is running from them; keep the DB dump + `.env` +
functions snapshot as the real rollback, and treat any "stopped, restore later" plan as a same-day
plan.

## 2026-09-22 — redeployed to `25027487` (19 commits, 2 migrations)

Upstream `main` had drifted into a genuinely messy state since 09-19: the same
`prakash.chinnadurai@pluginlive.com` workspace that shipped Banking's broken `super_admin` enum
rewrite (see `banking-job-readiness.md` 2026-09-21) committed the identical migration here too
(`6086f326` "Fix has_role function, add super_admin to enum...") and then **self-reverted it**
two commits later (`e2d84635`) before it reached this deploy — confirmed clean by diffing
`6086f326~1..e2d84635` for any surviving trace and `git grep`-ing origin/main for
`temp_app_role`/`DROP TYPE.*app_role`: none found. Also present at repo root (harmless, not
pulled into the working state we build from): eight dangling gitlink entries to sibling apps
(`bankingjobreadiness`, `corporatejobs`, `neobank-digital-india`, etc., no `.gitmodules` so git
doesn't try to resolve them) and dozens of committed scratch/debug files
(`check_braces6.cjs`, `convex-export.zip`, `test-results.txt`, ...). Worth flagging upstream;
did not touch any of it — `src/`, `supabase/`, `frontend/` are still real files at the root and
build correctly regardless.

**Migration `20260916150000_comprehensive_repair_v2.sql` grew again** (+517 lines: `mock_tests`,
a broken `assessments` stub, 3D-video-infra tables, billing/plan tables, `school_events`,
`institutes`/`institute_users`). Same root cause as every prior entry in this file — written
against a fresh/hosted schema assumption, not this UAT database — but this time at much larger
scale. Full dry-run against a rollback transaction surfaced **eleven** places where a
`CREATE TABLE IF NOT EXISTS` was silently skipped (table already existed with a different real
schema) and the following `CREATE POLICY` then failed or would have widened access. Fixed in
`~/eduspeak-pg-migration/fixups/20260916150000_comprehensive_repair_v2.sql`:

| Table | What broke | Fix |
|---|---|---|
| `pg_cron`/`pg_net` extensions | Neither is installed on this OCI Postgres cluster (not in `pg_available_extensions`); nothing in the file actually calls `cron.*`/`net.*` | Dropped both `CREATE EXTENSION` lines (same class of issue as every prior deploy on this cluster) |
| `public.assessments` | Real table (`teacher_profile_id`, `question_ids`, `proctoring_config`, ...) is an actively-used proctored-assessment table, not the file's `board/class_level/is_public` stub; policy also had a genuine syntax bug (extra `)` on `EXISTS(...)))`) | Whole `CREATE TABLE`+3 policies block removed; `mock_tests` (the one genuinely new table in this section) applied as-is |
| `curriculum_delivery_settings`, `curriculum_topics`, `video_provider_connections`, `video_generation_jobs`, `ai_video_assets` | New `is_public`/`validation_status` columns don't exist on the real tables; the paired "Staff can manage" policies used a bare `has_role(admin/teacher)` with no school scoping, which would have **widened** access past the real, already-scoped policies (`can_access_sprint_school`, `can_access_curriculum_school`, `can_manage_curriculum_governance`) to any teacher/admin regardless of school | Broken/widening policies skipped entirely; existing scoped policies left untouched |
| `institutes`, `plan_menu_catalog`, `plan_pricing`, `payment_receipts`, `school_events` | Same missing-column pattern (`is_public`/`is_active`/`student_profile_id`) | Skipped just the broken policy; kept any accompanying policy that was a pure **addition** with no tenancy regression (e.g. `payment_receipts`/`school_events` "staff can manage" adds admin coverage alongside an existing teacher-only policy — additive, not a widening) |
| `institute_users` | New "read own membership" policy's predicate was `EXISTS(caller has *a* student profile) OR EXISTS(caller has *a* teacher profile)` — no check that the row is theirs at all; would let any student/teacher read every institute's `contact_no`/`email`/`address` | Skipped; kept the admin-only manage policy (table had zero policies before, 0 rows today, so this is a net tightening) |

The rule applied throughout, per the standing guidance in this doc and
`[[project_pilvidya_uat_restore_recipe]]`: **never let a mechanical replay widen access beyond
what already exists** — skip predicates like "caller has a teacher profile" with no school/self
scoping, keep anything that only narrows or adds a role this table's real policies were missing.
1215 of the file's 1307 lines survived; the removed 92 are entirely policy/table blocks that
either duplicated a real column-mismatch or would have crossed a tenancy boundary. Dry-run clean
end to end before applying for real (`BEGIN; ...; SELECT 'END_MARKER_OK'; ROLLBACK;`).

**`20260922110000_school_operations_timetable_safety.sql`** applied verbatim, dry-run clean on
the first pass — well-written, additive (`timetable_slots.school_id`/`class_id`, backfilled from
`classes`), and properly scoped through the existing `current_teacher_school_id()` /
`current_teacher_profile_id()` / `can_access_student()` functions. Adds
`teacher_replace_timetable_slots(class_id, slots)` (SECURITY DEFINER, validates day/period/time
bounds, ≤100 slots, class belongs to caller's school) as the only write path, replacing four
looser `"Anyone can ..."` policies with a single school/class-scoped `timetable_school_read`.

**Three new edge functions**, synced via the usual `rsync --exclude=main/` into
`~/eduspeak-sb/functions/` (live-mounted, no rebuild needed — `docker restart
eduspeak-sb-functions` only to clear the module cache): `assessment-manage` and
`mock-test-generate` are both **inert stubs** — neither touches the database at all, they
validate input and echo back a constructed response ("In a real implementation, this would
update the assessment_assignments table" is a literal comment in the source). `threed-video-generate`
is real (writes `ai_video_assets`/`video_generation_jobs`/`topic_media`, reads
`curriculum_delivery_settings`) and is gated by `requireStaff()` from `_shared/staff-guard.ts`
— confirmed present and enforced before any DB call.

**Local patches previously tracked in this doc** (`vite.config.ts` `allowedHosts`, `TrendingUp`
import in `TeacherPortal.tsx`, `roleBadge` fallback in `DashboardHub.tsx`) are now **native
upstream** — no `git stash` needed for this pull, plain `git merge --ff-only origin/main` worked.

**Deploy mechanics note for next time:** the running container was `-p 3008:80` on the default
bridge network, *not* `--network container:eduspeak-sb-gateway` — I guessed wrong on the first
`docker run` (started the new container sharing the gateway's network namespace, no port bound),
caught it immediately via `docker inspect --format '{{.HostConfig.NetworkMode}}'` on the old
container before anything was routed to it, and corrected. Always inspect the running
container's actual `PortBindings`/`NetworkMode` before recreating it — don't infer from other
services on the box.

Build: `eduspeakreact:25027487`, `--build-arg` from `frontend/.env.uat`, route bundle audited
(`grep` for `*.dev.pluginlive.com` and `*.supabase.co` → only the inert `project.supabase.co`
placeholder string in an admin form field, matches every prior deploy). Old container kept
stopped as `eduspeakreact-old-20260922` (not deleted) for same-day rollback; DB dump
`~/eduspeak-pg-migration/backups/eduspeak_uat_predeploy_20260922T035227Z.dump`. Verification:
`mock_tests` and the new `timetable_school_read`-gated `timetable_slots` reachable through
PostgREST (200); headless Chromium on `/`, `/login`, `/login/teacher` — 0 `pageerror`, 0 failed
requests, non-empty `#root` on `/`.

Remember the nightly-prune caveat from the 09-19 entry above: this rollback image/container will
not survive past `03:00` UTC unless something is actively running from it.

## 2026-09-24 — redeployed to `48900940` (21 commits, 8 of 9 migrations, deny-by-default RLS)

Snapshot `~/eduspeak-pg-migration/backups/eduspeak_uat_predeploy_20260924T021240Z.dump` (DEV box),
`~/pilvidya-predeploy-20260924T021240Z/` (functions + container config) on UAT; previous container
kept stopped as `eduspeakreact-old-20260924` (same-day only — nightly prune). Image
`eduspeakreact:48900940`, `-p 3008:80` bridge. Edge functions `admin-create-teacher`,
`student-360`, `teacher-register`, `_shared` synced. `backend/` changes in this repo are NOT on this
deploy path (`eduspeaknode` builds from `~/api/eduspeak-india-node`).

**The big one: `20260923170000_security_followup_scoped_access` makes the database deny-by-default.**
It drops every public-schema policy whose condition is literally `true` (688 → 588 policies),
enables RLS on every table, and `REVOKE ALL ON ALL TABLES/SEQUENCES FROM anon`. Measured in a
rolled-back dry-run against the 210 tables the frontend reads:
- signed-in users lose read on 12 tables whose only read policy was `USING (true)`:
  `accreditation_frameworks, ai_voice_settings, announcement_reads, classes, club_members,
  club_post_comments, club_posts, forum_replies, forum_threads, item_statistics,
  status_annotations, wellbeing_journey_questions` — screens built on them will be empty until
  upstream adds scoped policies;
- anonymous visitors lose 50 tables (status-page tables, `schools`, `mock_tests`, `education_boards`,
  plan menus, …). Anonymous flows that go through SECURITY DEFINER RPCs (`student_authenticate`,
  `registration_school_directory`, …) are unaffected. Live E2E still shows 2 anon 401s by design:
  `teacher_profiles?select=school_name,location` and `plan_menu_access`.
It also closes holes that were open on UAT: `"Anyone can upsert/update plan pricing"`, anonymous
read/write on `assessment_assignments` / `student_test_history` / `teacher_subscriptions`,
teacher-wide GPS reads, public assessment-submission storage.

| File | UAT | Why |
|---|---|---|
| `20260922150000_foreign_language_gamification` | verbatim | empty file |
| `20260923090000_seed_default_board_class_subject_tests` | **skipped — needs a team decision** | publishes ~7,560 placeholder MCQs ("Foundational concept 1 / Misconception 1", option 1 always correct) + 7,560 mock tests + 7,560 "published" assessments to every student. The assessments half cannot apply here at all (real `assessments` has no `is_public/total_marks/duration_minutes/published_at/metadata`); the mock-test half could. Hard to call this a mechanical replay — say the word and I'll apply the mock-test half |
| `20260923120000_repair_institute_management` | **fixup** | real `institute_users` has no `user_id`; file ALTERs it and uses it in its own policy → add it (nullable) first |
| `20260923123000_repair_notification_dispatch_log` | verbatim | same policies as today; its `WITH CHECK (true)` insert is dropped by the sweep anyway |
| `20260923130000_security_deny_by_default` | **fixup** | `security_user_roles_self_insert` allowed self-insert of **any** role — verified: a plain student could grant themselves `admin` and `is_admin_user()` became true. Today that is blocked (only `role='student'` self-insert). Fixup keeps exactly today's rule |
| `20260923140000_teacher_student_scope_and_quiz_submissions` | verbatim | teachers now see only students in `teacher_student_profiles`; new `student_quiz_submissions`; `school_directory` view |
| `20260923150000_fix_student_progress_rls_recursion` / `_teacher_content_menu_access` | verbatim | |
| `20260923170000_security_followup_scoped_access` | verbatim | see above |
| `20260923170001_uat_regrant_school_directory` | UAT-only | the sweep's `REVOKE … ON ALL TABLES FROM anon` includes views, undoing 140000's explicit anon grant on `school_directory` (registration fallback). Restored that one grant. (Returns `[]` because UAT `schools` has 0 rows.) |

Fixups in `~/eduspeak-pg-migration/fixups/` (DEV box). **Grant baseline changed:**
`sql/03_grants.sql` no longer grants anon SELECT on all tables and `sql/05_sensitive_columns.sql`
no longer re-grants anon column SELECT (backups `.bak-20260924`) — both would have silently
reopened what the sweep closed. Neither was re-run for this deploy; `password_hash` stays hidden
from `authenticated` (verified).

Verification: bundle clean (only the `project.supabase.co` admin-form placeholder), container
healthy, `/`, `/login`, `/status`, auth 200; `~/pilvidya-data-import/e2e.cjs`: 5 anon routes, admin
login, `/admin`, `/teacher`, `/student` all render, 0 page errors, 0 failed requests.

## 2026-09-25 — redeployed to `520b2e65` (29 commits, 5 migrations, 14 functions)

Runway video provider + admin-controlled fallback, unified topic-media catalogue with
teacher-content grounding, student/tutor session fixes, teacher login across legacy profile rows.
Snapshot `eduspeak_uat_predeploy_20260925T054341Z.dump` (DEV box), `~/pilvidya-predeploy-20260925T054341Z/`
on UAT; old container kept stopped as `eduspeakreact-old-20260925`. Image `eduspeakreact:520b2e65`.

All 5 migrations are additive/tightening (scoped policies on digilocker/substitutions/whatsapp
outbox/PTM bookings/question history, provider CHECK values incl. `runway`, fallback + provenance
columns). One **fixup**: `20260924061613_…` references `ptm_bookings.ptm_slot_id`; the real column
is `slot_id` → renamed in `~/eduspeak-pg-migration/fixups/`. UAT's existing parent/teacher PTM
policies stay; the new ones only add self / owned-slot / staff access.

Verification: dry-run clean; bundle clean; e2e.cjs 5 anon routes + admin + `/admin` `/teacher`
`/student` render, 0 page errors, 0 failed requests; the only `/sb` ≥400 left is the intended anon
`teacher_profiles` 401 (upstream fixed the `plan_menu_access` one). Jev goal run (PC/Chromium) PASS
for admin login.

## 2026-09-25 (later) — Foreign Languages menu missing for students: lockdown side effect, fixed

Reported: Foreign Language menus missing. **Not a missed release or migration** — UAT = `origin/main`
(`520b2e65`), every FL migration's objects exist (catalogue 8 languages, skill attempts,
`record_skill_attempt`, `resolve_learning_pack`, `auto_map_foreign_languages`).

Cause: `usePlanAccess.resolveSchoolPlan()` gives a student the best plan among their school's
teachers by reading `teacher_profiles` + `teacher_subscriptions`. The 09-24 deny-by-default sweep
left those self/admin-only, so every student read 0 teachers → fell back to **free** → plan-gated
menus hidden (`student.foreign-languages` is `false` on free). Demo student `9100000001`
(Pilvidya Demo School, 2 teachers on `school`) was resolving to free. Same sweep also left
`plan_menu_catalog` readable by teachers only (admin Menu Catalog screen empty). My 09-24 impact
diff missed both: it counted a teacher-only `FOR ALL` policy as "authenticated can read".

Fix (UAT-only, `~/eduspeak-pg-migration/fixups/20260925T063000_uat_student_plan_resolution_and_admin_menu_catalog.sql`):
SECURITY DEFINER helpers `current_student_school_name()` / `is_teacher_in_my_school(uuid)`
(row_security off, no RLS recursion) + SELECT policies letting a student read teacher profiles and
subscriptions **of their own school only**, and `plan_menu_catalog` read for platform admins.
Verified by impersonation: student sees 2/2 own-school teachers, 0 of 9 other-school teachers,
resolves to `school`; admin sees 46 catalogue rows. Browser: demo student login → sidebar shows
Foreign Languages (and the other plan-gated menus), 0 page errors. **Upstream follow-up:** resolve
the student plan server-side (RPC) so students need no teacher-table reads at all.

Separate, still open: the FL page's content tables are **empty on UAT** (`language_learning_units`,
`learning_content`, `teacher_content`, `subject_offerings` = 0; offerings are created per school by
`auto_map_foreign_languages`, and UAT `schools` has 0 rows) — authored content, not a migration gap.
The student dashboard's default-assessments card 400s (`assessments.is_public/total_questions`
don't exist) — tied to the held `20260923090000` default catalogue decision.

## 2026-09-29 — redeployed to `af28b8ef` (127 commits, 6 new migrations, 16 functions)

Normal fast-forward (no history rewrite). AI governance (feature policies, provider-attempt log),
content quality / question provenance, subscription approval audit fields, OTP table hardening,
scoped read policies that restore signed-in access lost in the 09-24 deny-by-default sweep
(announcements, wellbeing questions, plan menus/pricing, curriculum sources/artifacts, PTM slots,
school-scoped storage reads). Snapshot `eduspeak_uat_predeploy_20260929T044358Z.dump` (DEV box),
`~/pilvidya-predeploy-20260929T044358Z/` on UAT; old container kept as `eduspeakreact-old-20260929`.

- All 6 new migrations applied verbatim after a rolled-back dry run. `20260925150000_teacher_content_menu_access`
  is a 100% rename of the already-applied `20260923150000` → skipped.
- `20260927134935` sets `student_authenticate` `search_path = ''`: safe (every reference is
  schema-qualified); verified the demo student still authenticates. Our 09-25 same-school
  `teacher_profiles`/`teacher_subscriptions` fixup policies survive (student still resolves the
  school plan; Foreign Languages menu visible).
- **Build changes — use `~/eduspeak-sb/Dockerfile.uat-build`, not the repo Dockerfile.** Upstream's
  `npm run build` hardcodes `node --max-old-space-size=384` (Lovable-sized) → OOM on the full
  production build; and `vite.config.ts` now writes to `../dist` while the repo Dockerfile still
  `COPY`s `/app/dist` (the upstream Dockerfile cannot build as committed). The UAT copy runs vite with
  a 3 GB heap + `check-route-manifest.mjs`, and copies `/dist`. New build arg `VITE_APP_VERSION`
  (pass the commit); the health check now also requires `/chunk-manifest.json`.
  `docker build -f ~/eduspeak-sb/Dockerfile.uat-build --build-arg VITE_SUPABASE_URL=… --build-arg
  VITE_SUPABASE_PUBLISHABLE_KEY=… --build-arg VITE_SUPABASE_PROJECT_ID=… --build-arg VITE_APP_VERSION=<sha> .`
  (from `frontend/`).
- Bundle audit: new `xyzcompany/example/realtime.supabase.co` hits are JSDoc comments in the vendor
  supabase-js chunk (inert); real endpoint `pilvidya.uat.pluginlive.com/sb`.

Verification: container healthy; `/`, `/student-entry`, `/status`, auth, `chunk-manifest.json` 200;
e2e.cjs all routes render, admin/teacher/student sign in, 0 page errors, 0 failed requests. Remaining
`/sb` ≥400: anon `teacher_profiles` 401 (intended), anon `schools?status=eq.active` 401 (new
registration code reads `schools` directly; blocked by the 09-24 lockdown; UAT has 0 schools so no
visible effect — upstream should use `registration_school_directory`), `assessments` 400 (held
default-catalogue decision).

## 2026-10-01 — PilVidya UAT redeployed to `faaf3608` (56 commits, 2 migrations as shipped)

Upstream: server-confirmed student device sessions, PDF/live-class fixes (`live_classes.room_name` required),
build memory reductions (production loads **jsPDF from a CDN**; SWC is dev-only; `@vitejs/plugin-react-swc` dropped from deps).

| Migration | UAT action |
|---|---|
| `20260930120000_student_confirmed_device_sessions` | As shipped. `student_verify_device_session` now enforces a **24 h absolute lifetime** (`session_updated_at`), and a new `student_revoke_device_session` was added. Anon has no EXECUTE on any of the three (after step 06 below; `03_grants` had re-granted it). `_shared/student-auth.ts` calls verify with the service role: it relies on `auth.role()`, which on UAT falls back to `request.jwt.claims` (PostgREST 12 safe, checked) |
| `20260930171345_…` (`live_classes.room_name`) | As shipped. Upstream sets NOT NULL *before* the backfill UPDATE (would fail on null rows), but UAT already had the column NOT NULL with 0 rows. Added unique index `idx_live_classes_room_name` |

Build: `~/eduspeak-sb/Dockerfile.uat-build` is still valid (context `frontend/`, outDir `../dist` → `/dist`). Image `eduspeakreact:faaf3608`,
`-p 3008:80` bridge. Functions rsynced (`--exclude=main/`), backup `~/eduspeak-sb/functions.bak-20261001*`.

**Verified headlessly (every demo login):** admin ×2 → `/admin`; teacher ×2, principal, HOD → `/teacher`; students `9100000001/2` → `/student`
(claim + verify device-session RPCs 200; the session survives a reload); parents `9100000009/10` → `/parent`.
Credentials sheet refreshed: `pl-uat-public-docs/pilvidya-uat-credentials.html`.

**Pre-existing gaps (same code in `af28b8ef`, not regressions):**
- `StudentDashboard.tsx` selects `assessments.total_questions` (and filters `is_public`). Neither column exists on UAT `assessments` → 400, so the public-assessments list is empty.
- `usePlanAccess.ts` reads `parent_profiles` / `parent_student_links` from the browser, but parents have no GoTrue session, so these run as **anon** → 42501 since the 09-24 deny-by-default. The parent plan falls back to the default. The fix belongs upstream (an edge function keyed on the parent session token), **not** an anon grant.
- Registration reads `schools` / `teacher_profiles` anonymously → 401 (flagged since 09-24).

**New deploy step `06_upstream_anon_revokes` (2026-10-01).** `03_grants.sql` line 44 (`GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO anon`)
was undoing **every** upstream `REVOKE … FUNCTION … FROM anon`. 41 SECURITY DEFINER functions were callable without login, incl.
`record_skill_attempt` (writes scores), `teacher_replace_timetable_slots`, `security_regression_audit`, `scan_tenant_isolation`, and the
`has_role`/`can_access_*` helpers. Fix: `~/eduspeak-pg-migration/sql/gen_06_upstream_anon_revokes.sh` regenerates
`06_upstream_anon_revokes.sql` from the repo migrations (any function whose *last* anon statement is a REVOKE). Run **after 03/05 on every
deploy**: `gen_06_upstream_anon_revokes.sh && PSQL_EXTRA="-d eduspeak_uat -1" ~/scripts/rw-query.sh uat -f …/06_upstream_anon_revokes.sql`.
Result: anon on 0/41, authenticated still on 41/41. Every demo login, all anon routes and `/status` (which calls `get_probe_aggregates`)
behave as before.

## 2026-10-02 — PilVidya UAT redeployed to `f894293f` (24 commits, 4 migrations: 3 as shipped, 1 UAT fixup)

Upstream: student live classes, sign-in/upgrade fixes, teacher/admin role fixes, admin security and join flow, Sprint 2 lesson
navigation/progress hardening. **jsPDF is now self-hosted** (`/vendor/jspdf.umd.min.js` and the autotable plugin, from `frontend/public/vendor`),
replacing the CDN load from 10-01. No new function secrets. Changed functions: `_shared`, admin-create-teacher, live-class-create,
student-360, teacher-bulk-upload-students.

| Migration | UAT action |
|---|---|
| `20261001065628` (live_classes RLS) | As shipped: teacher-own (`teacher_profile_id`), admin, and student same class level (+ same school, or school NULL). It also **drops `schools."Staff can all schools"`** (FOR ALL for every teacher on every school), a narrowing. UAT keeps `live_classes_teacher_write` (school-scoped) |
| `20261001072453` / `20261001072513` (teacher_profiles) | As shipped: read own (`id = auth.uid() OR user_id = auth.uid()`; on UAT `user_id` is NULL for all 11 teachers, `id` is the key), admin manage; the 2nd file drops the own-update policy again (UAT's `security_teacher_profile*_self_update` remain) |
| `20261001083530` (school_events + ptm_bookings) | **Fixup**: the school_events half converts the hosted legacy `event_date/ends_at` columns and installs a trigger on `NEW.event_date`. UAT's table already has `start_at/end_at/category/audience text[]` (which the app reads) and **no** event_date, so the backfill errors and the trigger would break every insert. Only the ptm_bookings `ADD COLUMN IF NOT EXISTS` applied (all already present) |

Deploy order held: migrations → 03 → 05 → **06** (regenerated, anon still off upstream-revoked functions). Rehearsal stripped
inner BEGIN/COMMIT and confirmed rollback (`live_classes` still 0 rows). Probes: teacher creates own live class; another teacher's
profile id is blocked; demo student sees the class for their class level. The impersonation probe cannot see the teacher's own profile
(0 before and after), so it was verified via the real UI login instead.
Verified: admin ×2, teacher ×2, principal, HOD, students 9100000001/2, parents 9100000009/10 (full dashboard, children listed).
Pre-existing gaps unchanged (parent `plan_override` reads as anon, `assessments.total_questions`, anon `schools` read on sign-up).
Checks now in `~/pilvidya-checks/` (logins/students/parent + the credentials HTML source). Credentials page bumped to `f894293f`.

## 2026-10-03 — PilVidya UAT redeployed to `351a45d2` (25 commits, 1 migration as shipped)

Upstream: Student Dashboard and student progress pages, lesson content + AI Coach with a history panel, video fields and progress
bar, auth retry in the lesson flow, fixed redirect on expired sign-in. Changed functions: `ai-coach-generate`, `topic-media-catalogue`
(no new secrets). No build-config changes.

| Migration | UAT action |
|---|---|
| `20261002091154` | As shipped. The `student_progress` policy it drops doesn't exist on UAT (no-op); teachers still read via `student_progress_scoped_select` (`can_access_student`). Adds a scoped `topic_practice_progress` read for admin / the student's teacher / their parent |

Grants 03 → 05 → 06 re-run. Frontend+functions deploy is now scripted: `~/eduspeak-sb/deploy-frontend.sh` on the UAT box
(source `~/pilvidya-checks/deploy-frontend.sh`); DB steps stay on the DEV box via `rw-query.sh`.
Verified: admins ×2, teachers ×2, principal, HOD, students 9100000001/2 (session survives reload), parents 9100000009/10 (full dashboard).
Pre-existing gaps unchanged. Credentials page bumped to `351a45d2`.

## 2026-10-04 — PilVidya UAT redeployed to `2383a590` (5 commits, no upstream migration; 1 UAT column fixup)

Upstream: teachers can add up to 20 quiz questions to uploaded content (`teacher_content.quiz`), which students see in the lesson
(`StudentLesson` → `normalizeQuiz`), plus demo data/screens and a `student-360` tweak. **The `quiz` column exists on hosted (types.ts)
but no migration creates it**, so on UAT the insert silently fell back to the legacy payload and dropped the questions. Fixup
`~/eduspeak-pg-migration/fixups/20261004T000000_uat_teacher_content_quiz.sql`: `teacher_content.quiz jsonb NOT NULL DEFAULT '[]'`.
`ai_video_assets.caption_url` (also new in types) already existed on UAT. Grants 03 → 05 → 06 re-run.
Verified: all 10 demo logins (admins, teachers, principal, HOD, students with session across reload, parents with children).
Pre-existing gaps unchanged. Credentials page bumped to `2383a590`.

## 2026-10-05 — PilVidya UAT redeployed to `284cae00` (4 commits, no Supabase migrations)

Only regenerated types, a root `package.json` devDependency set (drizzle-kit, drizzle-orm, postgres; the frontend build is unaffected),
and two files the deploy deliberately **does not run**:
- `drizzle/migrations/0000_parent_otp_login_support.sql`: `mobile_otps`, `parent_consents`, `parent_profiles.active_session_token/
  session_updated_at`, `parent_student_links.verified`. No app code or edge function uses them yet. Apply once a release depends on them.
- `supabase/seeds/demo_tn_state_board_xi_pcm.sql`: customer demo data ("Demo School (State Board)", Tamil Nadu, Class XI PCM: school,
  class, 10 students 9100000101-110, parent 9100000200, question bank, assessments, progress, competitive-exam mocks). Idempotent
  (`md5` ids, `ON CONFLICT DO NOTHING`). Run on UAT only on request.
Grants 03 → 05 → 06 re-run. Verified all 10 demo logins. Credentials page bumped to `284cae00`.

## 2026-10-08 — PilVidya UAT redeployed to `9fe97ec6` (16 commits, 1 migration as shipped)

`20261004054000_parent_otp_login_support` (the former drizzle file promoted to a Supabase migration: `mobile_otps`, `parent_consents`,
parent session columns, `parent_student_links.verified`). **No-op on UAT**: all objects already existed. The 4 demo parent links are
`verified=true`, which matters because `_shared/parent-auth.ts` now refuses unverified links. `admin-set-teacher-password`: session
revoke is now best-effort `auth.admin.signOut(..., "global")`. 259 of the 288 changed files are `migration/sql-editor` tooling (not deployed);
the demo seed was edited but not run. Grants 03 → 05 → 06 re-run.
Verified all 10 demo logins (admins, teachers, principal, HOD, students across reload, parents with children). Credentials page bumped to `9fe97ec6`.

### 2026-10-12 — Lovable image assets vendored into the UAT build (`eduspeakreact:9fe97ec6-logo`)

Images uploaded through Lovable are **not in the repo**: the repo holds only a pointer `src/**/<name>.asset.json` whose `url` is
`/__l5e/assets-v1/<asset_id>/<file>`, a path that exists only on Lovable hosting. On self-hosted UAT nginx's SPA fallback returned
`index.html` for it, so the aividya.si logo (landing header, `RoleNavSidebar`, `AppSidebar`) rendered as broken alt text.
`~/eduspeak-sb/Dockerfile.uat-build` now has a step after the vite build that downloads every `*.asset.json` from
`LOVABLE_ASSET_HOST` (default `https://pilvidya.lovable.app`) into `/dist/<url>` and **fails the build** if the HTTP status is
not OK or the byte size differs from the pointer's `size`. The build therefore needs pilvidya.lovable.app reachable.
Same commit `9fe97ec6` rebuilt (no upstream changes pulled; `origin/main` was at `b7aec038`), container recreated with the
usual `-p 3008:80` on the default bridge network. Verified: logo `200 image/png 556119` on both hostnames, headless `naturalWidth 1665`.
**Follow-up (same day) — stale service worker on pilvidya.uat.** The logo still showed broken on `pilvidya.uat.pluginlive.com`
(fine on aividya.si): an older build had installed a service worker on that origin. It served cached files, so the logo request
never reached nginx. `index.html`'s `clearPreviewCaches` only runs on Lovable hosts, and `/sw.js` returned `index.html`, which
Chrome rejects, so the worker never updated or went away. `Dockerfile.uat-build` now writes a kill-switch `/dist/sw.js`
(skipWaiting → delete all caches → unregister → reload open tabs) unless upstream ships its own `sw.js`.
Image `eduspeakreact:9fe97ec6-logo-sw`. Verified headless: `/sw.js` 200 `application/javascript`; registration + caches → 0; logo naturalWidth 1665.

## 2026-10-13 — deployed `b2dfc137` (23 upstream commits on top of `9fe97ec6`)

**What shipped:** teacher **AI lesson video request** (Lovable AI gateway video model, render queue with
progress + private MP4 storage, `LessonVideoRequest`/`AiVideoPlayer`), parent session hardening (only auth
errors sign the parent out; display name stored), `student-lesson-progress` accepts `pending` students and
keeps an equal earlier quiz score, `curriculum-generate` and `admin-create-teacher` fixes, content-approval
and teacher lesson-content tweaks. Image `eduspeakreact:b2dfc137` (still built with `Dockerfile.uat-build`,
so the Lovable-asset vendoring and kill-switch `/sw.js` are included). Functions rsynced
(backup `~/eduspeak-sb/functions.bak-20261013T164704Z`).

**DB — note the new migration location.** This release put its SQL in **`drizzle/migrations/`** and a root
`213_migration_temp.sql`, not `supabase/migrations/`. Check all three on every deploy
(`git diff --name-only <live>..origin/main -- '*.sql'`). Files in `~/pilvidya-data-import/newmigs/20261013T*/`;
canonical script in DB-Scripts `EduSpeak Postgres Migration/*__pilvidya_ai_video_render_pipeline.sql`.

| Upstream file | UAT action |
|---|---|
| `drizzle/0001_ai_video_render_pipeline` | As shipped: `ai_video_render_jobs`, `ai_video_render_control`, `claim_ai_video_render()`. |
| `drizzle/0002_ai_video_worker_access` | **Adapted.** Columns + storage owner-read policy applied; private bucket `ai-lesson-videos` added; `dispatch_ai_video_render()` + `arm_ai_video_render` trigger **skipped** (need `pg_cron`/`pg_net`, not installable — the trigger would fail every job insert). Jobs advance only while the requester's browser polls. |
| `213_migration_temp.sql` + `migration/sql-editor/213` edit | **Skipped.** Re-creates `is_parent_of_student` with `OR pp.user_id IS NULL` → any authenticated user could read students linked to user-less parent profiles (5 of 7 on UAT). Cross-tenant widening. |
| `migration/sql-editor/233` edit | Skipped: tooling file; its added branch joins `teacher_profiles.id = student_profiles.id` and can never match. |

**New deploy step 07.** `03_grants.sql` re-granted `anon` EXECUTE on the SECURITY DEFINER
`claim_ai_video_render` and anon SELECT on both new tables; `gen_06` only scans `supabase/migrations`, so it
missed them. `~/eduspeak-pg-migration/sql/07_drizzle_revokes.sql` restores upstream's grants.
**Order is now 03 → 05 → 06 → 07.**

**Verified:** container healthy; bundle has no DEV / `*.supabase.co` hosts; logo + `/sw.js` OK on both hosts;
new functions reject unauthenticated calls (ai-video-request 401, curriculum-generate / admin-create-teacher
unauthorized); `logins.cjs`: all 10 demo accounts sign in and land on their dashboard (2 admin, 2 teacher,
principal, HOD, 2 student, 2 parent); `parent.cjs` OTP → dashboard with child; `e2e.cjs` 0 page errors.
`/student-entry` now opens on **Register**; the Login switch is a plain button (check script updated).

**Open issues found (not introduced by this deploy):**
- `student-lesson-progress` has **no caller authentication** — service-role writes for any `studentProfileId`
  in the body (anyone can write any student's lesson progress/quiz score). Upstream fix needed.
- UAT `assessments` lacks `total_questions` and `is_public` (CREATE TABLE IF NOT EXISTS drift) → student
  dashboard public-assessments query 400s, widget empty.
- Parent portal reads `parent_profiles.plan_override` / `parent_student_links` via REST without a Supabase JWT
  → 401 (`usePlanAccess`, unchanged since 08-13); parents always resolve to the Free plan.
- Video generation needs `LOVABLE_API_KEY` in the functions container (not set on UAT) — requests error until provided.
- Upstream committed `JWT_SECRET` in the repo-root `.env` (not used by the UAT build; rotate if it is used anywhere).

## 2026-10-15 — QA blockers fixed, scheduled jobs run without pg_cron (`6c3c5139`)

Merged to GitHub `main` (`6c3c5139`, fast-forward over upstream `837dbae2`); the UAT checkout is back on `main`. Migration
`supabase/migrations/20261015140000_uat_qa_access_fixes_and_scheduled_jobs.sql`
(DB-Scripts `EduSpeak Postgres Migration/20261015T135522Z__…`). Image `eduspeakreact:66920a12`
(later commits are functions/SQL only).

**Scheduled jobs (replaces pg_cron).** `public.scheduled_jobs` (name, 5-field UTC cron,
`function_name`, `payload`, `active`) + `public.scheduled_job_runs`, service-role only. The
`eduspeak-sb-scheduler` compose service (curl loop) POSTs
`admin-cron-jobs?action=tick` with the service key at the top of every minute; `tick` runs due
jobs by calling `${SUPABASE_URL}/functions/v1/<function_name>` — no hard-coded hosts (the old
function had `pfzstzxffbentcxlrior.supabase.co` baked in and also failed to boot on a missing
`requireAdmin` export). Overlap safety: `claim_scheduled_job(jobid, minute)` (a PostgREST PATCH
with an `or=` filter returns 42703 "column does not exist" on our build — don't use one).
Admin page `/admin/cron-jobs` lists / runs / toggles; `tick` refuses user JWTs. Six jobs seeded
**inactive**: outbox-dispatch (5 min), learning-alert-scan (hourly), wellbeing-followup-reminders
(hourly), curriculum-videos ×2, foreign-language-content (daily). Not seeded: `ai-video-pending`
and `foreign-language-all-languages-daily` — their SQL functions do not exist on UAT.

**Access fixes (all verified by impersonation + live UI):**
- Parents now get a real auth session: `parent-verify-otp` creates/links an auth user
  (`parent.<mobile>@eduspeak.local`), sets `parent_profiles.user_id`, returns
  `auth_session.token_hash`; `ParentLogin` exchanges it via `verifyOtp`. Before this every
  parent REST read ran as `anon` → 401 since the 09-24 deny-by-default lockdown.
  `is_parent_of_student` now requires `verified`; parent read policies added on
  attendance, fee invoices (old policy compared the student's user_id), report cards, own
  alert preferences.
- Teachers: `is_teacher_for_student` also matches the class teacher
  (`classes.class_teacher_profile_id`) and same-school principal/HOD —
  `teacher_student_profiles` has no writer anywhere, so explicit assignment alone matched nobody.
- Guard trigger `guard_student_profile_protected_columns`: a student can no longer change their
  own approval_status / school / class / branch / plan (was possible via
  `student_profiles_update_scoped` → cross-school access); staff cannot move a student into a
  school they don't belong to.
- Transport policy recursion fixed via `transport_route_school_id()`.
- Registration (free-text since upstream `bfda1170`) links school + class when the name matches
  exactly one active school and the grade exactly one class; otherwise stays unlinked.
- Assessments: `total_questions`, `is_public` added; teacher-inserted tests inherit the author's
  school (trigger); students read only published tests assigned to them (or public global ones).
- Admissions application row is written by `admission-submit-inquiry` (anon insert was 401).
- `virtual-tutor` 500 `req is not defined`, `runway-video` regex boot error,
  `threed-video-generate` missing `_shared/supabase-client.ts`, `admin-set-secret` ignoring
  `ops_admin` — all fixed. Locked plan menu items no longer carry `aria-disabled`.
- Page queries fixed for columns that never existed upstream (`live_classes.board`,
  `schools.principal_name`, `teacher_profiles.full_name|deleted_at`, `student_gamification`
  → `student_gamification_profiles`, `curriculum_verification_runs.created_at` → `started_at`).

QA item "main branch unique globally" was a false positive: the index is per school and each
school already gets an auto-created main campus.

Still open: `AdmissionOffer` reads/updates by token as anon (will 401 under deny-by-default);
Realtime still not deployed; DEV still on hosted Supabase (function-count cap).


### 2026-10-15 (later) — QA rerun fixes: `5905fe8b`, `a6feaacd`, `ccd4599f` (GitHub main + UAT)

Found by the 15 Oct QA rerun and fixed the same day:
- **`question_bank` had no SELECT policy** since the 09-23 lockdown dropped `USING (true)`. No signed-in user
  could read questions; "Publish to Students" failed with *new row violates row-level security policy* (the
  upsert's ON CONFLICT/RETURNING needs a readable row). New `question_bank_scoped_read`: `school_id IS NULL OR
  can_access_school(school_id)`, authenticated only. Side effect: the teacher Subscription usage card counts
  the whole bank (2568/50) — display only, nothing enforced.
- **Create Lesson always failed** (`curriculum_content.curriculum_topic_id` is NOT NULL): `LessonsView`
  now upserts the teacher's `curriculum_topics` row first. Trigger `curriculum_content_default_school`
  fills `school_id` from the author, otherwise published lessons never reached students.
- Lesson row and plan-upgrade mailto printed raw `${...}` / `<span ...>` text.

Open product gaps (not fixed): an assigned test opens `/practice?assessment=…`, which **generates 5 new AI
questions instead of the teacher's published `question_ids`**; plan **Upgrade is only a mailto:** link
(no in-app Razorpay/receipt), so Subscription Approvals can't be exercised from the product.
Report: pl-uat-public-docs/pilvidya-uat-e2e-report-20261015-4508121995 (200 scenarios, 189 PASS / 2 FAIL / 9 BLOCKED).

## 2026-10-15 (eve) — PilVidya UAT `eeb8d84d` (+ one-line UAT patch) — teacher subscription upgrade requests

Upstream: teachers request a paid plan from the Teacher Portal ("Request Upgrade" opens `SubscriptionUpgradeDialog`, replacing the old
mailto link) with a payment reference/receipt; admins review them in the BRD workspace "Subscription Approvals" queue. New table
`subscription_requests` (`20261005100000_subscription_requests.sql`, applied verbatim): RLS — teacher reads/inserts only their own
pending rows (`teacher_profiles.user_id = auth.uid()`), platform admins read/update. Practice assessments get their question set.
Rehearsed as two real teachers: own insert ok, sees 1; self-approved insert blocked; other teacher sees 0 and cannot insert for someone else.
`anon` SELECT on the new table (default privileges) revoked explicitly; grants re-run 03 → 05 → 06 (regenerated) → 07.
Data note: every teacher login that has a profile has `user_id` = auth id (the 11 NULL-user_id profiles have no login), but **7 teacher-role
logins have no `teacher_profiles` row at all**, so they cannot submit upgrade requests (pre-existing gap).

**Upstream bug patched on UAT only:** `TeacherPortal.tsx` passed `teacherProfileId={teacherProfileId || profileId}` — `profileId` is not in
scope there, so the portal crashed for every teacher/principal/HOD ("This screen needs to restart", `ReferenceError: profileId is not
defined`). The UAT checkout carries the one-line fix `teacherProfileId={teacherProfileId}` as an **uncommitted change** (image
`eduspeakreact:eeb8d84d-tpfix`); not on GitHub. Next deploy: if upstream fixed the line, `git checkout -- frontend/src/pages/TeacherPortal.tsx`
before the fast-forward. Also: `~/pilvidya-checks/deploy-frontend.sh` builds whatever is checked out — fast-forward first.
Verified: logins.cjs 10/10 (admin ×2, teacher ×2, principal, HOD, student ×2, parent ×2), parent.cjs, e2e.cjs 0 page errors / 0 failed requests.

## 2026-10-16 — PilVidya UAT `8c223082` (5 commits since `eeb8d84d`) — gateway configs, notification categories, LLM fallback

Upstream: SMS / Email / WhatsApp gateway config tables (+ OTP / message logs), 8 new notification categories (user ID created,
module mapping, assessment notification/published, password reset, curriculum assigned, live-session reminder, results), LLM
fallback provider/model in `_shared/llm-resolver.ts`, enhanced LLM config page, teacher upgrade-dialog fix (`ad28917c` — the UAT-only
TeacherPortal patch was dropped; the checkout is clean again), concurrency/regression specs. UAT files: `/home/ubuntu/pilvidya-data-import/newmigs/20261016T043824Z`.

**Gateway migrations were a credential + account-takeover hole — UAT versions restrict them.** Upstream policies let anyone passing
`can_access_school()` — that school's teachers, **students and parents** — write the school's gateway row (API keys, SMTP password,
`temp_otp_code`), made the global row (school_id NULL, where the real keys go) readable by every signed-in user, and exposed the OTP
log tables (live `otp_code`) the same way. Nothing in the frontend reads them (edge functions use service_role), so on UAT config and
log tables are **platform-admin only** (`security_is_platform_admin`) and anon is revoked. Rehearsed: student sees 0 rows and cannot
insert; admin sees the config; anon has no grant. Upstream (and hosted) still have the open policies.

Other UAT reconciliations: `20261005140000_notification_config_update` — `ON CONFLICT (school_id, category)` has no matching constraint on
UAT; target changed to the real expression index (coalesce(school_id,'global'), category, coalesce(class_level), coalesce(board)) →
16 global categories. `llm_config.fallback_provider/fallback_model` added (upstream only edited `migration/sql-editor/113_…` in place,
which never reaches an existing DB) — required, because the new resolver selects them for every AI call. The seeded notification
UPDATE switches `assessment_overdue` and `fees` channels to include email/WhatsApp.
Grants 03 → 05 → 06 (regenerated) → 07; anon stays revoked on all 7 new tables.
Verified: logins.cjs 10/10, parent.cjs (all functions 200), e2e.cjs 0 page errors / 0 failed requests, no function boot errors.

## 2026-10-22 — PilVidya UAT `9c3faa77` (47 commits, Sprint 8-17, 26 new migrations)

`8c223082` → `9c3faa77`. Applied per file (`rw-query.sh uat`, one txn each), then 03 → 05 → gen06 → 06 → 07, then
`deploy-frontend.sh` (functions rsync + image `eduspeakreact:9c3faa77`). DB backup before apply:
`~/pilvidya-data-import/snapshots/eduspeak_uat_20261022T010049Z.dump` (DEV box). Working dir
`~/pilvidya-data-import/newmigs/20261022T005212Z/` (`up/` upstream, `uat/` deviations, `impersonate.sql`, `policydiff.sql`).

**What shipped:** realtime connections/events/topic comments, Sprint 9 video analytics, multi-language resources + user
language prefs, API documentation + developer API keys (self-managed), feature flags (+overrides, audit events),
data-retention policies/runs, production-readiness + disaster-recovery + system-health tables, FL CEFR thresholds /
placement / spaced-repetition review items, trainer curricula (+lessons/quizzes/resources/assignments),
**subscription validity core** (`subscriptions`, `subscription_events`, `subscription_settings` — enforcement_mode `off`,
scheduler disabled), `notification_log`, `report_exports`, ~25 new edge functions (all refuse anon except
`curriculum-learn-data`, which trusts body `student_profile_id` like other device-session student functions).

**All 26 applied verbatim except:**
- `20261016020000_sprint16_production_correctness_fixes` — **skipped 3 `CREATE POLICY`** (`Staff can manage ai_video_assets`,
  `nova_labs staff manage`, `ar_explainers staff manage`): bare `has_role(admin|teacher)` FOR ALL = any teacher of any
  school. UAT keeps its school-scoped write policies (`can_access_sprint_school`, `current_teacher_school_id`).
- UAT tail `zz_20261022_uat_tighten_new_table_writes`: upstream let ANY signed-in user (students/parents) INSERT/UPDATE
  `language_resources`, `production_readiness_checklist` and INSERT `video_candidates`, `video_verification_results`,
  `video_language_metadata`, `topic_evidence_pack`, `ai_generation_runs`, `provider_performance_metrics`, `backup_logs`;
  any teacher (`is_staff`) could change global `feature_flags`. Narrowed to `is_staff` / `security_is_platform_admin`.
  No frontend code writes these tables (edge functions use service_role).
- UAT tail `zz_20261022_uat_revoke_anon_new_tables`: new tables got anon SELECT via default privileges → revoked.

**Deploy-order gotcha (new):** `gen_06_upstream_anon_revokes.sh` reads the UAT checkout's migrations — **fast-forward the
checkout BEFORE regenerating 06**, else today's REVOKEs are missed. First pass left 8 functions anon-executable incl.
`run_retention_policy` and `run_subscription_validity_sweep`; fixed by ff → regen → re-apply 06.

**Verification:** impersonation diff (18 users × 6 roles, 320 existing tables): no change to any existing table; new
readable config: CEFR thresholds (all), `subscription_settings` (all), `data_retention_policies` (staff). Write probes:
student self-grant admin / insert verification results / language resources → 42501; teacher cross-school nova_labs /
ar_explainers / ai_video_assets / feature flags → 0 rows; parent insert subscriptions → 42501. Live: anon EXECUTE on
upstream-revoked functions none; anon privileges on new tables none; logins.cjs 10/10, parent.cjs (functions 200),
students.cjs (session survives reload), e2e 0 page errors / 0 failed requests. DB-Scripts
`EduSpeak Postgres Migration/20261022T*__pilvidya_*` (28 files).

**Open / known:** `subscription_access_snapshot(uuid)` has no caller check (any signed-in user can read any student's
plan + valid_till). `security_is_platform_admin` = `is_admin_user` = admin OR **principal** (upstream design) — principals
can write `subscriptions`/notification/report tables for all schools. `health-check` reports "unhealthy" because it
only reads env vars (YouTube key + extra LLM providers live in DB config on UAT); DB check is healthy.
`calculate-skill-growth` still 500 (table absent, dead upstream). 47 already-applied migrations were edited upstream
(DROP POLICY guards, has_role text overload, is_staff/is_admin_user incl. hod/principal) — UAT already equivalent, not replayed.

## 2026-10-23 — QA P1 fixes on UAT (`e849a53f`, branch `uat/qa-p1-fixes-20261023` on top of `9c3faa77`)

Three P1s from the 2026-10-22 QA rerun, fixed on UAT. **Pushed to GitHub `main` as `42c27584`** (cherry-picked onto upstream `84413dbb`, fast-forward, tests pass), so the next upstream deploy already contains it — the local UAT branch can simply be dropped. Upstream `main` had moved to `fc90dcd5` (391 files) and was
**not** pulled; the fix commit sits on a local branch in the UAT checkout. Before the next upstream deploy:
`git checkout main && git merge --ff-only origin/main`, then re-apply or drop the branch depending on upstream.

| P1 | Root cause | Fix |
|---|---|---|
| Plan lock only in the sidebar (Free student opened Foreign Languages / Report Cards / Community / Fees by URL or dashboard card) | Plan access is client-side and only `RoleNavSidebar` consulted it. | `PlanRouteGuard` inside `AppLayout`: `planGatedItemForPath(role, pathname)` (roleNav) + `usePlanAccess().isEnabled` — same keys/exemptions as the sidebar; locked routes render a "not included in your current plan" page. Whole-page routes only; `#hash` sections are gated by their own pages. Still client-side (data APIs not plan-gated). |
| My Portal spinner forever | `student-360` wrapped `response.body` in a new `Response` in its `Deno.serve`. On our self-hosted **edge-runtime v1.58 that never completes** — every call hung (even `{}`), probes: re-wrap 20 s timeout vs `await r.text()` 35 ms. `admin-manage-users` and `admin-subscriptions` had the same `withRequestCors` pattern → also hung on UAT. | Set CORS headers on the response we built (`response.headers.set`) and return it. `virtual-tutor` re-wraps a **fetch** stream (SSE) — different case, left alone. **Rule: never `new Response(otherResponse.body, …)` in functions for this runtime.** |
| UAT DB behind frontend (4 objects) | `20260922150000_foreign_language_gamification` never applied; `video_candidates.status/score/updated_at/rejection_reason/override_reason/school_id` are in **no** upstream migration (hosted-only). | DB-Scripts `…__pilvidya_fl_gamification_and_video_candidates_columns.sql`: achievements staff read scoped by `can_access_sprint_school` (upstream used unscoped `is_staff`), `record_fl_activity` XP clamped 0..100. |

**Verified (browser, test-login set):** Free student → all 4 routes + dashboard card show the locked page; My Portal
`portal_dashboard` 200 in 4.8 s with lessons; student `daily_goal_xp` / achievements / `record_fl_activity` 200 (XP cap
works); admin Content Approval & Media, Students, Subscriptions, Admin Users load; 0 API errors. Vitest:
`planRouteGuard.regression` + `roleNavigation` pass; `commercialPlanMenus` 4 failures are pre-existing on `9c3faa77`.

**Open (found, not fixed):** `video_candidates` SELECT policy is `auth.uid() IS NOT NULL` (any signed-in user reads all
rows incl. answers); plan gating is UI-only; functions container has no `APP_ORIGIN`/`SITE_URL`.
**Correction (2026-10-23):** that CORS fallback is NOT harmless — POST replies from functions using `corsHeadersFor()` carry
`Access-Control-Allow-Origin: http://localhost:5173`, so on **aividya.si** (cross-origin to the API) the browser rejects them
(student register → "password not synced", login → "Failed to fetch"). Only preflight/`corsHeaders`-constant functions get `*`.
Proposed fix: gateway `/sb/` echoes allowed origins (map) — not yet applied. Onboarding analysis + redesign doc:
pl-uat-public-docs/pilvidya-student-onboarding-solution-20261023-b71e4c/index.html

## 2026-10-23 (later) — deployed `63936bf9` (upstream release + QA fixes)

UAT moved from `9c3faa77` (+ QA-fix branch) to GitHub `main`. Upstream shipped **School SWOT** (`/swot`),
**Metabase Dashboards** (`/dashboards`), and the **subscription validity go-live layer** (institute mapping,
`subscription-reports` function, reporting views, enforcement impact). Retired functions `topic-content-checker` /
`topic-content-maker` were removed by the rsync. `migration/sql-editor` changes were header renumbering only.

| Upstream migration | UAT action |
|---|---|
| `20261022004000_metabase_and_swot_tables` | **Adapted.** Upstream read policy `can_access_school()` also admits the school's students + parents → every classmate could read a student's SWOT; writes allowed any teacher of any school. UAT: per-student rows read via `can_access_student(student_id)`, writes = admin or same-school teacher, exports staff-only. |
| `20261022007000_swot_metabase_menus_and_seed` | As shipped (5 menus enabled on every plan + starter dashboard). |
| `20261022110000_subscription_institute_mapping_and_reporting` | As shipped + `subscription_access_snapshot` / `institute_coverage` ACL restored (DROP/CREATE reset it to PUBLIC) + anon revoked on new tables. Backfill mapped 14/54 students, 14/25 teachers (exact name matches). |
| `20261022120000_subscription_enforcement_impact` | As shipped + anon/PUBLIC revoked on `enforcement_impact()`. |
| `20261023103734_seed_operational_subscription_setup` | **Skipped — needs an Ops/product decision.** Written for a 2-student DB: on UAT it would map **every** student and teacher to one "Demo Institute" with a School-plan subscription (upgrading everyone), set enforcement to `dry_run`, activate `subscription-validity-daily`, and email ops@/finance@ report packs. `enforcement_mode` stays `off`. |

**Grant steps: `07_drizzle_revokes.sql` now also re-closes** the `rpt_*` views (03_grants gave `authenticated`
SELECT; `rpt_student_access` lists every student's name + mobile) and the three subscription SECURITY DEFINER
functions (03 gave anon EXECUTE). Order stays 03 → 05 → 06 → 07.

**Build:** upstream added `jspdf` / `jspdf-autotable` to `frontend/package.json` without updating
`package-lock.json` (their CI uses `bun.lock`), so `npm ci` refused. `Dockerfile.uat-build` now falls back to
`npm install` (ponytail; upgrade = bun --frozen-lockfile).

**Plan guard regression found + fixed (`63936bf9`, pushed to main):** upstream `805bdc84` moved Foreign Languages,
lessons, practice, mock tests, tutor etc. from `AppLayout` to `SubscriptionGuarded` (renders without AppLayout),
so the route plan lock no longer applied — a Free student could open Foreign Languages again. `SubscriptionGuarded`
now wraps `PlanRouteGuard` (resolves the nav role itself); a regression test asserts every plan-gated menu route is
wrapped by AppLayout or SubscriptionGuarded (verified it fails without the fix).

**Verified:** 13 test-set + 10 demo logins land correctly with 0 errors; Free student sidebar vs route lock agree on
all 24 student menu pages; My Portal 0.6 s; FL gamification/achievements 200; `/swot` and `/dashboards` load for
student/teacher/admin; admin Subscriptions / Content Approval / Admin Users load; student gets 403 on
`rpt_student_access`; e2e.cjs 0 page errors / 0 failed requests; bundle has no DEV / supabase.co hosts.

**Open:** `frontend/src/lib/schoolScope.ts` selects `parent_profiles.school_id`, which no migration creates → 400
on admin pages (harmless fall-through) and parents' SWOT/Dashboards cannot scope to their child's school.

## 2026-10-26 — PilVidya UAT: DB + functions at `5114b6e9`, frontend at `2d4a22c5` (upstream `main` does not build)

43 upstream commits (Sprints 1–17, 10-23 → 10-26). Working files: `/home/ubuntu/pilvidya-data-import/newmigs/20261026T014425Z` on the DEV box
(`*.upstream.sql` / `*.uat.sql` / `SKIPPED.md` / `dryrun.sql`). Applied one transaction per file, then 03 → 05 → gen_06/06 → 07.
DB-Scripts `EduSpeak Postgres Migration/20261026T015827Z…T015842Z` (16 files, PROD pending).

| Upstream migration | UAT action |
|---|---|
| `20261023000000_gap_fixes`, `000001_parent_consents_reconcile`, `000002_co_parent_invites`, `140000_create_app_events`, `150000_add_parent_student_menu_and_dashboards`, `160000_sprint2_quiz_persistence`, `20261024000001_teacher_grade_entry`, `020000_orphan_cleanup` (0 orphan rows on UAT), `070000_offline_outbox` | As shipped. `app_events` seeds 7 pending events; they are inert because `subscription-validity-daily` is inactive (and `SUBSCRIPTION_CRON_SECRET` is not set). Student/parent Dashboards + parent My SWOT menus enabled on every plan. |
| `20261024050000_student_learning_tracking` | Badge `category` CHECK also allows `completion` (upstream's own seed violated it). |
| `20261024000000_atomic_lesson_progress` | **Adapted.** `save_lesson_progress_atomic` is SECURITY DEFINER and took any `p_student_profile_id` → any signed-in user could write any student's progress. Now EXECUTE for **service_role only** (its only caller, `student-360`, uses the service-role client; also enforced in `07_drizzle_revokes.sql` because 03 re-grants). Fixed upstream bugs: status text selected into an int (2nd save errored), insert into non-existent `source_type/source_id/last_activity_at` (13 cols / 12 values), `student_progress.user_id` (FK → auth.users) given the profile id. Rehearsed: 3 saves keep the best score and never un-complete. |
| `20261024030000_sprint5_ai_media_operations` | Teacher write on `pronunciation_scores` limited to `is_teacher_for_student` (upstream: any teacher, any school, FOR ALL incl. read); `function_capacity_warnings` is `security_invoker`. |
| `20261024040000_teacher_assigned_assessments` | Only `assessment_assignments.due_at` + indexes. Its policies let any teacher read/update/delete every school's assignments; UAT keeps the `*_scoped` policies. |
| `20261024050000_sprint10_competition_engine` | Tables + **read** policies only. Writes go through `competition-manager` (service role, checks school + role); upstream client policies let any teacher create competitions for any school and students update their own score/rank. Its `DROP FUNCTION current_*_profile_id()` fails (104/23 dependent policies) and is dropped; UAT versions are equivalent. |
| `20261024080000_sprint9_parent_teacher_communication` | `parent_messages` / `ptm_sessions` scoped to the parent's verified child or the teacher's own student (with WITH CHECK). `school_announcements` read = `can_access_school` (upstream join let any parent read every school and hid them from the school's teachers); write = creator teacher in own school. |
| `20261024999999_uat_new_tables_revoke_anon` (UAT-only) | pluatadmin's default ACL grants anon SELECT on new tables; revoked on the 17 new tables. |
| **Skipped:** `20260420085445` (rewritten April llm_config), `20261022110000` (upstream replaced it with the literal `... (full SQL content)`), `20261022120000` (rewrite references undeclared `v_today` in a view), `20261023170000` (teacher_content `OR has_role(teacher)` widening; `teacher_best_scores` view can't take RLS, unused), `20261024010000` (`institute_users` policy self-references → infinite recursion; opens institutes to all users), `20261024060000` (columns UAT lacks; UAT already scoped). | |

**Frontend held at `2d4a22c5` (Sprint 4, 10-24).** Upstream `main` fails `vite build`: 15 pages added in Sprints 5–17
don't parse (AdminTransportManagement, AdminSystemHealth, AdminPaymentManagement, AdminSubscriptionManagement,
AdminProductionReadiness, AdminRateLimitConfig, AdminAnnouncementAnnouncements, CompetitionList/Detail/Leaderboard,
FunctionCapacity, Gradebook, ParentCommunicationHub, TeacherLiveClassManagement…). An esbuild parse of every changed
file per commit shows `2d4a22c5` is the newest clean commit; it contains the 10-23 plan-guard fix (`63936bf9`).
It was built from a worktree (`git worktree add /tmp/pv2d4 2d4a22c5`); `deploy-frontend.sh` always builds HEAD.
Edge functions are at `5114b6e9` (additive). Redeploy the frontend from `main` once upstream fixes the pages.

**Verified:** 13/13 test accounts (admin, counselor, teacher×2, student×4+, parent×2) land with 0 errors / 0 5xx;
e2e.cjs 0 page errors / 0 failed requests / 0 /sb ≥400; students.cjs + parent.cjs function calls all 200; bundle has no
DEV / supabase.co hosts. Post-grant checks: anon on new tables 0, `save_lesson_progress_atomic` not executable by
authenticated/anon, `rpt_student_access` still service-role only.

## 2026-10-29 — deployed `f0edabbf` (upstream `83c8e3dd`, 93 commits, + 2 fix commits)

**New:** Foreign Language Assessment Studio (teacher) + FL results (parent), competitive-exam Q-bank (NEET/JEE/CET/CUET)
with teacher/admin Q-Bank Upload, AI Doubt Bot + Teacher Lesson Builder tables, WhatsApp digest function, 15-min idle
timeout, beginner/advanced/enterprise plan tiers, event-driven background work (`app_events` + `app-event-dispatcher`
replacing cron). `main` builds again (was unbuildable on 10-26).

| Upstream migration | UAT action |
|---|---|
| `20261021120001_subscription_reporting_views` | Skipped — older definition of views superseded by 20261022120000 (already applied). |
| `20261025000000_sprint11_demo_seed_data`, `20261026000000_restore_login_credentials`, `20261026000001_create_admin_users`, `20261026000002_create_demo_students_4_boards`, `20261026000003_create_test_student_9820065335` | **Skipped — credential/seed files.** They set student passwords to their mobile number, reset every parent to `Parent@123` and teachers to `Teacher@123`, make three personal email addresses platform admins, create `admin@eduspeak.in` with password `123456` + admin role, and seed demo schools/students — all with passwords committed in the repo. |
| `20261025000000_event_driven_replace_cron` | Adapted: `emit_app_event` service_role only (upstream: every signed-in user); FL-content trigger guarded (table absent) and invalid `CREATE TRIGGER IF NOT EXISTS` removed. |
| `20261025000001_remove_pg_cron_dependency`, `20261026120000_plan_access_enhancement`, `20261027000000/01` Q-bank | As shipped. |
| `20261027000002_foreign_language_assessments` | Adapted: staff writes scoped to own school; students SELECT-only on own attempts (upstream FOR ALL → could edit scores); attempts readable via `can_access_student` (upstream had a branch true for everyone); `record_fl_assessment_attempt` checks the caller, sets search_path, casts score to integer (`record_skill_attempt(int)` — upstream would fail every call). |
| `20261028000001_doubt_bot_system` | Adapted: upstream file failed (undefined alias `tc`, missing `class_students`); student policies compared `auth.uid()` to a student_profiles id; lessons readable within own school. |
| drizzle `0003_scope_evidence_subscriptions_parent_links` | Applied (real fix: any teacher could manage any school's parent links/subscriptions) minus absent `topic_evidence_profile`; **keeps `uat_teacher_subscriptions_same_school_student_read`** (students inherit the school plan). |
| Old migrations edited in place (`commercial_plan_rbac…`, `20260420080038…`) | Lifted only the new menu rows (teacher.fl-assessment, teacher.qbank-upload, parent.fl-assessment-results), insert-only. |

**Background processing paused on purpose.** The new `admin-cron-jobs` tick forwards to `app-event-dispatcher`, so the
UAT scheduler (`eduspeak-sb-scheduler`, every minute) would start sending outbox messages, subscription sweeps, YouTube
video refreshes and retention deletes. UAT ran with every job inactive, so the scheduler container is **stopped with
restart=no** until Ops decides. Enable: `docker update --restart=unless-stopped eduspeak-sb-scheduler && docker start
eduspeak-sb-scheduler` (7 pending kick events from 10-26 will run on the first tick).

**`admin@eduspeak.in` reserved.** Upstream hard-codes it as a platform admin in `frontend/src/lib/adminAccess.ts`
(UI-level gate); UAT sign-up is open with autoconfirm and the address was unclaimed, so anyone could have signed up as
it and got the admin screens. A no-role account with a random, unrecorded password now holds the email.

**Grant step 07** also closes `emit_app_event` (authenticated), `record_fl_assessment_attempt` (anon) and anon SELECT on
the new tables. **Build:** fine with `Dockerfile.uat-build`.

**Upstream frontend bugs:** fixed + pushed `88709abe` (admin Q-Bank Upload section crashed: missing `sectionTitle`
entry; parent FL Results missing `useNavigate`) and `f0edabbf` (missing `CardDescription`). A TypeScript pass over this
release's files found **29 more pages with undefined components/functions** (e.g. AdminPaymentManagement,
AdminSubscriptionManagement, Competition*, StudentGrades, PronunciationPractice, AdminAttendanceDashboard…). None is in a
menu; 18 are routed (crash when the URL is opened directly), 11 are unrouted. Several call functions that were never
written (`loadData`, `markAsPaid`, `generateLink`), so these need upstream work, not import fixes.

**Verified:** 13 test-set + 10 demo logins; admin 54/54, teacher 18/18, parent 19/19 sections render (fresh load each);
student sidebar vs route lock 24/24; FL Studio, Q-Bank Upload, Competitive Exams, SWOT load; e2e.cjs clean; bundle clean.
aividya.si CORS (`corsHeadersFor` → localhost:5173) still unfixed — gateway change awaiting approval.


## 2026-10-30 — PilVidya UAT `8290aba0` (upstream `4b71269b` + two release fixes)

Frontend and edge functions use GitHub `main`; the frontend image is built **on UAT** with
`~/eduspeak-sb/Dockerfile.uat-build`, retaining the vendored logo and `/sw.js` handling.
Upstream adds expanded **LLM and System Config** (AI/content/messaging categories and fallback fields),
school context in lesson/portal requests, an admin journey switcher, and subscription UI components.
The new `AdminSubscriptionDashboard` and its supporting components are not connected to the app router;
the established admin subscription screen remains the live flow.

### Release fixes on GitHub main

- `a2e26275`: removed the separate `student_quiz_submissions` insert from `student-360`.
  `save_lesson_progress_atomic` already inserts the submission inside its transaction; upstream's new
  insert would have doubled every attempt. The endpoint still retains the best result. A rollback-only
  DB check confirmed one submission per save, best score retained, and completed status retained.
- `8290aba0`: `llm-config` rejects unsupported features/providers with HTTP 400 instead of silently
  mapping them to `__default__` / `lovable`. The expanded frontend advertises keys/providers that the
  backend does not yet implement; saving those must never overwrite the global default. These new
  unsupported choices remain unavailable until upstream implements their contracts.

### Database review — no permanent schema/data migration needed

| New upstream file | UAT decision |
|---|---|
| `20261021120004_subscription_reporting_views` | **Skipped.** Placeholder `SELECT 1 AS student_id`; retain the real reporting views. |
| `20261021120004_subscription_validity_step4` | **Skipped.** Rollback-only rehearsal fails with `c_rank is not a known variable`. Also references undeclared `c_*`/`best`, has an invalid sweep UPDATE alias, and repeats an operational job seed. Retain the working access snapshot, school mapping, reporting and permission rules. |
| `20261031000000_llm_config_fallback_columns` | **Already satisfied.** `fallback_provider` and `fallback_model` both exist as text on UAT; no DDL needed. |

Working access/reporting each cover all 56 students. Enforcement stays `off`; `subscription-validity-daily`
stays inactive; the event scheduler remains absent/stopped and the seven pending background events remain
pending. Credential-reset/admin-seed migrations skipped in previous releases remain unapplied. No grant sweep
was needed: authenticated/anon still cannot read password hashes or session tokens, reporting views remain
service-role-only, and `save_lesson_progress_atomic` is still service-role-only.

### aividya.si cross-origin login repaired in deployment configuration

`functions-secrets.env` now sets `APP_ORIGIN=https://aividya.si`; the functions container was recreated
with `auto_deploy.sh pilvidya-functions`. The function response previously returned localhost as its origin.
The auth service also returned no allowed origin for cross-origin preflights, so the function setting alone
was insufficient. The `/sb/` block of `/etc/nginx/sites-available/pilvidya-uat.conf` now applies one CORS
policy to auth, REST, storage and functions: an exact origin map for `https://pilvidya.uat.pluginlive.com`
and `https://aividya.si`, standard methods, Supabase SDK headers, PostgREST profile/preference/range headers, and storage upload headers;
OPTIONS 204; and suppression of conflicting upstream CORS headers. Unknown origins receive no allowed-origin header. `nginx -t` passed before reload.
This supersedes the earlier notes saying the alias CORS issue was awaiting approval/unfixed.

The UAT `~/auto_deploy.sh` dispatcher now supports `pilvidya`/`eduspeak` (existing frontend/functions
workflow), `pilvidya-functions` (only the functions service configuration), and `pilvidya-proxy`
(validate/reload host nginx). Database review and checkout fast-forward remain prerequisites; the
frontend helper builds the checked-out commit. These scoped paths bypass the legacy service notification
branch. The Node adjunct was not redeployed.

### Verification and remaining limits

- Initial release checks: all **13 QA accounts** and **10 demo accounts** land correctly; no page errors or
  server errors. Canonical-host student sessions survive reload; student and parent function calls return 200.
- Final `8290aba0` verification: admin, teacher, student and parent all sign in on **aividya.si** and reach their dashboards without page errors/5xx. Both hostnames serve `8290aba0`; final canonical browser smoke has zero page errors, failed requests, hosted-Supabase requests or API responses >=400.
- Admin/teacher LLM configuration pages render their new headings and fallback columns without page errors/5xx.
- Live invalid-feature/provider probes return 400 and leave the configuration list unchanged.
- Required-route manifest and production build pass; bundle scan finds no DEV or hosted-project Supabase endpoints.
- Release regression selection: **18/18 pass** (lesson/teacher portal, plan guard, admin provider keys).
- Full upstream suite is **not green**: 1,415 passed / 3 failed / 14 skipped, six failed files and one unhandled error.
  Failures include missing `StudentFlAssessmentResults.tsx`, malformed new E2E specs, stale Q-Bank/enterprise
  expectations, AI Doubt Bot fallback coverage, and missing `date-fns` for the unused AttendanceTracker page.
  ESLint has 14 errors / 128 warnings; edge syntax parses all 241 files, while the name check finds undeclared
  names in 11 unchanged functions. These are not a passing full regression certification.
- The standalone `/school/llm-config` page still needs upstream work for users without `teacher_profiles.user_id`
  mapping or a school: its loading state has no empty-state exit. Existing teacher/admin hash-menu configuration
  remains available. Other previously documented unfinished direct routes remain outside this release's fixes.

Rollback: original image `eduspeakreact:f0edabbf` is retained/tagged; UAT snapshot
`~/pilvidya-predeploy-20261030T120649Z/` contains functions, container definitions, frontend env, deployment
scripts, pre-change origin environment, compose file and nginx site configuration. Public/reporting DB backup:
`/home/ubuntu/eduspeak-pg-migration/backups/eduspeak_uat_predeploy_20261030T120649Z.dump` on the DEV box.

## 2026-11-01 — PilVidya UAT `dc68323c` (upstream `7da90344`, 82 commits, + 1 UAT fix commit)

Both hosts (pilvidya.uat.pluginlive.com, aividya.si) serve `eduspeakreact:dc68323c`. The UAT checkout is on local
branch **`uat/pv-fixes-20261101`** = upstream `main` 7da90344 + one fix commit (not pushed to GitHub). Next deploy:
`git checkout main && git merge --ff-only origin/main`, then re-apply the fix only if upstream hasn't fixed it.

**New upstream (Sprints 5–17):** SWOT score engine + versioned reports, curriculum live sessions, PWA/offline sync,
admin operations (institute onboarding, fee payments, academic calendar, exam schedules), parent–teacher chat, ~39
new `ai-*` edge functions.

### Database (DB-Scripts `20261101T144552Z__pilvidya_swot_engine_live_sessions_pwa_admin_ops.sql`)
- 18 new tables created. **Upstream policies replaced**: upstream let any teacher/principal/admin of *any* school
  read and write every row (`EXISTS user_roles … role IN (...)`), and let students `FOR ALL` their own fee_payments.
  UAT: student-keyed rows → `can_access_student(student_id)` read, platform-admin write; institute-keyed rows →
  new `my_institute_ids()` (institute_users + student/teacher profile `institute_id`), staff-of-that-institute write.
  New tables' `school_id` FK → `institutes(id)` (not `schools`; UAT school and institute ids do not overlap).
- Sprint 7/9 statements on tables UAT already has (`curriculum_resources/lessons/quizzes/assignments`,
  `fee_structures`, `fee_invoices` — different columns) dropped, plus upstream `student_has_curriculum` (UAT has its
  own overloads) and the `v_curriculum_summary` / `v_fee_collection_summary` views.
- New SECDEF fns (`run_swot_scoring_engine`, `generate_swot_classification`, `register_pwa_device`,
  `queue_offline_sync`, `create_fee_invoice`, `generate_fee_invoice_number`, `check_curriculum_access`) have no
  caller checks → `service_role` only. **03_grants re-grants anon EXECUTE on all functions — re-run the file's
  lockdown section after 03 → 05 → 06 → 07.**
- `sql_fix_scripts.sql` 2026-10-31 sections applied (institute_users recursion-free helpers + scoped policies,
  `teacher_profiles_read_scoped`); `ai_usage_logs` part skipped (table not on UAT).
- `20261021120004_subscription_validity_step4` (edited in place upstream) re-run.
- **Skipped:** `20261031_live_schema_repair` (`USING (true)` on institutes/institute_users; columns already present),
  `20261030000001` / `20261030000004` (hosted-dev demo-data seeds with hard-coded ids).

### Edge functions — 39 new functions HELD
`~/eduspeak-sb/functions.hold` (rsync `--exclude-from` in `~/pilvidya-checks/deploy-frontend.sh`) keeps 39 new `ai-*`
functions and `realtime-chat` off UAT. Each creates a **service-role** client and never verifies the caller, so
anyone with the public anon key could e.g. read any parent–teacher conversation (`ai-parent-teacher-messages`) or mark
any invoice paid (`ai-fee-payment-process`). They return 404 on UAT; the frontend pages that call them show errors.
Release a function by deleting its line once it checks the caller's JWT and tenancy. `curriculum-live-session-manager`
(has a `getUser` check) is deployed.

### Frontend fix (`dc68323c`)
- `ParentFeesView`: missing `useCallback` import + `targetStudentId` read inside a `useMemo` above its declaration
  (TDZ) → parent **Fees** tab showed "This screen needs to restart". Fixed.
- `StudentDashboard`: `clearStudentSessionLocally` used without import → revoked-session path threw instead of
  signing the student out. Fixed.

### Known, not fixed (pre-existing, also broken on `8290aba0`)
- Admin `/admin/institutes`, `/admin/payments`, `/admin/subscriptions`, `/teacher/live-class-management` hit the
  error screen: upstream pages reference undeclared components/functions (`Select*`, `loadPayments`,
  `loadSubscriptions`, `loadClasses`, …). Needs real code from upstream.
- Parent Fees tab now renders but `parent-fees` answers "Invalid or expired session" (same call as before).
- `src/components/ai/ParentTeacherChat.tsx` does not parse (not in the build graph); the TS2304 scan must exclude
  `src/components/ai/` or tsc stops at the syntax error and reports 0 files.

### Verification
13 tester logins + 10 demo logins land on their dashboards with no page errors/5xx; plan-locked student routes
(Foreign Languages, Report Cards, Community, Fees) show the upgrade screen; no anon grants on the new tables; locked
SECDEF fns not executable by anon/authenticated; held functions 404 on both hosts.

## 2026-11-02 — PilVidya UAT `f440c75a` (upstream `d932b39f`, 11 commits, + the 11-01 UAT fix re-applied)

UAT checkout is on local branch **`uat/pv-fixes-20261102`** = `main` d932b39f + cherry-picked fix (parent Fees tab /
StudentDashboard import; upstream still hasn't fixed it). Not pushed to GitHub.

**New upstream:** foreign-language speaking assessments, Sprint 15 study groups, brochure page.

- **DB** (DB-Scripts `…__pilvidya_fl_speaking_assessments.sql`): `fl_speaking_assessments` + enums + view + 2 readers.
  Upstream view `student_speaking_progress` lacked `security_invoker` (every signed-in user would read every
  student's scores) and the SECDEF readers took any student id → fixed (view `security_invoker=true`, readers gated by
  `can_access_student`). Upstream teacher/admin policies used `teacher_profiles.user_id` (NULL on UAT) and
  `admin_profiles` (absent) → one `can_access_student` SELECT policy. The `sql_fix_scripts.sql` change (drop
  `institute_users_select`) was already true on UAT.
- **Edge functions:** 5 more held in `~/eduspeak-sb/functions.hold` (45 total): the 4 `ai-study-group-*` fns
  (service role, no caller check) and `speaking-assessment` (reads the request body three times, so the session check
  always fails; also calls `api.openai.com` directly instead of the LiteLLM gateway).
- **Verification:** 13 tester + 10 demo logins clean; plan locks hold; parent Fees tab renders (still the pre-existing
  "Invalid or expired session" from `parent-fees`); new objects have no anon access.

## 2026-11-04 — PilVidya UAT: DB + functions at `d4e2189f`, frontend at `87d05124` (upstream `main` does not build)

Both hosts serve `eduspeakreact:87d05124` = upstream `7ffcf271` + the Fees/StudentDashboard fix. Checkout is on local
branch **`uat/pv-frontend-20261104`** (not pushed); `main` is at `d4e2189f`. Next deploy: `git checkout main`, ff, then
re-check whether the build works.

**Why the frontend is held:** from `86127b85` upstream `main` fails to build: `App.tsx` routes to
`pages/SimulationPlayer` and `pages/CompetitionPlayer` (never committed) and 16 changed files do not parse, including
the whole simulation and competition UI, `MySimulations`, `StudentLiveClasses`, `CompetitionList`, `i18n/rtl-provider`.
Scan per round: esbuild-parse changed files (`~/ae-sample/node_modules/esbuild/bin/esbuild --loader=tsx`) plus
`~/pvdeploy/scanimp.py` for unresolved imports, before the first build.

**DB** (DB-Scripts `…__pilvidya_simulations_multilanguage_analytics_mock_tests.sql`): 16 new tables. Students can start
and submit their own simulation attempts but cannot write `overall_score`/`passed` or edit after submit. Translations
are platform-admin write. `mock_tests`: global catalogue platform-admin only; school rows by `my_institute_ids()`.
Skipped files and reasons are in the script header.

**Functions:** 7 more held (52 total): `grade-simulation-attempt` (any caller with `teacher_override` gets the
service-role path and can grade any attempt), `generate-simulation`, `generate-excel-scenario`,
`simulate-excel-scenario` (body read 3x, session check can never pass), `ai-analytics-dashboard`,
`ai-subscription-access`, `ai-curriculum-live-session-manager` (`const { data: user } = getUser()` is always truthy,
`user.id` undefined; not a real check).

**Lockdown gotcha:** a failing line rolls the whole lockdown back and leaves 03's anon EXECUTE re-grants in place.
Always confirm `has_function_privilege('anon', …)` after it (happened this round, open for about a minute).

**Verification:** 13 tester + 10 demo logins clean; plan locks hold; held functions 404 on both hosts; rolled-back RLS
probes: student score forge, translation write and mock_tests write refused; plain teacher refused global mock test and
global simulation, allowed own-school simulation.

## 2026-11-05 — PilVidya UAT `95e5f8ba` (upstream `5ee522c4`, 20 commits, + 2 UAT fix commits)

Frontend, DB and functions are all on current upstream again; the 11-04 frontend hold is over. Checkout is on local
branch **`uat/pv-fixes-20261105`** (not pushed): the Fees/StudentDashboard fix, plus a build fix for `5ee522c4`
(`SimulationReviewQueue` unbalanced JSX + second `TYPE_LABELS`, bare `<` in `SimulationAnalytics`, wrong `alert-dialog`
path). No SQL this round, so the grant baselines were not re-run.

**Functions:** 2 more held (54): `api-gateway` (does not compile, uses `api_keys`/`api_usage_logs` that exist nowhere,
forwards any path to PostgREST) and `speaking-assessment-generate` (body read 3x). `api-documentation` deployed (static
docs, no data access). Sprint 12 API screens (`components/api`) do not parse and are not in the build.

**Pages that crash when opened (all pre-existing, not from this deploy):** `/competitions`, `/competitions/create`,
`/student/competitions`, `/admin/competitions`, `/analytics`, `/admin/analytics`, `/simulation-test`, `/student/grades`,
`/student/pronunciation-practice`, `/admin/institutes`, `/admin/payments`, `/admin/subscriptions`. Most are plain
missing imports. `tsc` TS2304 lists 33 files; scope the scan with an esbuild metafile (`--metafile`, inputs under
`src/`) so files outside the build graph don't stop tsc at a syntax error.

**Verification:** 13 tester + 10 demo logins clean; plan locks hold; held functions 404 on both hosts.

## 2026-11-05 (later) — PilVidya UAT `59f7df92` (upstream `fd629618`, 1 commit)

Upstream moved `setStudentApproval` above the `switch` in `admin-manage-users` (it was declared inside the switch and
hit a TDZ error, so admin student approve/reject failed). Checkout branch **`uat/pv-fixes-20261105b`** = `main` + the two
UAT fix commits, not pushed. No SQL, no frontend change. Checked: the action now answers its own validation errors for
an admin and refuses a logged-out caller; 10 demo logins pass. A real approve/reject on a student row was not run.
The crash list and 54 held functions from the entry above are unchanged.

## 2026-11-06 — PilVidya UAT `befb2636` (upstream `0d89e3b2`, 20 commits, + Fees/StudentDashboard fix)

Upstream builds unpatched again; the UAT build fix is dropped. Checkout: local branch **`uat/pv-fixes-20261106`** = `main`
+ the one fix commit (not pushed).

**New:** admin pages for branch-board mapping, data quality, workflow builder, audit log, fee reconciliation, concessions and
refunds, leave management, condonation/shortage; `admin-create-teacher` accepts `schoolName` and needs `profiles.email`.

**DB** (DB-Scripts `…__pilvidya_branch_scoping_workflow_audit_fee_reconciliation.sql`, reasons in its header): upstream's
`… OR branch_id IS NULL` read rules skipped (would expose all fee invoices). Workflow rows: staff of the school, the starter,
assignee. Approval only by the task assignee or admin. `audit_events` written only through `append_audit_event`, service role
only (no caller uses it yet, so the audit log stays empty until one does). Student fee rows via `can_access_student`;
`payment_providers` admin only; day close and settlements admin or finance. `20261106104137` skipped.
Lockdown file extended; it is now part of the dry run before apply.

**Verification:** 13 tester + 10 demo logins clean; plan locks hold; 8 new admin pages load; rolled-back probes as student:
no provider or other-school rows, approval / audit insert / `append_audit_event` refused; admin reads the 3 reports.
The 12 crashing pages from 2026-11-05 are unchanged; held functions still 54.

## 2026-11-06 (later) — PilVidya UAT `6cf4e229` (upstream `292ca59d`, 4 commits, + 2 UAT fixes)

No SQL. Checkout: local branch **`uat/pv-fixes-20261106b`** (not pushed) = `main` + Fees/StudentDashboard fix + board select fix.

**Teacher creation:** admin form is now board-first and requires a school; `admin-create-teacher` no longer upserts `profiles`.
Upstream's form shipped broken: `value={normalizeBoard(board)}` shows CBSE for an empty board (`normalizeBoard('')` is `cbse`),
so the school list stayed hidden and re-picking CBSE fired nothing. UAT fix: `value={board}`. School list filters on
`schools.board` (all 4 UAT schools are `cbse`).

**Known, not fixed (since 2026-08-29):** `admin-create-teacher` ignores `body.password` and generates a random one, returned
as `temporary_password`. `AdminSchoolSetup` displays it; the Admin Dashboard form does not and says "can now log in", so a
teacher created there cannot sign in with the password typed. Checked with a real create (account removed afterwards).

**Also seen 2026-11-06 (not fixed):** `student-authenticate-profile` logs two errors on student sign-in. It inserts `profiles.board`
(no such column on UAT) and upserts `user_roles` with `onConflict: user_id` (UAT's unique key is `user_id, role`). Sign-in still works,
but 55 students have no `profiles` row and 51 have no `student` role row.

## 2026-11-07 — PilVidya UAT `3bfe2a22` (upstream `4e57196e`, 16 commits, + 3 UAT fixes)

Checkout: local branch **`uat/pv-fixes-20261107`** (not pushed) = `main` + Fees/StudentDashboard fix + board select fix + `index.html` restore.

**`index.html` held at `292ca59d`.** `c77bd8be` replaced it with a static marketing page with no `<div id="root">`, so
`createRoot` would throw and the whole app would be blank; a bare `<0.6×` also fails `vite build`, which is what caught it. The esbuild
scan starts at `main.tsx` and does not see `index.html`: diff `frontend/index.html` every round and confirm `id="root"`. That page
also claims "SOC 2 Type II Certified" and uses placeholder testimonials, so it needs a business check before any use. The React home in
`Index.tsx` is live.

**DB** (DB-Scripts `…__pilvidya_library_question_governance_quiz_video_tracking.sql`, reasons in its header): 15 new tables and
`question_bank` columns. Upstream opened `question_bank` to callers with no sign-in; refused. Quiz attempt and video playback
writes are service role + platform admin; no caller writes them yet. Library writes admin only (catalogue has no school column).
Skipped: `20261117000000_sprint7_curriculum_live_sessions`, drizzle `0004` (`is_school_staff` absent).

**Verification:** 13 tester + 10 demo logins clean; plan locks hold; `/admin/library-admin` and `/admin/library-catalogue` load; home
page renders on both hosts. Rolled-back probes: student score and video forge refused, plain teacher vendor write refused, anon
`question_bank` denied. The 12 crashing pages and 54 held functions are unchanged.

## 2026-11-07 (later) — PilVidya UAT `dfeacc5c`, now GitHub `main`

UAT checkout is back on `main`; no local-only branch. The four UAT fixes are on GitHub: Fees/StudentDashboard, teacher board select,
`index.html` restore (next deploy: confirm `id="root"` survives upstream's next edit), and `admin-manage-users`.

**`admin-manage-users`:** `ASSIGNABLE_PLANS` now comes from `SUBSCRIPTION_PLANS`, so Beginner, Advanced and Enterprise save. New actions
`updateTeacherProfile` and `updateStudentProfile` take allow-listed fields only; `school_id` follows `school_name`, and an unknown school is
refused. Audit rows go through the shared `writeAudit`: `admin_audit_log` has no `actor_user_id` or `metadata`, which previously failed the
request after the data had saved. A student's mobile change takes effect at login at once (new number signs in, old refused).

**Verification:** 15 live API checks, Edit Teacher and plan change on aividya.si in a browser with no edge failures, test rows restored.

## 2026-11-07 (evening) — PilVidya UAT functions + frontend `f7b769e4`, GitHub `main` `5e87380f`

`main` is one commit past the running image; that commit only adds `NOTIFY pgrst` to a migration already applied.

**Password resets:** `auth.admin.revokeRefreshTokens` does not exist in supabase-js, so all five reset paths changed the password, then threw
and showed "failed", and never ended sessions. New `public.admin_revoke_user_sessions(uuid)` (service role only, in the lockdown file, DB-Scripts
`…__pilvidya_admin_revoke_user_sessions.sql`) via `_shared/revoke-sessions.ts`. After any new function: `NOTIFY pgrst, 'reload schema'`,
otherwise rpc fails with PGRST202 and the UI shows "Unknown error".

**Admin user actions added to `admin-manage-users`:** `list`, `update`, `resetPassword`, `resetUserPassword`, `setUserActive`, `delete`; `create` repaired
(its `profiles` upsert has no matching unique key on UAT; now also saves `opsRole`). Admin mobile and location live in auth `user_metadata`, because
`profiles` has no such columns. Deactivate uses a GoTrue ban plus session revoke; `listSystemUsers` shows banned users as inactive. Delete applies only
to admin or ops accounts and refuses self and the last admin.

**Teacher creation:** `admin-create-teacher` uses the typed password; `temporary_password` is null then. School Setup sends none and still gets a generated one.

**Verification:** 36 live checks with throwaway accounts (removed afterwards), including the key icon on aividya.si; deactivated student blocked at
sign-in and restored; 13 tester + 10 demo logins clean; plan locks hold.

## 2026-11-08 — PilVidya UAT `7ba66d35` (upstream main, 19 commits, no UAT patches)

UAT runs upstream `main` unmodified: all earlier UAT fixes are on `main` and upstream kept them. Upstream restored a valid `index.html`
(has `#root`) and `main.tsx` now throws a clear error if the root is missing. New home page renders on both hosts.

**DB** (DB-Scripts `…__pilvidya_video_verification_live_participants_grants.sql`): grants from drizzle `0005`; its read policies need
`is_school_staff()` (absent), so UAT's scoped policies stay. Book-to-topic library links are now readable by all signed-in users (upstream
says the product owner confirmed this).

**Functions:** `admin-set-teacher-password` resolves the auth user from `teacher_profiles.user_id` (checked: reset works, teacher signs in).

**Verification:** 13 tester + 10 demo logins clean, plan locks hold, Create Teacher school list works, crash list unchanged (12 pages).

## 2026-11-09 — PilVidya UAT `45eb14f1` (upstream `60a6b552`, 19 commits, + 1 UAT build fix, not pushed)

Checkout: `main` with one local commit on top of `origin/main`. Upstream's latest did not build: `StudentCurriculum.tsx` had a stray
`</div>` (from `5ec864ef`), and `buildExamples` in `studentCurriculumLessonPack.ts` returned an object with a missing brace in one
branch and an array in the other (`60a6b552`); the page expects an array, so both branches now return one.
`index.html` was replaced again and is valid (`#root` present).

**SQL skipped:** drizzle `0006_scope_library_admin_tables` and `0007_scope_questions_and_quiz_summaries` both use `is_school_staff()`
(not on UAT). 0007 also limits `question_bank` reads to staff and relies on a "Students can view assigned questions" policy that UAT
does not have; StudentCurriculum and StudentDashboard read `question_bank` directly, so applying it would break student quizzes.
UAT keeps its existing school-scoped rules. Needs `is_school_staff()` and that student policy defined first.

**Upstream bug, not fixed:** on `/student/curriculum` the board picker shows "State Board" for a CBSE student, because the page treats
any `profile.board` value as a state board (`state_board || board`).

**Verification:** 13 tester + 10 demo logins clean; plan locks hold; new home page renders on both hosts; `/student/curriculum` loads with
no errors; crash list unchanged (12 pages).

## 2026-11-09 — PilVidya UAT migration coverage audit

Parsed every upstream migration (`supabase/migrations`, `drizzle/migrations`) and compared it with the UAT schema; then replayed every real
REST 400 from the UAT nginx logs. Kit: `~/pilvidya-checks/migration-audit` (DEV box).

- **Tables/functions:** all present except intentional skips: `class_students`, `module_mappings` (trainer journey, FK tables UAT never
  had), `arm_ai_video_render` / `dispatch_ai_video_render` (need pg_cron/pg_net), `sync_curriculum_topic_subject`, `sync_school_event_times`
  (UAT table shapes differ).
- **Columns:** ~200 columns from hosted-dev repair files (`20260916150000_comprehensive_repair_v2`, `sprint6-9`, `20261031_live_schema_repair`)
  are absent where UAT's tables have their own shape by design (see the 09-19/09-22 notes). None showed up as a runtime failure.
- **Real runtime failures:** `attendance_leave_requests`, `attendance_condonations`, `attendance_shortage_alerts` (+ `attendance_leave_types`)
  do not exist on UAT, and **no SQL in the repo creates them**: Sprint 4 attendance & leave (`63a2cbfa`) shipped frontend only. Admin
  Leave Management and Condonation/Shortage pages show empty/errors until upstream commits the schema.
- **Frontend bugs (not migrations):** library catalogue orders by a nested embed PostgREST v12 cannot parse; library reservations send `""`
  as a uuid; some student/teacher lookups send `"undefined"` as an id.
- **Still skipped:** drizzle 0004–0007 policies need `is_school_staff()`, which exists only on upstream's hosted DB (not in the repo).
  0007 also expects the "Students can view assigned questions" policy from `sql_fix_scripts.sql`. Ask upstream for the function definition
  before applying; guessing it risks hiding global (school_id NULL) questions from teachers.
- **Security spot-check:** none of the 29 vhosts on the UAT box serves `/.env`, `.env.local`, `.env.production` or `.git/config`.

## 2026-11-09 (later) — PilVidya UAT `15d94408`: crash sweep clean (44/44 pages)

Five local commits on the UAT checkout on top of `main` 60a6b552 (not pushed): build fix, missing imports (32 pages), undefined helpers on
reachable pages (Payments now reads real `fee_payments` columns and has a working Mark Paid; Pay Online says payments are not set up),
23 nested `useMemo` calls flattened (deps moved to the outer memo), Institutes/Parents/Classes loaders, two `DialogTrigger`s outside
`Dialog`, Admin Teachers board labels, library catalogue (no nested order, no empty uuid, to-one embeds as objects), Parent Communication
skips school lookups when the parent has no school.

Sweep `~/pilvidya-checks/sweep-routes.cjs` (admin, teacher, student, parent; 44 pages): 0 crashes. Remaining: `/student/simulations/:id/play`
(SimulationPlayer incomplete; backend functions held) and 9 unrouted admin pages.

Upstream asks (attendance schema, `is_school_staff()`, assigned-questions policy): `~/pilvidya-checks/upstream-request-20261109.md`.
The org PAT and the GitHub connector cannot open issues on `eduspeak-india`, so this goes to the team by hand.

**2026-11-09 — pushed:** the five UAT fix commits are on GitHub `main` (`60a6b552` → `15d94408`). UAT checkout is plain `main` again.

## 2026-11-10 — PilVidya UAT `909d5ac5` (upstream `07fefbe5`, 14 commits, + 2 UAT fix commits, not pushed)

**DB** (DB-Scripts `…__pilvidya_scope_analytics_rls_admin_curriculum_storage.sql`): both new upstream migrations applied as shipped.
Analytics (Metabase dashboards, SWOT, score snapshots) now uses upstream's role/school scoped policies; teacher-content storage reads
tightened and admins can upload curriculum originals. The `school-demo` seed scripts were not run (demo data).
**Functions:** `record_simulation_evidence` held (service role, no caller check; anyone could write any student's mastery). Hold list 55.
**Frontend fixes:** upstream's latest used undefined names: Admin Dashboard role-journey cards (`navigate` in `SchoolAnalyticsView`), AI
Coach (`navigate`, `handleSignOut` → `hardLogout`), English Lab (`studentBoard`, `youtubeTopics`, `Card` — render crash), Foreign Languages
(`X`), Student Curriculum (`SUBJECTS`, `getStateBoardLanguage`); AI Coach Back button used `asChild` with two children (render crash).
**Verification:** 46 swept pages, 0 crashes; role-journey Student Portal card navigates; AI Coach back works; 13 tester + 10 demo logins;
plan locks hold.

**2026-11-10 (later):** upstream `a48ef0cd` edited the already-shipped `20261126000000_admin_curriculum_file_storage.sql`, replacing `can_access_sprint_school(tc.school_id)` (missing on their hosted DB) with "school exists". That would let any signed-in user read every school's published teacher-content files. UAT has `can_access_sprint_school()`, so the original, school-scoped version stays applied on UAT; the edit is not applied. Upstream needs to define the function on their side instead.

## 2026-11-11 — PilVidya UAT `fff84b4b` (upstream `42522481`, 29 commits, + 1 UAT fix commit, not pushed)

The UAT checkout is upstream `main` plus one local commit. The previous local commits are kept on branch `uat-local-909d5ac5`. The
fixes that upstream had not already made were carried forward into `fff84b4b`.

**DB: nothing applied.** Upstream's `20261128000000_institute_users_core.sql` is skipped on UAT, for three reasons:
- `institute_users` already exists with the columns the app writes (name, email, contact_no, role text, active). The migration's
  `CREATE TABLE` (no `IF NOT EXISTS`) would fail.
- Its new `institute_users_read` policy is `USING (true)`, which lets any signed-in user read every institute's staff.
- Its `teacher_institute_map` table, `institute_user_role` enum and `teacher_profiles.institute_id → schools` FK are used by no code.
  UAT's `teacher_profiles.institute_id` already points at `institutes`.

**Functions:** no upstream changes. The hold list is unchanged.

**Frontend fixes in `fff84b4b`:**
- `App.tsx` routed `/student/certificates` to `StudentCertificates` without declaring it, which crashed every App render.
- `SimulationPlayer` never called its data hooks. It now uses `useSimulation`, `useStudentAttempts` and `useExcelCalculator`.
- Parent dashboard:
  - restored the `bootstrapError`/`bootstrapAttempt` state
  - `sendingMessage` state
  - a stray `const today` that rendered as JSX text
  - a per-subject goal bar that sat outside its loop
  - `GoalSetter` import
  - `GoalSetter` itself didn't parse
- Missing icons on Student Entry, Student Progress and Foreign Languages.
- Re-applied the AI Coach, English Lab and Curriculum fixes.

The 9 admin pages that are lazily declared but unrouted (Attendance, Fee, HR, Library, Transport, …) still reference loaders upstream
renamed. They are unreachable and were left alone.

**Known upstream gaps (not fixed):**
- Parent "exam results" calls `today_attendance` as a placeholder. The attendance tables are absent, so parents see a "Couldn't load
  exam results" toast.
- Multi-child comparison shows dummy or random scores.

**Verification:**
- 10 demo + 13 tester logins pass.
- Plan locks hold.
- 46-page sweep: 0 crashes, same as baseline.
- Certificates, Progress, AI Coach, English Lab, Curriculum, Foreign Languages (plan-locked) and Parent pages render.

## 2026-11-11 (later) — PilVidya UAT `774951f3` (upstream `fff9f987`, +9 commits, + 2 UAT fix commits, not pushed)

**DB: nothing to apply.** The 9 upstream commits touch only the frontend. There are no new migrations or edge functions.

**Migration audit:**
- Every upstream migration is applied on UAT except the two deliberate skips:
  - `20261128000000_institute_users_core` (see above)
  - the "school exists" edit to `20261126000000_admin_curriculum_file_storage`
- The code (`frontend/src` + `supabase/functions`) calls 79 tables and 10 RPCs that exist neither on UAT nor in **any** migration in the repo. They
  are not missing migrations; upstream never wrote the SQL. Examples:
  - `rate_limit_rules`/`stats`, `service_health_*`, `attendance_*`
  - `llm_configs`, `study_group_*`, `webhook_subscriptions`, `fee_default_predictions`
  - RPCs `check_and_deduct_ai_credits`, `record_audit_log`, `compute_student_risk_score`
- On 11-11, real UAT traffic only hit Rate Limit Config, System Health, the attendance pages and one SWOT call. SWOT calls
  `.from("subscription_access_snapshot")`, which is an RPC, not a table. These pages load empty and don't crash.
- Re-check with: grep `.from()`/`.rpc()` names at HEAD, then check them against `pg_class`/`pg_proc`.

**Frontend fixes in `774951f3`:**
- Admin Dashboard loader used an undefined `activeSubs`. It threw after loading subscriptions, so board, question and system-health
  stats didn't load.
- Students/Teachers bulk plan toast used an undefined `ids`.
- Teachers `Select` import was missing (render crash).
- System Health `CardDescription` import was missing (render crash).
- `StudentCertificates` was declared twice: upstream added it too.
- `8fac71b0` = the earlier `fff84b4b` fixes, rebased onto `fff9f987`.
**Verification:**
- 10 demo + 13 tester logins pass.
- Plan locks hold.
- Sweep: 44/46 pages ok. The 2 "not found" are student simulations, which upstream hasn't routed.
- Admin Dashboard, Students, Teachers, System Health and Video Approval render.

## 2026-11-11 (evening) — PilVidya UAT `103f567e` (upstream `0f75cbed` board normalization, + 4 UAT fix commits, not pushed)

**DB:** nothing to apply. The upstream commit is frontend only, with no migrations or edge functions.

**Frontend fixes:**
- `0f75cbed` imported `SUBJECTS`/`CLASSES` from `lib/curriculum`, which doesn't export them, so the build failed. They now come from
  `lib/constants`.
- It also wrote `[...new Set(xs.map(normalizeBoard))).filter(Boolean)]`, calling `.filter` on a `Set`. That crashed the whole Admin
  Dashboard and Target vs Achievement. Moved the paren.
- The tsc/esbuild scans don't catch this kind of runtime error. The admin login check (`logins.cjs`) caught it: the admin page had
  only about 120 characters of text.
**Verification:** 10 demo + 13 tester logins pass. Plan locks hold. Sweep: 44/46 pages ok; the 2 not-found are student simulations, which upstream hasn't routed. Admin Dashboard renders.

## 2026-11-11 (night) — global curriculum topics imported on UAT; topic-insert trigger fixed

- **Trigger fix (applied to `eduspeak_uat`):** `trg_emit_curriculum_video_refresh` is shared by `curriculum_topics` and `curriculum_content` but read `NEW.language`, which only `curriculum_content` has, so **every insert into `curriculum_topics` failed** (`record "new" has no field "language"`) — including teachers adding topics in Curriculum Mapping. It now reads the row as JSON (missing column → `'English'`). Upstream: `supabase/migrations/20261116091000_fix_curriculum_video_refresh_language.sql` on branch `feat/chat-simulations` (not yet on `main`).
- **Topic import:** 1,200 global rows (`is_global = true`) from the 13-board master catalogue: 400 each for `cbse`, `icse`, `state` (all 10 state boards share one identical list and aividya has a single `state` board); NIOS skipped (no aividya board). Subjects use the app's ids (`SOCIAL_SCIENCE` → `social`, others lowercased), classes 6–12, `sort_order` = chapter number. Insert-only, `ON CONFLICT ... DO NOTHING`; the 4 existing rows untouched.
- The video-refresh trigger was disabled **only inside the import transaction**: each topic insert queues a `curriculum.video_refresh` event whose consumer (`curriculum-videos`, deployed) runs a YouTube search, and 1,200 of them would exhaust the UAT YouTube quota (~99/day). No events were queued; the trigger is enabled again and a probe insert queues normally. Fetching videos for these topics is a separate decision.
- **Known quality issue:** class tags in the catalogue are wrong in places (e.g. CBSE Class 9 chapters "Matter in Our Surroundings", "Atoms and Molecules" are tagged Class 7). Treat as placeholder until reviewed.
- Files and rollback: `~/pilvidya-data-import/curriculum-topics-20261111/` on the DEV box (`apply.sql`, `insert_global_topics.sql`, `README.md`). Undo: `DELETE FROM public.curriculum_topics WHERE is_global AND created_at = '2026-11-11 17:17:33.04399+00';`

## 2026-11-11 (late night) — PilVidya UAT `eb9efe5c`: chat simulations (Phase 0 + 1) + simulation integrity fixes

**The UAT checkout is now on branch `feat/chat-simulations` (`eb9efe5c`), not `main`.** The branch holds `main` plus the simulation work; the next upstream `main` round must merge, not fast-forward, until the branch lands on `main`.

**DB (`eduspeak_uat`, each file applied with `psql -1`, in this order):**
1. `20261115100000_simulation_integrity_fixes.sql`: students read the sanitized `public.student_simulations` view (no answer key). Only the grading service writes scores. Review submit and decide go through RPCs.
2. `uat_reconcile_simulations_read.sql`, UAT only. UAT uses the reconciled `simulations_uat_*` policy names, so upstream's DROP misses them. This step recreates `simulations_uat_read` without the student branch, which had exposed answer keys to students.
3. `20261116090000_chat_simulations_foundation.sql` creates:
   - **Tables:** `sim_packs`, `sim_pack_versions` (frozen when published), `sim_pack_schools`, `sim_assignments`, `sim_attempts`, `sim_events`, `sim_score_reviews`, `sim_skill_profile`.
   - **Helpers:** the `sim_*` helpers.
   - **RPCs:** `publish_sim_pack`, `set_sim_pack_schools`, `retire_sim_pack`.
   - **Guard triggers:** on packs, versions, assignments, and the consent check on attempts.
   - **View:** `student_sim_assignments`, sanitized.
4. `20261116091000_fix_curriculum_video_refresh_language.sql`: the topic-insert trigger fix from the previous section.

All four are in DB-Scripts under `EduSpeak Postgres Migration/20261111T17470{2..5}Z__pilvidya_*`, with PROD pending.

**Grants trap:** `03_grants` re-grants EXECUTE on **all** functions to anon and authenticated. The simulation privileges (41 REVOKE/GRANT statements, plus SELECT-only on `student_sim_assignments`) are appended to `newmigs/20261101T141914Z/uat/lockdown.uat.sql`, so the usual 03 → 05 → 06 → 07 → lockdown order re-asserts them. Do not drop that block.

**Rules of the module:**
- **Scope:** chat only, organised by Board → Class → Subject → Topic; the language is regional where the topic allows it. Archetypes are `role_play` and `case_discussion`.
- **Authoring:** an admin or teacher generates a draft. The author edits it and signs the content-safety checklist; an admin signs for admin-created packs, the teacher for their own.
- **Publishing:** the author publishes to schools. Admins can choose any schools (Select all / Deselect all); teachers only their mapped schools.
- **Assignment:** students see a pack **only when a teacher assigns it**. Known limit: a teacher who belongs to several schools can assign only in their primary school.
- **Consent:** students need `ai_data_processing` consent. Without it, `sim-attempt start` refuses.
- **Scoring:** the AI judge scores each rubric criterion against quoted student lines; a criterion without evidence scores low. AI scores count at **0.6×** in SWOT until a teacher verifies them. A teacher can verify, override (with a reason) or answer a student dispute.

**Edge functions (deployed):**
- `sim-generate`.
- `sim-attempt` (start / preview / get / turn / submit).
- `sim-teacher` (verify / override / resolve).

These call central LiteLLM only: `pl/sim-persona`, `pl/sim-judge`, `pl/sim-generate`, with key alias `aividya-app`. The edge env is `SIM_LLM_GATEWAY_URL=https://uat.pluginlive.com/ai-gateway/v1` plus `SIM_LLM_GATEWAY_KEY`. A missing value makes the call fail explicitly; there is no direct-provider fallback. After changing the env, run `docker compose up -d --force-recreate functions`.

The old `generate-simulation`, `grade-simulation-attempt` and `record_simulation_evidence` stay in `functions.hold`.

**Frontend routes:**
- `/student/simulations` (subscription-guarded).
- `/admin/simulations`.
- The teacher portal's Simulations tab (`/teacher/simulations`). The old sim-review and sim-analytics nav items were removed.

**Verification:**
- **Live E2E** (`~/pilvidya-checks/chatsim-e2e/e2e.mjs`), all steps passed:
  - Admin generate took about 30 s (`topic_only` source).
  - Publish, then assign to student9 only. Student9's view had no hidden fields.
  - Timings: start 0.2 s, each turn about 1.6 s, submit 5.6 s.
  - The deliberately weak answers scored 18 (evidence-gated).
  - Teacher verify updated the skill profile.
- **Route sweep:** 48 routes, 0 crashes. `/my-simulations` "not found" was already there before this deploy.

**Test data on UAT:**
- An `ai_data_processing` consent row for student9 (`028807d0…`).
- The E2E pack.
- The aborted first run's assignment was withdrawn and its pack retired (`cleanup_run1.sql`).

Files: `~/pilvidya-data-import/newmigs/20261111T174702Z-chat-simulations/` on the DEV box.

**Known gaps:**
- There is no automatic fact-citation check yet.
- The catalogue's class tags are wrong in places.
- `ai-consent-gate` and `ai-swot-report`, both held, read consent columns that do not exist.

## 2026-11-12 — PilVidya UAT `6f15d049`: full-journey QA fixes (frontend only, no DB changes)

QA of the admin, teacher, student and parent journeys on `eb9efe5c` found the following; all fixed on `feat/chat-simulations` and deployed:
- **Service worker cached API data.** `public/sw.js` served every GET whose URL did not contain `supabase` cache-first, with no expiry. On the self-hosted stack the API is `/sb/...`, so PostgREST reads were cached forever: lists went stale (an admin's freshly generated simulation did not appear), and because the cache is keyed by URL only, the next user on the same device could be served the previous user's rows. `index.html` was cache-first too, so users could stay on an old build after a deploy. The worker now caches only same-origin static files (`/assets/`, images, fonts), loads pages network-first (cached shell only offline), and uses `static-v2`/`images-v2` cache names so activation deletes the old caches (`skipWaiting` + `clients.claim`). A regression test in `sprint10-12-surface.regression.test.ts` fails if API URLs are intercepted again. **Browser tests before this deploy must block service workers** or they see stale data.
- **Teacher "My Lessons" crash** (React #31): `TeacherContentUploadPanel` and `PaperBuilderPanel` rendered `SUBJECTS` entries as text after upstream `263be25c` made them objects. They now show and store `subject.name`.
- `SimulationPlayer` hook dependency arrays read `node`/`isLastNode` before declaration (TDZ; latent because `useHotkeys` is a stub). Removed.
- Chat simulations assign dialog explains its empty student list. A teacher sees only students they teach (`is_teacher_for_student`: `teacher_student_profiles`, class teacher of the student's class, or principal/HOD of the school); whole-class assignment still works. UAT fixture: the 20261019 test teacher is class teacher of Test School A class 9A.

**Verification on UAT:** chat simulations through the real screens with the service worker on, 14/14:
1. Admin generates a draft (about 25 s), publishes it to one school.
2. The teacher sees and previews it, then assigns it to one student.
3. The student plays and submits; scoring is evidence-gated (on-topic answers 65–94, off-topic 0).
4. The teacher verifies; the student sees the best score.

API checks, 21/21:
- A student without consent is refused.
- School isolation holds for students, teachers and overrides.
- Dispute accept with a new score, and teacher override, both work.
- A Hindi case discussion generates.
- A teacher cannot create a platform pack.

Logins 10/10. The teacher sidebar and tab crawl is clean.

The November 12 audit recorded 17 missing tables or RPCs used by the frontend. Later UAT releases addressed individual entries.
- `goal_target`: student target scores (11-10) are silently not saved.
- `teacher_coach_questions` was added to UAT on December 27 in build `8218db4a`. The Coach saves each teacher's private question history.
- `service_health_checks` / `service_health_stats`.
- `student_messages`, `daily_quests`, `live_class_chat`.
- The attendance tables.
- `student_has_curricula_list`.

**Also open:** principals see the "AI Configuration" menu, but `llm-config` allows only admins and teachers, so it returns 403.

QA scripts are on the DEV box in `~/pilvidya-checks`:
- `journeys.cjs`: every sidebar item and tab, per role.
- `chatsim-ui.cjs`: the browser journey. `SW=allow` turns the service worker on.
- `chatsim-e2e/extra.mjs` and `cleanup.mjs`.

## 2026-11-12 — PilVidya UAT `6ef7968d`: shared app shell, Back/Home/Logout, dashboard counts, RBAC, admin "View as"

**Navigation and layout (frontend):**
- **Shared layout everywhere:** 23 learning routes, wrapped in `SubscriptionGuarded` (AI Coach, Tutor, Practice, Lessons, Mock Tests, labs, Curriculum, Simulations, NovaCampus/NovaWorld), now render inside `AppLayout`.
  - Before, they had no menu and a floating logo overlapped page content.
  - Three play routes stay full-screen through `ImmersiveGuarded`: competition play, FL assessment, and the legacy simulation player.
- **Top bar on every screen:** Back, Home and Logout.
  - Logout is `hardLogout()` for every role, in both sidebars. Before, students kept their Supabase token and parents landed on `/admin/login`.
  - Sidebar "Home" goes to the role's own home, not the public landing page.
  - Teachers now land on their Dashboard tab instead of the Question Bank.
- **Crashes fixed:**
  - Teacher Profile, Teacher Dashboard and School LLM Config: `Button asChild` with two children.
  - Teacher Dashboard: selected the non-existent `teacher_profiles.class_level`, which showed a false "not assigned to a school".
  - `/analytics`: always "Failed to load"; it unpacked `invokeEdge`'s return value as `{data, error}`. PronunciationScore and FunctionCapacityDashboard had the same bug.
- **Dashboard counts:**
  - "Schools" means registered schools from the `schools` table on every dashboard (Overview had 12, School Analytics 13, Admin 360 4).
  - Plan distribution counts one plan per teacher, including `advanced`.
  - Garbled text (₹, —, emoji) repaired.
  - Student 360 shows "—" instead of 0% when nothing is recorded.
  - Admin 360 labels its mastery figure as all learners.
  - **Still open, data:** 43 of 58 UAT students are not linked to a registered school; "CBSC" appears as a board; duplicate demo school names.

**Access control (RBAC):**
- `StaffRoute` guards `/teacher` and `/teacher/*`; `StudentPathGuard` guards `/student/*` on learning routes. Other roles are sent to their own home.
- The Auth page no longer calls `signOut()` for a signed-in user of another role. A student who followed a teacher link used to be left half-signed-out, with every query failing "permission denied".
- **`_shared/staff-guard.ts` `requireStaff` accepts `user_roles` teacher, principal and hod.** Before, only teacher was accepted, so principals got "staff access required" across the Teacher Portal.
  - `trainer` is not an `app_role` value. Putting it in the `.in()` filter failed the whole query and briefly refused all staff on 2026-11-12.
- Principals and HODs no longer see AI Configuration or Subscription; `llm-config` and `admin-set-secret` refuse them.
- SIS/ERP Integrations checked admin rights through a localStorage key that admin login never sets; it now uses `useAuth`.

**Admin "View as" (read-only impersonation):** `/admin/view-as` (menu: Role Journeys → View as user).
- **What it does:** a platform admin searches for a student, a staff member (teacher, principal or counselor) or a parent, and opens the app as them for up to 30 minutes. The admin's own browser session is parked in a localStorage snapshot under `aividya_view_as` and restored on Exit. A banner with a countdown shows on every screen.
- **Identity:** the `admin-view-as` function issues it.
  - **Students and staff:** a 30-minute HS256 JWT for the target's auth user, carrying `impersonated_by` and `view_as_session_id`. GoTrue accepts it (it has no `session_id`).
  - **Students and parents:** a `va_<48 hex>` token, stored only as a SHA-256 hash in `admin_view_as_sessions`. `student_verify_device_session` and the parent session checks accept it while the session is open; `_shared/parent-auth.ts` provides `parentSessionMatches` and `parentIdForViewAsToken`.
  - **Refused:** admin targets, users who have never signed in, and starting a preview from inside a preview.
- **Read-only, enforced on the server:**
  1. **API:** PostgREST `PGRST_DB_PRE_REQUEST=public.pilvidya_pre_request` sets `transaction_read_only` for any JWT with `impersonated_by`, so writes fail with "cannot execute … in a read-only transaction".
  2. **Storage:** a `storage.objects` trigger refuses writes under such a JWT.
  3. **Functions:** `_shared/view-as-guard.ts`, called by the UAT-local router `~/eduspeak-sb/functions/main/index.ts`, allows only read functions and read actions (`list*`, `get*`, `bootstrap`, `portal_*`, …). It replies HTTP 200 with `ok:false` and "Read-only preview…", the same convention as `fail()`.
- **Audit:** every session is a row in `admin_view_as_sessions` and in `admin_audit_log` (`view_as_start`). The page lists recent previews.
- **Verification on UAT:**
  - Browser journey 23/23: student, teacher and parent each get their own menus and data; a write attempt is refused; Exit restores the admin.
  - API suite 26/26 (`~/pilvidya-checks/chatsim-e2e/viewas-api.mjs`).
  - Guard unit tests 3/3.

**UAT infrastructure changes (backups next to each file):**
- `~/eduspeak-sb/docker-compose.yml`: rest service gets `PGRST_DB_PRE_REQUEST: public.pilvidya_pre_request`.
- `~/eduspeak-sb/functions-secrets.env`: `JWT_SECRET`, copied from `.env`, so `admin-view-as` can sign preview tokens.
- `~/eduspeak-sb/functions/main/index.ts` (UAT-local; `deploy-frontend.sh` excludes `main/`): imports and calls `viewAsGate`.
- `~/eduspeak-sb/gateway.conf`, `/functions/v1/` location: `proxy_http_version 1.1` and `Connection ""`.
  - Small gzip function replies are sent chunked, and nginx's HTTP/1.0 upstream default could not delimit them; they hung until `proxy_read_timeout`.
  - This affected any short `ok({})` reply requested with `Accept-Encoding`, i.e. every browser.
- **Gotcha:** `docker compose up -d --force-recreate rest functions` gives the containers new IPs. The gateway keeps proxying to the old ones (502) until `docker compose exec -T gateway nginx -s reload`. This caused a roughly 3-minute API outage on 2026-11-12. `docker compose restart` keeps the IP.
- **Lockdown:** `lockdown.uat.sql` now also revokes `view_as_token_valid` from authenticated and limits `admin_view_as_sessions` to SELECT. DB-Scripts commit `0b3546b`.

**Regression after deploy:**
- Logins 10/10; route sweep 47/48 (`/my-simulations` already missing).
- Every menu, every role: Home and Logout present, no crash, no sideways scroll.
- Chat simulations: browser 14/14 with the service worker on, API 21/21.
- RBAC matrix as intended.
- New QA scripts in `~/pilvidya-checks`: `ui-audit.cjs`, `rbac-switch.cjs`, `dash-capture.cjs` (`LOCAL=1` serves local Vite code under the UAT origin) and `viewas-ui.cjs`.

## 2026-11-12 (later) — PilVidya UAT `cfd13575`: data cleanup, BI wiring, curriculum-only student AI Coach

**Data cleanup (UAT data, product-owner request; DB-Scripts `a6ccfaa`):**
- **Demo school:** "Pilvidya Demo School" is now a registered school (`schools`, code `PILVIDYA-DEMO`, with its seeded main branch). All 43 students that had no `school_id` are linked to it, and their `school_name` is set to match.
  - Every dashboard now shows 5 schools.
  - Pilvidya Demo School tops School Analytics with 43 students.
- **Rename:** the other spelling, "PilVidya Demo School" (one teacher), is now "Aividya Demo school".
- **Boards:** CBSE was stored as `CBSE`, `cbse` and `cbsc`; it is now one value, `cbse`, on student and teacher profiles. "Teachers by Board" shows CBSE 24 and STATE 2.
  - Other boards still have case variants (ICSE/icse, state/State Board). The app's `normalizeBoard` already folds them for display and queries.
- **Backups and rollback:** touched rows are in `qa_backup.cleanup_20261112_students` and `qa_backup.cleanup_20261112_teachers`; the rollback is in the script.
- **Gotcha:** `student_profiles.user_id_fkey` is NOT VALID and an orphan test row exists, so Postgres re-checks the foreign key for any row updated twice in one transaction. Update each row once.

**BI dashboard `/analytics` (migration `20261117100000_analytics_rollups.sql`, DB-Scripts `08620af`):**
- **New function:** `refresh_analytics_rollups(from, to)` rebuilds the four rollup tables from real records:
  - `app_usage_events` → `user_engagement_metrics`, which now has `event_count`;
  - `llm_provider_attempts` → `provider_performance_metrics`;
  - `ai_video_assets` → `video_analytics` and `content_quality_trends`.
- **`analytics-dashboard`:**
  - refreshes the requested range before reading;
  - is admin-only;
  - returns usage aggregated per screen and role (events, users) and per provider and feature;
  - fixes `total_videos` → `total_videos_submitted`.
- **Page:** shows Events and Users per screen and the provider name (it read the non-existent `p.provider`).
- **Video panels stay 0** until AI lesson videos are generated (`ai_video_assets` is empty on UAT).
- **After applying a migration that adds functions, run `NOTIFY pgrst, 'reload schema';`**, otherwise PostgREST answers "Could not find the function … in the schema cache".

**AI Coach for students (curriculum only):**
- **Page:** a student gets board and class from their profile (locked) and picks subject and topic from `curriculum_topics` (global plus their school's).
  - No free-text topic, no extra instruction, no General mode; the title is "AI Coach".
  - Staff keep the full "AI Coach – Content Creation".
- **Server, `ai-coach-generate` subject/topic/general path:** this path previously had no caller check at all.
  - **Staff:** unchanged.
  - **Students:** must send their session (`student_profile_id` + `session_token`) and a `curriculum_topic_id` or `subject_id` that exists for their board, class and school. Board, class, subject and topic come from the database and instructions are dropped.
  - **Anyone else:** refused.
  - Refusals are HTTP 200 with `{error}`, so the page can show them.

The November audit listed 18 tables and one function that the frontend referenced without a matching migration. The table includes subsequent UAT fixes.

| Table | Screen | Purpose | Suggested action |
|---|---|---|---|
| `goal_target` | Student Dashboard | Per-subject target score set by the student (since 11-10) | Create table (student-owned RLS) |
| `student_messages` | Student → Messages | Inbox of messages to the student | Create, or read existing `parent_messages`/`counselor_messages` |
| `live_class_chat` | Live classes (teacher + student) | Chat during a live class | Create (with Realtime off on UAT, poll) |
| `teacher_coach_questions` | Teacher → Ask AI Coach | A teacher's saved questions and answers | Applied to `eduspeak_uat` on 2026-12-27. Teachers can reopen or delete their own entries. [Migration and environment status](https://github.com/PluginLive-Technologies/DB-Scripts/commit/780e89ffd43836ab1b5dd4a76e2a81b688be99e5) |
| `daily_quests` | Student Curriculum | Records a completed daily quest | Repoint to existing `nova_quests` / `nova_quest_progress` |
| `attendance_leave_types`, `attendance_leave_requests`, `attendance_condonations`, `attendance_shortage_alerts` | Admin Leave Management, Condonation & Shortage | Student leave and attendance-condonation workflow | Create (already requested upstream 11-09) |
| `service_health_checks`, `service_health_stats` | Admin System Health | Service status list and stats | Repoint to existing `platform_health_checks`, `provider_health_checks`, `system_health_metrics` |
| `production_readiness_checks`, `production_readiness_metrics` | Admin Production Readiness | Go-live checklist | Repoint to existing `production_readiness_checklist` |
| `rate_limit_rules`, `rate_limit_stats` | Admin Rate-limit Config | Configure limits, top consumers | Repoint to existing `rate_limit_buckets`, or create |
| `certificate_certifications` | Admin Certificate Generate (no route) | Issued certificates list | Repoint to `curriculum_certifications` |
| `subscription_access_snapshot` | SWOT Analytics | Exists as a **function**; the page queries it as a table | Call it with `rpc()` |
| `hallucination_metrics` | none (only in commented-out code) | — | Remove the reference |
| RPC `student_has_curricula_list` | Student Learn page | List curricula available to the student | Create, or use the existing curriculum queries |

## 2026-11-12 (evening) — PilVidya UAT `cfd12102`: quick fixes for missing tables, student targets, Robo Teacher
- **New tables:**
  - `goal_target`: per-subject target %. The dashboard used to write every subject onto one row (`subject_id null`) and never loaded targets back.
  - `daily_quests`: lesson XP, server-credited, once per lesson per day.
- **Admin screens:**
  - **System Health and Production Readiness:** now read the live `health-check` plus `production_readiness_checklist`.
  - **Rate Limits:** now read-only. It shows the limits enforced in code and the live `rate_limit_buckets` counters; its fetch also re-ran on every render.
  - **SWOT:** reads `rpt_subscription_status`.
- **Robo Teacher:** see `Infrastructure/pilvidya-robo-teacher.md`.
- **LiteLLM UAT:** `pl/robo-teacher` and `pl/robo-quiz` added to the policy (backup `policy-backups/tasks-20261112T072144Z.json`) and to the `aividya-app` key.

## 2026-11-12 (night) — PilVidya UAT `4d78037f`: Robo Teacher step 2
- Migration `20261117130000_robo_teacher_assignments.sql` (DB-Scripts `cb3b13a`): `robo_assignments`, `robo_sessions.assignment_id`, `robo_class_summaries` recreated, `robo_class_events` view. PROD pending.
- New edge function `robo-speech` (ElevenLabs Scribe; no new secret). Details in `Infrastructure/pilvidya-robo-teacher.md`.

## 2026-11-12 (night) — PilVidya UAT `dc1a74b9`: school-level plans
- Migration `20261117140000_school_plans.sql` (DB-Scripts `9f280f4`): `school_subscriptions`, `my_plan()`, `student_menu_enabled()`,
  Robo/Simulations menu keys, nested tiers, per-student prices; dropped two teacher-writable policies on plan tables. PROD pending.
- `teacher_subscriptions` / `plan_override` no longer read. Details: `Infrastructure/pilvidya-school-plans.md`.

## 2026-11-15 — PilVidya UAT student Today summary (`104a20c9`)

- Applied `20261115T125311Z__pilvidya_student_today_learning_summary.sql` from DB-Scripts commit `19dfd1f` to `eduspeak_uat`.
- The migration adds `topic_lesson_cache`, the scoped `student_learning_summary(uuid)` RPC, `student_question_history.created_at`, the recent-activity index, and student-scoped question-history policies. It is additive and idempotent; PROD remains pending and aividya DEV remains the hosted Supabase environment.
- The first browser check after DDL returned RPC 404 because PostgREST had not refreshed its schema cache. `NOTIFY pgrst, 'reload schema'` fixed it; the authenticated student `9820065335` then received RPC HTTP 200, rendered `/student`, and produced no page errors or failed requests.
- Rule: after a UAT migration that adds or replaces a function, run `NOTIFY pgrst, 'reload schema';` (or restart only the REST container if the notification is unavailable) before UI verification.

## 2026-12-04 — Aividya UAT `f93e60fe`: load audit, FK indexes, hidden-tab polling

**Load audit (17:45 UTC).** No runaway loop. `eduspeak_uat` holds ~12 connections (PostgREST pool 9, GoTrue 2,
storage 1) of the shared cluster's 100; ~2 transactions/s; Aividya containers <1% CPU; ~1,000 requests/hour.
The top `/sb/functions/v1/journey-gate` caller in the shared nginx log is the **Banking JR-POC n8n** (2/min), not Aividya.

**Indexes.** Repo migration `20261205070000_fk_indexes_hot_tables.sql` (DB-Scripts
`EduSpeak Postgres Migration/20261204T175706Z__aividya_fk_indexes_hot_tables.sql`) indexes 21 FK columns on tables with
>=100 rows (`question_bank.school_id/curriculum_topic_id`, `curriculum_topics.textbook_id/regular_source_version_id`,
`robo_sessions`, `student_progress`, `student_curriculum_progress`, …). Applied UAT; FK columns without an index on
tables >=100 rows: 21 → 0. ~320 FKs on tiny tables remain unindexed on purpose.

**Polling.** Network pollers skip their tick while `document.hidden`: student live-poll card (10 s), teacher live-poll
panel and QR hand-off (3 s), student device-session heartbeat (30 s, re-checked on `visibilitychange`), admin Live
Platform Monitor and Observability (30 s). Test: `frontend/src/test/hiddenTabPolling.regression.test.tsx`.

**Background jobs are NOT running on UAT (open decision).** The compose `scheduler` service calls
`admin-cron-jobs?action=tick`, which upstream `7530f32f` replaced with event-driven `app_events` +
`app-event-dispatcher` (`action=dispatch`, 50 events/call). Nothing calls the dispatcher, so **25,304 events are
pending since 2026-10-26** — 23,871 `curriculum.video_refresh` (one per inserted curriculum topic, ~4k/day during
curriculum builds; each = a YouTube search), 1,428 `alert.scan`, 1 each of outbox/subscription sweep/wellbeing/
retention/translation. The scheduler container is left **removed**: pointing it at `dispatch` as-is would burn the
YouTube quota on the backlog. Before enabling: mark stale `curriculum.video_refresh`/`alert.scan` events processed
(or dedupe), then schedule `action=dispatch`.
