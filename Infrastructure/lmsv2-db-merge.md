# LMS v2 DB merge — LMS tables inside the PluginLive DB (DEV + UAT 2026-12-24, PROD 2026-12-25)

PRD: https://bmv2bqg5gpcd.compat.objectstorage.ap-mumbai-1.oraclecloud.com/pl-uat-public-docs/prds/PRD-lmsv2-db-merge-pluginlive.html
DB-Scripts folder `LMS v2 DB Merge/` (links, name sync, pgvector, lift, UAT grant steps `20261224T175500Z`).

## Current state

| | DEV | UAT |
|---|---|---|
| LMS schemas live in | `dev_pluginlive` | `uat_pluginlive` (382 tables, row counts + ACLs identical to source) |
| Rollback copy (read-only) | `lmsv2_dev` | `lmsv2_uat` (frozen 2026-12-24 ~16:55 UTC) |
| App login | `lmsv2_app` (NOINHERIT, SET ROLE authenticated/service_role) | same; `idle_session_timeout = 0` on the role (cluster default 10 min kills LISTEN connections) |
| Name-sync reader (`PL_DATABASE_URL`) | `pl_tester_ro` (ponytail) | `lmsv2_pl_reader` (SELECT on 9 PL tables, read-only) |
| Links | 3 user links, 1,789 PL students created | 1 user link, 613 students linked by master data, **2,261 PL students created** (source `LMS`, no email sent), 2,286 LMS students with `pl_student_id`; 41 skipped (39 no email, 2 already PL users); 6/16 institutes linked |

## PROD (2026-12-25, M1–M3 done)
- LMS schemas (public, auth, storage, private, load_stg, extensions) copied from `lmsv2_prod` into **`prod_pluginlive`** on
  `pl-v2-pg16`; lmsv2-node (k8s `pl-api/lmsv2-node`) switched 18:43:16Z via Vault `pl-v2-svc-lmsv2-node` `DATABASE_URL`
  (backup `~/pl-v2-setup/vault-backup-20261225T184301Z-agent-lmsv2-node/`). Downtime 57 s. verify keys cnt/acl/rls/pol/fn/pub/trg identical.
- No superuser on PROD: kit `~/lmsv2-db-merge/p1-prod/` (`m1_cutover.sh`, `cutover_db.sh`, `transform_prod.py` = `SET ROLE lmsv2_owner`,
  no CREATE EXTENSION). plproduction grants CREATE on DB + public to `lmsv2_owner`; `extensions.crypt/gen_salt` forward to
  `public` pgcrypto. DB-Scripts `20261225T185448Z__lmsv2_merge_prod_grants_and_extensions.sql`. Publication `supabase_realtime`
  (18 tables) recreated after the restore.
- `lmsv2_prod` kept with `default_transaction_read_only=on` (rollback copy); dump `~/lmsv2-merge-prod/backup/lmsv2_prod-pre-merge-20261225T183337Z.dump` on pl-v2-app.
- Metabase (`lmsv2-metabase`): `lmsv2_metabase.metabase_database` id 2 dbname → `prod_pluginlive` (backup table
  `zz_bak_metabase_database_20261225`); `lmsv2_metabase_ro` still reads only the 66 `metabase_*` views.
- Gotchas: (1) verify trigger count must use `pg_trigger` on LMS-owned tables (PL `zz_rb_capture` triggers broke attempt 1);
  (2) a failed attempt leaves `pg_default_acl` rows from the dump: `drop_stale_copy.sql` drops by name **and** resets default
  privileges (incl. function defaults for `lmsv2_owner`); its guard checks PL object counts before commit. Attempts 1–2 auto-rolled back (~65 s each).
- Rollback: restore Vault backup, `ALTER DATABASE lmsv2_prod RESET default_transaction_read_only` (as lmsv2_owner), force-sync
  ExternalSecret, restart lmsv2-node. Writes after 18:43Z exist only in `prod_pluginlive`.
- **M2:** db/060/080/090/091 applied as lmsv2_owner; lmsv2-node `release-prod-20261225-e1b7f9d4`, web `prod-6c6a846c3`;
  Vault `COURSE_BUILDER_KEY` (same as admin-node `LMS_COURSE_BUILDER_KEY`), `PL_DATABASE_URL` = `lmsv2_pl_reader`
  (`?sslmode=require&uselibpqcompat=true` — node-postgres treats `require` as verify-full and rejects the OCI CA).
- **M3:** `lmsv2_pl_reader` (LOGIN, conn limit 3, read-only, SELECT on the 9 PL tables; password
  `~/pl-v2-setup/lmsv2-prod/.lmsv2_pl_reader_pw`). Link backfill applied: 0 user links, 62 students → existing PL students,
  1,036 campus / 188 degree / 184 stream links, 11 of 29 institutes. `pl-student-create`: pilot 10 + full **2,228 = 2,238
  PL students (source `LMS`), 0 failed, no email** (student-node sets skipActivationEmail unless `onboardingSource=INSTITUTE_ERP`);
  39 skipped (no email), 2 skipped (already PL users). 2,300 LMS students now have `pl_student_id`. Reports
  `~/lmsv2-db-merge/reports/prod-*-20261225.json`.
- Gotchas: the image has no `scripts/` (dockerignore) — pipe the scripts into the pod's `/tmp` and run with
  `NODE_PATH=/app/node_modules`; the backfill also reads `user_management.users` + `corporate.job_role_student_map`, so
  the reader got a **temporary** grant on those two for the run (revoked afterwards).
- Still to do: P5/P6.

## How it works
- `public.pl_user_links` + `pl_*` columns on LMS `students` / `institutes` (db/090). Sign-in via PluginLive (`user-management-node`
  `lmsProvider.issue` sends `plUserIds`) records a link the first time, so learners with no LMS login link themselves later.
- `jobs/pl-sync.js` (every 15 min) copies PluginLive campus/degree/stream/city/institute names onto linked LMS rows; `pl_sync` jsonb
  keeps the original + last synced value; LMS edits win.
- Scripts (lmsv2-node): `scripts/pl-link-backfill.js` (dry run, `--apply`), `scripts/pl-student-create.js` (student-node
  `/students/create-full` with the student container's `AUTH_KEY`). On the PL cluster run them with
  `options=-c idle_in_transaction_session_timeout=0 -c idle_session_timeout=0` (normalizer calls take minutes). UAT wrappers:
  `~/lmsv2-db-merge/run-link.sh`, `run-create.sh`; reports in `~/lmsv2-db-merge/reports/`.

## Lift procedure (P1) — kit `~/lmsv2-db-merge/p1-uat/cutover-uat.sh rehearse|cutover` on the UAT box
Rehearse into a scratch DB first (no downtime), then cutover: stop lmsv2-node, freeze source read-only, pg_dump the 6 schemas,
`transform.py` (postgres → target superuser), `prereq.sql` (+ `prereq-uat.sql`: revoke the superuser's default read grants on
public for `pl_tester_ro`/`pl_cs_rw`), restore in ONE transaction, compare counts **for LMS tables only** (the target `public`
also has PluginLive tables), switch `DATABASE_URL`, start. UAT downtime 22 s.

Gotchas found on UAT:
- **Run `ANALYZE` on the moved tables right after the restore** (now in the kit). A restore has no planner statistics; on UAT
  297 tables were never analyzed and the candidate pages hit Prisma 30 s transaction timeouts / "Unable to start a transaction"
  (pool of 5 starved). After ANALYZE: 0 errors. DEV had 324 unanalyzed tables too (analyzed 2026-12-24).
- The PL cluster has `idle_session_timeout = 10min`; `lmsv2_app` has it set to 0 (LISTEN connections).
- If a restore commits and the run then rolls back, drop the copy (LMS schemas + LMS objects in `public`) **and** expect leftover
  `ALTER DEFAULT PRIVILEGES` from the dump: the second restore inherited extra grants on 152 objects (fixed by re-applying exact
  source ACLs — `aclfix.py` in the kit). Always diff per-object ACLs after the cutover.
- lmsv2 `sql/03_grants.sql` grants on ALL tables in `public`, which reaches PluginLive's own public tables; `~/lmsv2-sb/sql/90_pl_public_revoke.sql`
  takes `anon/authenticated/service_role/banking_owner` back off them after every deploy.
- `eduspeak_uat` shares the cluster and already owns roles `anon/authenticated/service_role/supabase_*` (cluster-wide roles).

## Rollback (UAT)
`ALTER DATABASE lmsv2_uat RESET default_transaction_read_only` in `lmsv2-sb-db`, restore `~/releases/lmsv2-node/.env.uat.bak-p1-*`,
restart `lmsv2-node`. Writes made after the cutover exist only in `uat_pluginlive`.

## Not done
P5 (services read PL tables directly), P6 (drop LMS copies of PL data), PROD P5/P6.
