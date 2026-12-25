# lmsv2-node — LMS v2 backend without Supabase (DEV + UAT since 2026-12-21, PROD on the v2 cluster since 2026-12-22)

`lmsv2-node` (repo `PluginLive-Technologies/lmsv2-node`, Fastify 5 + Prisma 6.19, CommonJS) replaces the self-hosted
Supabase services LMS v2 used (PostgREST, GoTrue, Storage, Deno edge functions, Realtime). The database is unchanged:
plain PostgreSQL 16 + pgvector. **Since the 2026-12-24 DB merge the LMS schemas (`public`, `auth`, `storage`, `course`,
`private`, `load_stg`) live inside the PluginLive DB on DEV (`dev_pluginlive`) and UAT (`uat_pluginlive`)**; `lmsv2_dev` /
`lmsv2_uat` in `lmsv2-sb-db` are read-only rollback copies (see `lmsv2-db-merge.md`). PROD still uses `lmsv2_prod`. PRD:
https://bmv2bqg5gpcd.compat.objectstorage.ap-mumbai-1.oraclecloud.com/pl-uat-public-docs/prds/PRD-lmsv2-supabase-exit.html .
Per-function status: `MIGRATION_STATUS.md` in the repo.

## Where it runs

| Env | Branch | Service | Env file | Deploy |
|---|---|---|---|---|
| DEV | `Development` | systemd `lmsv2-node`, 127.0.0.1:8241 | `~/releases/lmsv2-node/.env.dev` | `~/api/lmsv2-node/scripts/deploy-dev.sh` |
| UAT | `UAT` (126eca1 = Development 2026-12-24; + 77ac2c6 course-builder chat fix 2026-12-25) | systemd `lmsv2-node`, 127.0.0.1:8241, MemoryMax 1G | `~/releases/lmsv2-node/.env.uat` (`DATABASE_URL` = `lmsv2_app@uat_pluginlive`, `PL_DATABASE_URL` = read-only `lmsv2_pl_reader`, `COURSE_BUILDER_KEY`) | `~/api/lmsv2-node/scripts/deploy-uat.sh` (npm ci through `uat-build-slot`, Node 20) |
| PROD | branch `release-prod-20261225` (`e1b7f9d`: Course Builder, scoring P1–2, PL links/name sync) | v2 cluster `pl-api/lmsv2-node` (1 replica, image `pl-lmsv2-node:release-prod-20261225-e1b7f9d4`; DB `prod_pluginlive` since 2026-12-25) | Vault `pl-v2-svc-lmsv2-node` | `pl-oci-v2-infra` `deploy/values/lmsv2-node.yaml` + helm (`deploy/lmsv2/README.md`) |

Deploy = `git archive` of the checked-out commit into `~/releases/lmsv2-node/<ENV>-<sha>-<ts>`, `npm ci`, `prisma generate`,
symlink `current`, restart, health check. Rollback: point `current` at the previous dir and restart.

UAT release 2026-12-24 also brought: scoring Phase 1+2 (`assessment_attempts.passed` trigger; frontend flag
`VITE_AI_PRACTICE_SESSION_PERSISTENCE_ENABLED=true`), quiz pre-generation worker, gateway speech/video relay, Need Help
`solution_steps` (42 sim pack versions backfilled), Course Builder (`lmsv2-course-builder.md`). Frontend lmsv2 UAT = c1ba3c729
(merge of Development). `~/lmsv2-sb/deploy.sh` on UAT now migrates into `uat_pluginlive` (URL file
`~/.config/lmsv2/uat-pl-admin-url`) and runs `sql/90_pl_public_revoke.sql` after the grant files.

## What it serves (browser paths unchanged)

| Path (admin.<env>/lms and student.<env>/lms/candidate) | Served by |
|---|---|
| `/lms/api/q/<area>.<op>` | 1,329 data operations replacing every browser `supabase.from()/rpc()`; run as the caller under RLS (`set_config('request.jwt.claims')` + role `authenticated`) and return PostgREST-identical JSON |
| `/lms/sb/functions/v1/<name>` | all 118 edge functions ported to Node (`app/functions/*`); `stt-stream` is a WebSocket |
| `/lms/sb/auth/v1/*` | GoTrue v2.158-compatible sign-in on the same `auth.*` tables (password, refresh, verify, OTP, Google OAuth, `/recover` via the mail relay, admin API) — sessions valid in both directions |
| `/lms/api/files/*` | pre-signed OCI upload/download/remove (same keys `lmsv2/<bucket>/<name>/<version>`, `storage.objects` RLS decides access); `/files/public/<bucket>/<path>` |
| `/lms/sb/storage/v1/object/{public,sign}/…` | old Supabase Storage links stored in data keep working (signed token = HS256 JWT, same secret) |
| `/lms/api/events/*` | live updates: ticket + SSE stream + broadcast; pg_notify triggers (`lmsv2_events_notify`) on the 18 realtime tables, each change re-read with the subscriber's RLS |
| `/lms/sb/rest/`, `/lms/sb/storage/` (other), `/lms/sb/graphql/`, `/lms/sb/realtime/` | **410** — browsers can no longer reach the database directly |

nginx: `snippets/lmsv2-node-routes.conf` (+ `lmsv2-node-proxy.conf`, generated `lmsv2-node-functions.conf` via
`scripts/nginx-functions.sh [--all|--none|names]`), included at the top of `lmsv2-lms-admin.conf` / `lmsv2-lms-candidate.conf`.

## PROD (v2 cluster, cutover 2026-12-22 21:23–21:30 IST)

| Part | Where |
|---|---|
| Static app + routing | `pl-web/lmsv2-web` (nginx, image `pl-lmsv2-web:prod-<lmsv2 sha>` built by `deploy/lmsv2/build-web.sh prod`; first live `prod-8490f235b` = origin/UAT, no scoring). Live ingresses `pl-web/lmsv2-admin-live` / `lmsv2-student-live` (`/lms` on admin./student.pluginlive.com) point at Service `lmsv2-web`. nginx proxies `/lms/api`, `/lms/sb/{auth,functions,storage public/sign}` to `lmsv2-node.pl-api`, `/lms/metabase/` embed paths (GET only) to `lmsv2-metabase.pl-api`; `/lms/sb/rest` etc. 410. |
| API | `pl-api/lmsv2-node`, quiz pre-generation worker on (single replica on purpose) |
| Certificates | `pl-api/lmsv2-cert` (`pl-lmsv2-cert-renderer`) |
| Metabase (daily embed use) | `pl-api/lmsv2-metabase` (`pl-metabase:v0.64.3.4`), app DB `lmsv2_metabase`, datasource id 2 -> `lmsv2_prod` as `lmsv2_metabase_ro` |
| Database | `lmsv2_prod` on managed `pl-v2-pg16` (own database, NOT `prod_pluginlive`). Owner `lmsv2_owner` (NOLOGIN, BYPASSRLS); service login `lmsv2_app` (conn limit 40); roles bootstrap = DB-Scripts `20261222T153811Z__lmsv2_prod_managed_pg_roles_and_databases.sql`. Backups = OCI managed PG backups. |
| Redis / mail / AI | Redis `10.40.0.64` DB 5; mail via `mail-server.pl-api`; LLM via gateway key `lmsv2-node-prod` (7 `pl/*` tasks); AI engine `fast-api.pl-ai`. `PROVIDERS_VIA_GATEWAY=false` (provider relays still direct). |

The old `Pl-Prod-Banking` VM stack `/opt/lmsv2-sb`: functions/rest/auth/storage/realtime/metabase **stopped, not removed**
(gateway, db, cert-renderer still running), backup cron commented out — kept for rollback until ~2027-01-05 (P6).
Rollback: patch both live ingresses back to Service `lmsv2-vm`, `docker compose start` on the VM; anything written in the
cluster since the cutover must be copied back. The `mcp` function was retired (0 calls in 30 days).
PROD gotcha: the managed PG presents an OCI CA, so pg's `sslmode=require` (= verify-full in node-postgres) failed LISTEN;
`app/events/hub.js` adds `uselibpqcompat=true` (ponytail; upgrade = bundle OCI CA + verify-full).

## Frontend

`lmsv2` `src/integrations/supabase/client.ts` keeps the `supabase` export name but is an lmsv2-node client (`src/lib/lmsApi/*`:
`lmsAuth` with the same `sb-lmsv2-auth-token` session key/format, `lmsFunctions`, `lmsStorage`, `lmsRealtime`, `callOp`).
`supabase.from()/rpc()` throw ("Direct database access was removed"). The browser bundle contains no supabase-js. New code
must add an op in `lmsv2-node/app/modules/<area>/` and call `callOp('<area>.<op>', args)`. Check for regressions with
`node ~/api/lmsv2-node/scripts/find-unwrapped.cjs <checkout>` (AST scan; a line grep misses multi-line queries).

## Database objects (DB-Scripts `LMS v2 Supabase Exit/`, DEV + UAT applied 2026-12-21, PROD 2026-12-22)

- `lmsv2_app` — the service login, NOINHERIT (no table rights of its own); switches per transaction into `authenticated`
  (user requests) or `service_role` (jobs). Password set per env, not in git.
- `lmsv2_auth` — NOLOGIN BYPASSRLS role with the `auth.*` table rights the sign-in service needs; granted to `lmsv2_app`.
- `public.lmsv2_events_notify()` + `lmsv2_events_notify` triggers on the `supabase_realtime` tables.
- Decision: the `auth.*` tables stay as lmsv2-node's user store (no copy to an app table).

## AI

Gateway-only: `LLM_GATEWAY_URL` / `LLM_GATEWAY_KEY` (DEV key `lmsv2-node-dev`, UAT key `lmsv2-node-uat` in
`~/litellm/lmsv2_node_vkey.txt`, both restricted to `pl/lms-general`, `pl/banking-topic-content`, `pl/sim-persona-turn`,
`pl/banking-curriculum`, `pl/college-curriculum-scan`, `pl/banking-video-check`, `pl/assessment-image`, budget $30). UAT normal +
forced-fallback calls verified 2026-12-21 for the 6 text tasks. Video generation (Veo/Runway) and ElevenLabs TTS are separate media
integrations; no Gemini key in the service env.

## Environment state

- **DEV (2026-12-21):** Supabase services stopped (`docker compose stop rest auth storage functions realtime gateway`; db,
  metabase, cert-renderer run). Host nginx `sites-enabled/lmsv2-node-compat.conf` owns the old gateway addresses
  172.17.0.1:8240 and 127.0.0.1:8220 → lmsv2-node, so user-management-node (`LMS_PROVIDER_URL`) and corporate-node
  (`LMS_ATS_URL`) work unchanged. `~/lmsv2-sb/deploy.sh` no longer restarts rest or syncs edge functions.
- **UAT (2026-12-21):** same as DEV. Supabase services stopped (rest, auth, storage, functions, realtime, gateway; db and
  cert-renderer run — Metabase was not running on UAT before either). Host nginx `sites-enabled/lmsv2-node-compat.conf` owns
  172.17.0.1:8240 + 127.0.0.1:8220 → lmsv2-node, so user-management-node and corporate-node work unchanged.
  `~/lmsv2-sb/deploy.sh` no longer restarts rest or syncs edge functions.
- cert-renderer is published on 127.0.0.1:8250 (`CERT_RENDERER_URL`) on DEV and UAT.
- JWT secret not rotated: the anon key it signs is baked into corporate-node, user-management-node and the lmsv2 frontend.

## Checks

- Signed-in headless check per role (0 requests to `/sb/rest|storage|realtime`): `~/browser-mcp/lmsv2-node-e2e.cjs`
  (sessions: `~/lmsv2-setup/checks/node-e2e.sh <user_id>`); real login: `~/browser-mcp/lmsv2-login-e2e.cjs`.
- Parity suites: `scripts/fn-parity.js` (functions), `scripts/q-parity.mjs` (data ops), `test/parity/auth-*.mjs`.
- Jev specs `~/jev-qa/specs/lmsv2-*.mjs` (6; all PASS on DEV 2026-12-18).

## Rollback

- DEV or UAT step 5: `sudo rm /etc/nginx/sites-enabled/lmsv2-node-compat.conf && sudo systemctl reload nginx && cd ~/lmsv2-sb && docker compose start rest auth storage functions realtime gateway`.
- Routes (DEV/UAT): restore `/etc/nginx/snippets/*.bak-*-pre-lmsv2-node` / `*-pre-p6-block`, reload nginx; then redeploy the
  frontend from a pre-exit commit (`lmsv2` `92ad4d303` on DEV is the last version with the Supabase fallback inside it).
