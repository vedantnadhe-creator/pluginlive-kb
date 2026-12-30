# OCI PROD v2 — LIVE PROD since 2026-12-02

**v2 is PROD.** Cut over on the night of 2026-12-01/02 (IST). All live `*.pluginlive.com` app/API hosts point at
the v2 load balancer **130.210.5.156**. Old PROD (OKE behind 152.67.29.77, DB 10.0.6.104, builder 140.245.25.134) is
**frozen with a maintenance page** and was the rollback baseline — **deleted on 2026-12-10**, see *Old PROD retirement*.
Runbook, scripts and logs: `pl-oci-v2-infra` branch `release-v2`, `deploy/golive/` (RUNBOOK.md); DEV logs `~/golive/logs/`.

## Go-live 2026-12-02 (what was done)

| IST | Step | Result |
|---|---|---|
| 01:21 | Maintenance page on old PROD (`maintenance.py on`, 27 ingresses; backup `~/golive/ingress-backup.json`) | every app/API host 503; lmsv2 `/lms` left untouched |
| 01:26–01:32 | Freeze old PROD (`freeze.sh`) | writers scaled 0, CronJobs suspended, 0 app DB connections. Script reported 7 "pods left" — old Completed/Error leftovers on node 10.0.6.201, not running |
| 01:34 | Final dump (`golive-db.sh dump`) | 3.2 GB, 82 s |
| 01:35 | Transfer + uploads delta (`delta-copy.sh`) | 53 s; 39 objects |
| 01:41 | Restore + verify | 0 pg_restore errors, 379 s; VERIFY 12/12 exact (users 113,746; assigned 424,892; 612 tables, 1,158 indexes, 256 functions) |
| 01:41 | `post` on new DB | eligibility function md5 `e661a5fd…`, 9 perf indexes valid, Drive webhook cleared |
| 01:42 | Rollback change log + snapshot | 297 triggers, `changelog=True`; state `~/golive/rb-state` (copy on pl-v2-app `~/golive-rb-state`) |
| 01:43 | Swap | `prod_pluginlive` = PROD copy; previous v2 DB kept as **`prod_pluginlive_v2_old`** (drop after the rollback window) |
| 01:44–01:50 | Live hostnames/config/frontend images (`live_config.py apply`), messaging on (`messaging-on.py`), v2 workers started | SMS/WhatsApp/OTP on, mail domain allowlist + `[v2]` tag removed, Slack env PROD |
| ~01:55 | DNS: 14 Route 53 A records → 130.210.5.156; `call-interview.prod` + `data-normalization.prod` changed in **OCI DNS** | all 16 live hosts 200 / valid TLS from v2 |
| 02:41 | GO, cleanup | dump files removed |

**Gotchas hit (fixed or worked around)**
- `prod.pluginlive.com` is a delegated **OCI DNS** zone (compartment `…mwbmc6q`), not Route 53. `call-interview.prod`,
  `data-normalization.prod`, `vector-search.prod`, `ai-gateway.prod`, `grafana.prod` live there. Old records backed up in `~/golive/oci-dns-prod-backup.json`.
- Swap: `pg_terminate_backend` over all sessions aborted on an OCI superuser session → now terminates only non-superuser roles (`2f9b844`).
- `messaging-on.py` force-syncs ExternalSecrets before the new Vault version is CURRENT, so the pods kept old values.
  Fix used: re-annotate `force-sync` on the ExternalSecret, then `rollout restart` (verify in the pod).
- Browsers with a connection still open to the old IP see the maintenance page until they reconnect (flush Chrome sockets / DNS).
- **Stale-client bridge (2026-12-02 13:47 IST):** users kept hitting the maintenance page hours after the DNS move (long-lived HTTP/2 connections kept alive by the 30 s heartbeat, or office DNS caches). Old PROD `pl-maintenance` (ns `api` + `frontend`) now **reverse-proxies** the 16 v2 hosts to `https://130.210.5.156` (Host + SNI preserved, `proxy_ssl_session_reuse off` — with reuse on, nginx resumes one host's TLS session for another and gets "certificate does not match" 502s). Writes land in the v2 DB; the old DB stays frozen. Hosts not on v2 (e.g. `vector-search.prod`) still get the 503 page. Revert: re-apply `~/golive/pl-maintenance-cm-{api,frontend}-20261202T081650Z.yaml` + `rollout restart deploy/pl-maintenance`. Remove when old PROD is decommissioned. Note: a rollback must revert this first, or old-IP traffic keeps going to v2.
- Between 01:50 and 02:04 a few requests hung 10 s (ingress upstream connect 5 s timeout ×2 to pods on node 10.40.2.230) during the frontend swap; none after.

**Still open after go-live**
- Jev PROD sanity not run: `CORPORATE_EMAIL_PROD` missing in `~/jev-qa/.env`.
- AI latency 2026-12-02 night: `gemini-3.8-flash` 30–55 s for `pl/corporate-jd-generation`, `pl/corp-stage-prefill` 504 at 60 s
  (PROD normal 5–6 s). Same key/config/network as old PROD; to re-check in the morning (option: move both tasks to `gemini-3-flash-preview`).
- `~/scripts/ro-query.sh prod` now reads v2 (backup `ro-query.sh.pre-golive`); the 10-min Meesho `prod_activity.py` query (~40 s) now runs on v2's 2-OCPU DB.
- Watchers on DEV cron until 12-04: `~/golive/{usage,db,app}.log`.
- Drop `prod_pluginlive_v2_old` + `./rollback.sh remove` once rollback is no longer an option; decide old PROD retirement.
- v2-only code (admin-node auth on 40 routes, dashboard cache, role-metrics fix `74b77e60`, worker split) still has to go through Development → UAT.

**Rollback (after DNS moved)**: DNS back to 152.67.29.77 (14 Route 53 + 2 OCI DNS) → stop v2 writes → `rollback.sh diff/replay/check/apply` → `unfreeze.sh && maintenance.py off` → copy post-switch uploads back to AWS. See RUNBOOK.md *No-go path*.

**Deploying to PROD now** = the v2 release workflow (below, *Release workflow*), not `autodeploy.sh` on 140.245.25.134.

**Sprint 45.1 release (2026-12-22, Raj K)** — branch `release-v2.45` in 5 repos, cut from the commit live on PROD with **only the Sprint 45.1 board items** cherry-picked (`-x`), fast-forwarded into `v2-release`, released with `v2_release.py deploy` 15:01–15:26Z (infra tags `a6f01b6`). LIVE: corporate-node `056f7e17` (DOMAIN_EXPERTS role edit so institutes can extend deadlines; mandate-account invites From name "PluginLive"; application-form display order), corporate-react-v2 `9f2c83e9` (report menu above drawer, drag any form field + autoscroll, invite Select-all count, bulk remind skips foreign assessments), form-data-normalization `543f79e6` (Specialisation is not a second Department → highest qualification correct), student-node `f7ecc45f` + institute-react `f0559393` (institute ATS name-or-email search). No DB, no env. Excluded by decision: Job Readiness, AI Interview call schedule, and all other UAT work not on the board.
- **institute-react** is now built by the v2 release workflow (first time; was the copied image `live-2026-09-23-12-08-57-release-v1.38-hotfix-3`, helm rev 2 = rollback). Its Vault build env holds only 3 keys (API hosts come from code by `ENVIRONMENT`); bundle check passed.
- Reprocess done 2026-12-22 15:36–15:50Z: 60 raw rows / 57 applicants (the 12-21 23 plus later ones until the deploy) whose highest qualification was wrongly PhD/PG Diploma were set `normalization_status='pending'` (`v2_release.py sql`, pilot 1 then 59); the worker re-ran them in place (same student ids, no duplicate job rows), now 0 wrong. Backup `~/pd-fdn-reprocess-20261222/` on DEV. Open: logged-in walkthroughs + Jev PROD sanity not run. Board item 1 (LMS v2 Supabase → cluster, `PRD-lmsv2-prod-cluster-migration`) is a separate track.

**Second v2 hotfix (2026-12-09, Sprint 44, Mari Selvam)** — branch `release-v2.44-hotfix-1` (first of the `release-v2.<sprint>[-hotfix-N]` series),
merged into `v2-release`, released with `v2_release.py deploy`. LIVE: admin-node 784ac9fa, student-node 38e51fe3, institute-node b667567f,
corporate-node 1e925086, form-data-normalization 5e9fbf94, fast-api 8cc0833d, corporate-react-v2 76c032e5, assessment-react-v2 b90bbe94,
institute-react-v2 294835c4, student-react 4483506b, LMS v2 f9398574d (own VM), call-interview ba3817b7 (branch
`release-v2.44-hotfix-1-oncall`; hand-built, not in `services.txt`). Gotcha: the bundle host check also scans **comments** in the Vault
`.env.prod` copied into the image — institute-react-v2 was blocked once by `institute.v2` in a comment.
- fast-api `/ai-interview/{generate-question,score-turn,score-final}` are now internal-only on PROD; call-interview sends `ENGINE_SERVICE_TOKEN`
  (Vault `pl-v2-svc-call-interview`, same value as `SYSTEMJWT`).
- Attempt integrity is **live** on PROD since 2026-12-09T17:01Z (`INTEGRITY_*` + `EMAIL_ENDPOINT` in `pl-v2-svc-student-node` and its worker). Roles v2 now holds applicants without a CV.
- DB: 6 scripts (attempt integrity x2, normalization notify, cron_config.settings + `aptitude_topup` ON cap 200/day, trainings x2).
- assessment-react 28764e2f LIVE 2026-12-09 17:16Z (attempt-integrity retry label). Its Vault build env was not empty, it held `*.v2` hosts on `export` lines (`env-show`
  and `env-set` only match `^KEY=`); hosts switched to live, all 12 values in the live bundle verified equal.
- Later the same night: master-data dedup (`master-data-dedup.md`) and Talent search (`talent-search.md`) applied on PROD.
- Gateway: helm values for `litellm` were older than live (`pl_decisions.py`, 12-04); synced. Diff the rendered ConfigMap against live before any `helm upgrade litellm`.
- **Chroma Cloud shutdown (read-only 2026-12-07, closes 12-22): DONE.** fast-api `POST /aptitude/generate-questions` had returned 500 because it opened Chroma first. Chroma removed from fast-api and
  released 2026-12-10T10:24Z: `release-v2.44-hotfix-2` = `v2-release` `bf46a011` (previous `8cc0833d`; roll back with `helm -n pl-ai rollback fast-api 10`). Cron `aptitude_gen`, paused earlier that
  day, is on again. See `Assessment/aptitude.md` → *Duplicate check in question generation*. Private copy of the old collection: `~/pd-chroma/` on DEV.

**First v2 hotfix (2026-12-04, Raj K)** — branch `v2-hotfix-20261204` in each app repo (cherry-picks onto what was live), released with
`deploy/release/v2-release.sh` run **by hand on pl-v2-runner** (`tools/runner.py start`, checkout copied to `~/pd-release-20261204`,
token from DEV `~/.git-credentials`; the DEV `gh` accounts get 403/404 on this repo's Actions). Live now: auth-node `7d236352`,
admin-node `674979d3`, student-node `9bb5138c`, corporate-node `03a3a0a4` (+ their app-server workers), corporate-react-v2 `30484d30`,
auth-react `9a91c5f5`, student-react `78acfc40`; image tags committed in `release-v2` `bece89c`; backend `v2-release` branches
fast-forwarded to the hotfix. Rollback per service: `helm -n <ns> rollback <service>` (previous = `v2-release-*` / `live-*` images).
**Frontend builds after go-live:** Vault `pl-v2-build-env-{corporate-react-v2,auth-react,student-react}` now hold the **live** hosts
(+ corporate-react-v2 `SEARCH_API_URL/KEY`, which the old PROD env had); the bundle check rejects any `*.v2`/dev/uat/staging/design
host (`3d45e64`). The other frontends' build env still has `*.v2` hosts — switch them the same way before releasing them.
Pre-existing, open: PROD fast-api `/ai-interview/*` answers without a token (the internal-only lock is only on DEV/UAT).

## Status and go-live checklist (2026-11-27, pre-cut-over history)

**Done**

| Area | State |
|---|---|
| Load / performance gate | Final full run on the go-live build **passed 2026-11-12**: 0 errors in 27,684 requests, submit p95 148 ms, DB CPU 64 %. Refresh rehearsals 8m23s / 8m42s (limit 30 min). Dress rehearsal 2026-11-09 passed. |
| Soak | 2026-11-04 → 11-18 finished; `tools/soak-report.sh` still runs daily from DEV cron. |
| Workers / security | `BACKGROUND_JOBS=off` web pods + 4 `<svc>-worker` containers on pl-v2-app; admin-node `isPrivate` restored on 40 routes (`e3b5bd91`); internal NLB `10.40.2.239` for mail-relay.v2 / corp-ats.v2. |
| Worker mail | Fixed: workers resolve `mail-relay.v2.pluginlive.com` to the internal NLB and reach it (returns 401 without the app key, i.e. reachable). The 11-04 "EMAIL_ENDPOINT unreachable" note is closed. |
| Role-metrics fix | `74b77e60` (the 10-30 `de7f1ed4` fix) is in corporate-node `v2-release` and deployed (`v2-release-0ed8a4e2`). **Not** in PROD `release-v1.43*` or `Development` — keep it when merging the new PROD release into `v2-release`. |
| Alerts | 11 OCI alarms **ON** (re-enabled 2026-12-13 after being off 12-12 → 12-13). Topic `pl-v2-alerts` → **Slack `#prod-alerts`** (SLACK subscription, same webhook InfraHub uses; Terraform `var.alert_slack_webhook`, pass as `TF_VAR_alert_slack_webhook`, never committed). Email subscriptions on the topic removed. Budget `pl-prod-v2-monthly` still emails `alert_emails`. Terraform for this backend needs ≥1.12 (`~/pl-v2-setup/terraform`, not `~/bin/terraform` 1.9). |
| Weekend pause | Nodes + app VM stopped 11-21, restarted 11-23 by `~/pl-v2-setup/pause/v2-start.sh`. |

**Decisions (2026-11-27)**
- JWT: v2 keeps the **same JWT secret as PROD** (sessions survive the cut-over).
- Region: **Mumbai only**, no Hyderabad DR copy.

**PROD AWS uploads → OCI (`pl-prod-uploads`)** — bulk copy **done 2026-11-27** (10:27–11:20 UTC) from
pl-v2-app with `rclone copy aws:pluginlive-prod oci:pl-prod-uploads` (Docker `rclone/rclone`, config + log in
`~/s3copy/`, mode 600, start time in `bulk-started-at`). Verified exact: **201,036 objects / 68,650,291,757 bytes**
on both sides. Early PutObject 404s were IAM propagation and were retried by rclone. The v2 storage key
(group `pl-v2-storage`) was granted `manage objects` on `pl-prod-uploads` in tenancy policy `pl-v2-storage-policy`
**CV links need `PAR_MANAGE` on the live bucket (fixed 2026-12-04):** the CV parser uploads, then creates a pre-authenticated link. The policy only granted `PAR_MANAGE` on `pl-v2-uploads`, so after go-live every `/cv-parser/parseResumeAndUpload` stored the CV in `pl-prod-uploads` and then failed with 500 — OCI reports the denied link as **`BucketNotFound`**. Added `Allow group pl-v2-storage to manage buckets in compartment pl-prod-v2 where all {target.bucket.name = 'pl-prod-uploads', request.permission = 'PAR_MANAGE'}` (backup `~/pl-v2-setup/pl-v2-storage-policy-backup-20261204.json`); verified put + link + fetch with the parser's own key. The policy is hand-managed, not in Terraform.
(old statements backed up in `~/pl-v2-setup/pl-v2-storage-policy-backup-20261127.json`).
At cut-over, after PROD writes stop, run the same `rclone copy` again as the delta (it only copies new/changed objects).
The apps still point at `pl-v2-uploads`; switching upload/CV reads to `pl-prod-uploads` is a go-live step.

**Question Manager** — deployed 2026-11-27 at `https://question.v2.pluginlive.com` (Helm `question-manager` in `pl-web`,
values `deploy/values/question-manager.yaml`). Frontend only; calls admin-node `/questionManager/*`. Image
`pl-question-manager:v2-main-750cb2d` = PROD's image with the hardcoded "Production" admin URL changed to
`api-admin.v2.pluginlive.com` (otherwise v2 would edit live PROD's question bank). **At go-live switch back to
PROD's unchanged image.** Its GET routes (e.g. `getCountInfoOfQuestions`) answer without login, same as PROD.

**Release workflow** — `.github/workflows/v2-release.yml` in `pl-oci-v2-infra` (`release-v2`, manual trigger only,
self-hosted `pl-v2-runner`), script `deploy/release/v2-release.sh`, service list `deploy/release/services.txt`,
how-to + rollback in `deploy/RELEASE.md`. Builds arm64 image `<ref>-<sha8>` from the app repo (default `v2-release`),
writes backend `.env.prod` from Vault, re-applies the `oci-uploads` S3_ENDPOINT edits (corporate/student `v2-release`
lack them), fails a frontend whose bundle has non-`*.v2` pluginlive hosts, `helm upgrade --atomic` + host check with
auto `helm rollback`, updates matching worker containers on pl-v2-app. Deployer SA `pl-release/v2-deployer`
(only pl-api/pl-web/pl-ai). Proven 2026-11-27 with admin-react-v2 (same commit, Helm rev 5). Secret **`V2_SOURCE_TOKEN`** (the RajPluginLive org token, expires 2027-02-25; rotate it here too) added and verified
2026-11-30 (dry run, institute-node, run #4 Succeeded). Run it from **Actions → v2 release** (a copy on `main` makes it
visible there and always runs the `release-v2` code). Start the runner first (`python3 tools/runner.py start`) and stop it after. fast-api needs `retinaface.h5` + `credentials.json` in `~/build-extras/fast-api/`
on the runner; institute-node uses a stored `package-lock.json` in `~/build-extras/institute-node/`;
student-node's Dockerfile runs `prisma migrate deploy` against the v2 DB during the build (same as PROD's build).

**Rollback replay** — `tools/rollback/` (`rb.py snapshot|diff|replay`, `changelog-install.sql`,
`changelog-remove.sql`, README). At cut-over, after the final restore and before DNS moves: install the change-log
triggers, run `snapshot`, keep old PROD frozen. To roll back: stop v2 writes → `diff` → `replay` (dry run) →
`--check` → `--apply` (one transaction) → DNS back. Timestamps alone miss updates on 140 of 291 tables and all
deletes, so the change log is required. Tested on scratch DBs (13/13 changes replayed, md5 match); never run against
old PROD. Not covered: files uploaded to v2 buckets after cut-over, v2-only schema changes, trigger cost under exam load.

**Unauthenticated admin-node routes (SQL reviewed 2026-11-27)**
- `POST /assessment/assign-practice-assessment` — all SQL is Prisma tagged templates (parameterised), no injection. But it has no auth: anyone can create practice assignments for any email. Caller: Assessment-React `src/utils/assignPracticeAssessment.js` (axios without a token). Fix = send the student token and check the body email against it; needs a frontend + backend change.
- `GET /admin/curd/export/:key` — Prisma ORM only, `key` picks a `switch` branch; no injection. Exports system-config tables (screens/events/sub-events). No auth because admin-react opens it with `window.open` (no token). Low risk.

**Cost (actual OCI usage, 2026-11-23 → 26)** — ≈ **₹1,075/day ≈ ₹32,300/month**. Budget raised ₹30k → **₹35k** on 2026-11-30 (Terraform `71bab6a`), keeping the 2-OCPU DB; it was above the old ₹30k budget
and the old ₹21–23k estimate (which assumed 1 OCPU DB). PostgreSQL ≈ ₹684/day (64 %; 2 OCPU/16 GB E5
plus the per-OCPU service fee), compute A1 ≈ ₹281/day, block storage ≈ ₹66/day, LB ≈ ₹28/day, logging ≈ ₹14/day.
Add after go-live: `pl-prod-uploads` storage (~69 GB + versions) and the build runner when it runs.

**Monday 2026-11-30 (go-live day), in order**
1. Merge PROD's current release branch (keep corporate-node `74b77e60`) (`release-v1.43-hotfix-*`) into each repo's `v2-release`, rebuild and deploy through the v2 release workflow; apply the DB-Scripts PROD got after the v2 copy, and the `Assessment Performance Indexes` scripts still "PROD — pending".
2. Stop PROD crons/background jobs; final PROD dump → v2; reset `drive_state` webhook + `start_page_token`; install rollback change log + `rb.py snapshot`.
3. Delta copy of `pluginlive-prod` → `pl-prod-uploads`; point uploads at it; switch question-manager back to PROD's image.
4. Messaging switches: auth-node `SMS_ENABLED`, `WHATSAPP_DISABLED`, `WA_OTP_ENABLED` to PROD values; remove `MAIL_ALLOWED_RECIPIENT_DOMAINS` and the `[v2]` tag; `SLACK_ACTIVITY_ENV` to PROD's; MSG91 delivery webhook → v2.
5. Move `*.pluginlive.com` DNS to the v2 LB `130.210.5.156`. Certificates are HTTP-01, so each live host only gets its certificate after its DNS points at v2 — expect a short TLS gap per host unless certificates are pre-issued with DNS-01 (needs a Route 53 key).
6. Cut a new release branch; run Jev sanity on the live hosts.
The current rebuild plan is `~/oci-plan/pluginlive-oci-rebuild-plan-2026-10-27.html`
(version 2.0, 2026-10-28). Phase 5 is load testing, regression, refresh rehearsals
and a two-week soak; go-live remains a separately approved phase.

## Topology and access

| Component | Current setup |
|---|---|
| Compartment / VCN | `pl-prod-v2`, `10.40.0.0/16`, Mumbai |
| Kubernetes | OKE Basic `pl-v2-oke`, v1.36.4, private API `10.40.2.252:6443` |
| Node pool | `pl-v2-pool-a1`, 2 × A1 3 OCPU / 12 GB, autoscaler range 2–3 |
| Public ingress | OCI flexible LB `130.210.5.156`, **10–100 Mbps**, ingress-nginx 4.15.1 |
| Ingress replicas | Two, one per worker node; revision-aware hard topology spreading |
| PostgreSQL | `pl-v2-pg16`, E5, private `10.40.3.233`, database `prod_pluginlive`; **2 OCPU / 16 GB**, Active after the 12m24s resize |
| PostgreSQL backup | Daily 21:30 UTC, 30 days |
| App server | `pl-v2-app`, public SSH `150.230.233.167`, key `~/.ssh/pl_v2_app` |
| App-server containers | Redis, code runner, SQL sandbox, corporate AI-match worker, corporate-v2 worker, normalization worker |
| Uploads | Separate bucket **`pl-v2-test-uploads`**; tests must never delete from live buckets |
| Build runner | `pl-v2-runner`, A1 4 OCPU / 24 GB, private `10.40.1.118`, on demand |

From DEV: `~/pl-v2-setup/k` runs kubectl and `~/pl-v2-setup/h` runs Helm through
the app server's SSH tunnel. Infrastructure source is `~/pl-oci-v2-infra`;
Terraform binary is `~/pl-v2-setup/terraform` (1.17.1). State is in versioned OCI
bucket `pl-v2-tfstate`, key `pl-prod-v2/terraform.tfstate`. Never commit state,
Vault values, API keys, test JWTs or test-attempt backups.

Web, API and AI services are separate deployments in `pl-web`, `pl-api` and
`pl-ai`. Existing backend release images still start some crons in process, so
student/admin/corporate/institute APIs remain at one replica. Student-node's
single replica is the exam-path baseline; do not raise its HPA maximum until its
crons are separated. FastAPI scales 1–3 and the assessment frontends have two copies.

## Pre-test infrastructure changes

- Raised the load-balancer maximum from 10 to 100 Mbps; OCI reports the flexible
  shape Active. This prevents the original fixed-10-Mbps bandwidth limit from
  dominating the candidate-burst test.
- Installed standalone cluster autoscaling (Basic clusters cannot use the
  managed add-on). A temporary 1500m CPU probe caused 2 → 3 nodes; it was deleted.
  The smoke test also scaled FastAPI 1 → 3 → 1, and the node pool returned to 2.
  Terraform ignores the autoscaler-owned node count. The v2 dynamic groups and
  runtime/autoscaler IAM policies are imported into Terraform.
- Applied all nine indexes from DB-Scripts `Assessment Performance Indexes/20261015*.sql`
  to v2 and verified they are valid. This does **not** mean the scripts have been
  applied to live PROD.
- Added 11 OCI soak alarms and a **₹30,000/month** compartment budget. The
  custom-metrics collector runs on the app server once a minute under
  `pl-v2-metrics.timer`, namespace `pl_v2`. It tracks ingress requests/5xx,
  container restarts/readiness, timestamped BullMQ failures and app-container state.
  Counters are tracked by identity so pod replacement does not distort totals.

**Alert delivery is incomplete:** no recipient has been supplied. The topic
`pl-v2-alerts` has no subscriber, and budget email rules are not created without
`alert_emails`. Configure an ignored local `alerts.auto.tfvars` file, review/apply
Terraform and have each recipient confirm the OCI subscription. Metrics arriving
and alarms reporting OK do not verify that a person will receive alerts.

## Database gate and prepared application correction

The per-campus eligibility probe on 1 OCPU reached a maximum of **11.753 s**,
within the plan's 13-second limit. It did not prove that the broader role report
passes. That report currently references the missing relation
`corporate.drive_role_candidate_map`; the relation is in `student`. A read-only
check confirmed the same missing corporate relation on current live PROD, so this
is an existing application issue rather than a missing v2 restore table.

A corporate-node correction is committed locally on branch
`fix/oci-v2-role-metrics-20261030`, commit `de7f1ed4`, worktree
`~/worktrees/oci-v2-role-metrics`. It fixes the schema references, restricts work to
the role's metric rows, computes predicates once, preserves closed-role snapshots
and avoids serializing unused/full role records for restriction checks.
It has **not** been deployed or pushed to any release branch.

Five comparisons against the release model with only its schema typo corrected
matched every stored business field. They cover actual/open roles, frozen and
unfrozen campuses, and a cohort with enabled institute rules. Each comparison
verified rollback, so no report metrics persisted from those checks.

The approved fallback to 2 OCPU / 16 GB is complete. Also applied the **student
function only** from DB-Scripts
`Assessment Performance Indexes/20261016T083555Z__optimize_role_float_eligibility_functions.sql`.
Compared the old and new student eligibility functions on **11,410 actual inputs**
(7,604 + 3,806), with zero mismatches, before committing the replacement in the
same transaction. The original function is backed up at
`~/oci-loadtest/eligibility-before.sql`. This operation changed neither the
corporate-schema function nor live PROD.

The selected full reports with prepared application source now run in **12.299 s**
and **0.953 s**, within the 13-second limit, with all report updates rolled back.
The running application still needs its reviewed image built and deployed after
explicit approval. These two query measurements do not establish full-load p95
or complete the end-to-end performance gate.

## Load-test kit and first smoke

The GCP runner was ported to OCI in `~/pl-oci-v2-infra/tools/loadtest/`, with
runtime files under `~/oci-loadtest/`. It pins TLS traffic to **130.210.5.156**,
verifies certificates, checks token sufficiency/uniqueness and reports incomplete
candidate tasks as failures. Tokens are minted inside the v2 student-node pod
for existing internal Demo College Aptitude attempts; 330 were prepared. This
does not send invitations or create real candidates.

`data.js` backs up selected internal attempts and their dependent rows, validates
the database IP/map/email prefix, and restores the snapshot after testing. Test
uploads must be verified against recorded exact keys and byte sizes, then deleted
only from `pl-v2-test-uploads`. Keep JWTs and backups private and out of git.

First smoke: **10/10 completed and scored**, **488 HTTP requests, zero errors**,
**42/42 proctoring uploads stored at the expected size**. All 10 attempts were
restored and the 42 objects deleted. Reports: `~/oci-loadtest/smoke10/`.
Submit p95 was **703 ms**, upload p95 **232 ms**, invite p95 **111 ms**. This is a
functional smoke, not the full workload or a passed latency comparison.

After the completed resize and student-function optimization, a second smoke
completed **10/10**, **484 requests / zero errors**, **40/40 uploads** at the expected
size. The attempts were restored and the 40 exact object keys removed. Reports:
`~/oci-loadtest/smoke10-afterdb/`; p95 invite **125 ms**, submit **468 ms**, upload
**229 ms**. This still does not pass the full workload/latency gate, and the
historical GCP submit p95 (402 ms) is lower.

Cold scaling still needs validation: a fresh node's FastAPI image pull was
**15m11.935s** for a **10,956,650,165-byte** image during the second smoke. HPA
returned to one replica before the extras started; they stopped and were removed,
while the primary stayed healthy. The readiness metric excludes terminating pods
so intended scale-down does not become a false outage. Check cold workload
readiness separately from node scale-up during the full load run.

Remaining Phase-5 work after preflight: full **240 starts/hour for 30 minutes
(120 starts), then 100 starts within 60 seconds**, real sittings with answers and
proctoring; Jev regression against v2; two timed refresh rehearsals (≤30 min);
two-week soak with working alert delivery; repricing from actual bills. The
original **₹21.3–23.3k/month** estimate used 1 OCPU and must be revised after resizing.

The detailed runnable procedure and rollback-aware checks are in
`~/pl-oci-v2-infra/deploy/PERFORMANCE.md`.

## v2 fixes, 2026-11-04 to 2026-11-16

Config lives in OCI Vault `pl-v2-svc-<service>`; generator `tools/gen_v2_config.py` and guard `tools/check_v2_config.py` in `pl-oci-v2-infra` (branch `release-v2`); details in its `deploy/DEV-HANDOFF-20261103.md`.

| Area | Current v2 behaviour |
|---|---|
| Uploads (`/signedURL`, server-side S3 uploads) | Go to private OCI bucket `pl-v2-uploads` through the S3-compatible API (`S3_ENDPOINT`, OCI keys in the `AWS_*` variables); read through a bucket-scoped read-only pre-authenticated link set as `CLOUDFRONT_URL` (listing denied, expires 2027-11-04). AWS is not used. |
| Public student documents (CVs) | `PUBLIC_OCI_BUCKET_NAME=pl-v2-public-docs`, public read without listing (PROD: `pl-uat-public-docs`, ObjectRead). 25 CVs uploaded earlier to the private bucket were moved and their links rewritten. |
| CV parse-and-store / JD parse | fast-api `cv-parser/parseResumeAndUpload` stores to `pl-v2-uploads` with an API key of `pl-v2-storage-bot`; form-data-normalization `PDF_PARSER_URL` points at it. |
| Search-service writes | institute, corporate and student services use `ELASTICSEARCH_URL=http://search-service.pl-api.svc.cluster.local` (workers on pl-v2-app: `https://search.v2.pluginlive.com`) with search-service's admin key, as PROD does. Blank values made college/degree/stream create fail after saving. |
| Normalisation | API and worker use v2 values for `BASE_URL`, `ENTITY_NORMALIZER_API_URL`, `EXPORT_LINK_BASE_URL` and LiteLLM (own key `v2-form-data-normalization`); the code defaults point at live PROD. `form-data-normalization-cron` runs on pl-v2-app and registers v2's own Drive webhook; the copied PROD `drive_state.webhook_data` was cleared first because registration stops the previous channel. The Google Forms API 403 per form (also on PROD) only slows ingest. After copying a PROD database, also reset `drive_state.start_page_token` to Drive's current start token: v2 kept the 28 Oct token, so every webhook began a catch-up that never finished and real-time ingest inserted nothing until it was reset on 2026-11-17. |
| Email, SMS, WhatsApp, Slack | PROD keys copied. Slack is live (posts tagged V2). SMS, WhatsApp and WhatsApp OTP stay off (`SMS_ENABLED=false`, `WHATSAPP_DISABLED=true`, `WA_OTP_ENABLED=false`) and mail-server only delivers to `@pluginlive.com` until go-live. v2 auth-node has no phone allow-list code. |
| Google sign-in | OAuth client `641154247196-9b3p…` lists `https://auth.v2.pluginlive.com` and `https://api-auth.v2.pluginlive.com/auth/google/callback` (added 2026-11-16). |

Go-live order for messaging: stop PROD crons and background jobs, turn on the three auth-node switches, remove the mail domain rule and `[v2]` tag, set PROD's Slack tag, point the MSG91 delivery webhook at v2.

### Branch policy (2026-11-16)
v2 deploys from a `v2-release` branch in each repo: `release-v2` (v2-only fixes) merged with PROD's current release branch, so v2 runs PROD code plus what v2 needs, against its PROD-copy schema. First build: PROD `release-v1.42-hotfix-4` (admin/corporate/institute/student), with `scoring_issues` applied to the v2 DB. Later PROD hotfixes: merge into `v2-release`, rebuild what changed, apply any DB script PROD applied after the copy. A new release branch is cut at go-live. Not UAT: UAT code needs 46 UAT-only DB scripts and carries Attempt Integrity, which is held for PROD.


## Old PROD retirement (started 2026-12-07)

**Scope (decided 12-07):** keep `Pl-Prod-Banking` (LMS v1 PROD, `lms.pluginlive.com`) and `Pl-Prod-Static-Website` (moved to v2 and terminated 12-10, see below); retire everything else in `PluginLivePROD`: OKE `Pl-Prod-OKS-Cluster` (5 × A1 4/24) + LB 152.67.29.77, PostgreSQL `pl-prod-pg16`, `Pl-Prod-Builder` (140.245.25.134), `Pl-Prod-Static-Website-v2` (80.225.232.141 — not in DNS, an unused copy of www), the cluster's PVC volumes and 5 unattached 50 GB CSI volumes.
**Also keep (same compartment, still used):** OCI DNS zone `prod.pluginlive.com` (v2 records live there), buckets `pl-prod-assessment` (v2 media), `pl-prod-lms-backups`, `PL_PROD_CVPARSER`, `pl-prod-db-archive`, Email Delivery senders/DKIM, OCIR repos (medverse image), vaults, the VCN.

**Phase 0 — dependencies moved to v2 (12-07):**
- `whatsapp-engineer/scripts/cs-query.sh prod` (OliBot client support) read/wrote the frozen old DB via the builder since go-live; now tunnels DEV → pl-v2-app → 10.40.3.233 like `ro-query.sh`. v2 `pl_cs_rw` password reset (as `plproduction`, which holds ADMIN on it) and stored only in DEV `~/.pl-v2-cs-rw-password` (0600). No CS writes had gone to the old DB (no write log on the builder).
- medverse deployed on v2 (ns `medverse`, same image `pl-medverse:20260706T155302Z-release-prod-v1`, secrets `medverse-env`/`oracleregistry`/`medverse-tls` copied; TLS valid to 2027-02-01). Verified identical responses via `--resolve`. **Route 53 `medverse.pluginlive.com` → 130.210.5.156 is pending (user, console).** It mails via `mail.prod.pluginlive.com` = the DEV box and uses a direct `GEMINI_API_KEY` — both pre-existing, not changed.
- OCI DNS `ai-gateway.prod` and `vector-search.prod` → 130.210.5.156 (zone backup `~/golive/oci-dns-prod-zone-backup-20261207.json`). Old LiteLLM's last real caller was 12-05 (LMS v1/v2 moved to the v2 gateway).
- `parser.pluginlive.com` / `llma-api.prod` (old resume/JD parsers): only scanner traffic — retired with the cluster, no replacement.
- DevOps Control Center (DEV) reads PROD metrics/logs from old Grafana (`PROD_PROMETHEUS_URL`, `PROD_LOKI_URL`) — these are old-cluster metrics; PROD panels go blank on shutdown until it is pointed at OCI Monitoring/Logging (v2 has no Prometheus/Loki).
- Backups: manual OCI backup `old-prod-final-before-retire-20261207` (365 days); old LiteLLM `pg_dumpall` in `pl-prod-db-archive/old-prod-retire-20261207/`.

**Phase 1 (pause) DONE 2026-12-10 01:25–01:29 IST:** old `cluster-autoscaler` (min 2, max 6) scaled to 0 first so it could not add nodes back; node pool `Private-Node-v2` 5 → 0; `Pl-Prod-Builder` and `Pl-Prod-Static-Website-v2` STOPPED. Live app/API hosts, LMS v1/v2 and `www` checked after each step, all normal. Old IP 152.67.29.77 no longer answers (the stale-client forwarding to v2 ended with it; 6 requests in the previous 24 h). Old Grafana/Prometheus/Loki are down, so the DevOps Control Center PROD panels are blank.
- **Still running and billing:** `pl-prod-pg16` (OCI PostgreSQL has no stop operation), the old load balancer, disks.
- **Undo:** start both VMs; set the node pool size to 5; from the builder `kubectl -n kube-system scale deploy/cluster-autoscaler --replicas=1`. Saved state: DEV `~/pl-v2-setup/old-prod-retire-20261210/` (`state.json` ids, `cluster.json` manifests; mode 600). App writers stay at 0 replicas from the go-live freeze (`unfreeze.sh`).
- medverse was shut down on 2026-12-08 on both clusters, so its Route 53 change is no longer a prerequisite.

**NEVER delete volume `pl-prod-banking-data`** (LMS v1 PROD data, same compartment as the old `csi-*` volumes).

**Phase 2 (delete) DONE 2026-12-10 11:00–11:35 IST** (Kushal approved, ahead of the planned 12-17). Deleted: OKE `Pl-Prod-OKS-Cluster` + node pool, load balancer, `Pl-Prod-Builder`, `Pl-Prod-Static-Website-v2`, 5 `csi-*` disks, PostgreSQL `pl-prod-pg16`, and 14 `*.prod` A records that pointed to 152.67.29.77. There is **no rollback to old PROD**. Live app/API hosts, LMS v1/v2 and `www` checked after each stage, all normal.

**Where the old data is kept**
| What | Where |
|---|---|
| Old DB, final state (frozen 12-02) | Bucket `pl-prod-db-archive/old-prod-retire-20261210/prod_pluginlive-pgdump-Fd.tar` (3.2 GB, sha256 `5fa2e30e…6f20a5`). Test-restored before deletion into `pgvector/pgvector:pg16`: 0 errors, all 563 tables match by row count. Restore: untar, create role `plproduction`, `pg_restore -j4 --no-owner --no-acl dump`. |
| Same DB, OCI backup | `old-prod-final-before-retire-20261207` (365 days), still ACTIVE after the DB system was deleted |
| Builder and static-v2 disks | Boot volume backups `old-prod-retired-{Pl-Prod-Builder,Pl-Prod-Static-Website-v2}-20261210` (72 + 9 GB, no expiry). The builder image holds the old PG13 backups, env files and release artefacts. |
| Unlinked `csi-0f7a558f` disk | Volume backup `old-prod-retired-orphan-*-20261210` |
| Cluster secrets/RBAC, commits never pushed from the builder | Same bucket folder: `old-cluster-secrets-and-rbac.json`, `unpushed-git-bundles.tar` (admin-react, assessment-react, search-service, student-node, admin-node) |
| Manifests, IDs, DNS zone before the change | DEV `~/pl-v2-setup/old-prod-retire-20261210/` |

**Still open**
- **Route 53 (user): repoint `medverse` A → 130.210.5.156 (it is kept on v2, scaled to 0) and remove `parser`.** They still point to 152.67.29.77, which was released with the load balancer (OCI listed it as RESERVED, but it was managed by the load balancer), so someone else could be given that IP.
- v2 DB clean-up at a quiet hour: `./rollback.sh remove` (306 capture triggers, 886 MB in schema `rb`), then drop `prod_pluginlive_v2_old` (13 GB). It takes short locks on live tables.
- `Pl-Prod-Banking` iptables still allows SSH (port 22) from 140.245.25.134, which is no longer ours: remove that rule (live + `/etc/iptables/rules.v4`).
- DevOps Control Center PROD panels have no data source (old Grafana/Prometheus/Loki history was deleted).
## Oli "Prod Deployment" agent on v2 (2026-12-09)
The OliBot Prod Deployment agent (`~/whatsapp-engineer/agents/prod-deployment/`, commit `e47467f`) now targets PROD v2 only;
the old-PROD steps (builder `140.245.25.134`, `autodeploy*.sh`, configmaps, old DB) are removed and forbidden. Every PROD
action goes through `v2_release.py` (DEV):
`live` (image on PROD → source ref/commit) · `guard <ref> <svcs>` (git cherry: every commit live on PROD must be in the ref;
blocks the 12-04 stale-`v2-release` mistake — on 12-09 it correctly blocked student-react from `v2-release`, 6 live commits
missing) · `deploy <ref> <svcs> [--dry-run]` (guard → runner start → `v2-release.sh` per service, backends first, stop at first
failure → image tags committed to `release-v2` → runner stop; Slack #infrahub with `INFRAHUB_SLACK_TOKEN`; logs
`~/v2-release-logs/`) · `rollback` · `env-show` / `env-set … --yes` (Vault with backup, waits for the new version, force-sync,
restart, verify in pod, workers recreated) · `sql <file> --yes` (one transaction, plproduction, v2 DB).
Verified 12-09: `live` (22 services), `guard`, `env-show`, dry runs of `env-set`/`sql`, and `deploy v2-release institute-node --dry-run`
(build + push, no deploy, runner started and stopped). Branch model: new `release-vX.Y[-hotfix-N]` (hotfix from the live
commit, release from UAT) is merged into each repo's `v2-release`, which is what gets deployed. DB-Scripts "PROD — pending"
headers are checked against the v2 DB before being listed (many are stale).

## Public website on v2 (2026-12-10)

`www.pluginlive.com` + `pluginlive.com` run in `pl-web` as Helm release **`website`** (2 pods, one per node, nginx, port 8080). DNS moved to 130.210.5.156 on 2026-12-10; the old VM `Pl-Prod-Static-Website` (140.238.250.212) and its 500 GB disk were **terminated the same day**, and the `prod.pluginlive.com` apex A record was removed (its `*.prod` children stay).
- Source: `New-Static-Webiste`, branch `v2-release`: `site/` is the exact static export taken from the VM (the Next.js source is not in our GitHub), plus `check.py`, which compares every URL between two servers. Values + release steps: `pl-oci-v2-infra` `release-v2`, `deploy/values/website.yaml`.
- VM archive: private bucket `pl-prod-db-archive/website-vm-20261210/website-vm-files-20261210.tar.gz` (home, nginx config, logs). The May 2024 SQL dumps that were in the VM's `~/Prod` were deleted on 2026-12-10 (Kushal's decision); the custom image `pl-prod-static-website-image-20260421` was taken while they were on the disk, so it very likely still holds a copy until it is deleted.
- **Seasonal release 2026-12-17 (live now):** image `pl-website:v2-release-27838ab2` (`v2-release` commit `27838ab2`, Helm revision 2; infra `release-v2` `c230282`). Adds falling snow on every page, snow caps on the home hero heading and bars, a hero snowbed, Santa hats on the nav and footer logos, and footer lights in step with the dotted wordmark. Page text unchanged. Built from the design workspace branch `release/www-seasonal-2026-12` (`54ae4b7`, the design site's Next.js source minus the unreleased Corporates/Team pages). New files: `brand/santa-hat.webp`, `brand/xmas/bulb{,-lit}.webp`; the previous `_next/static` chunks were kept so open tabs keep working.
  - **Update 2026-12-17 (Helm revision 3):** image `pl-website:v2-release-aa2b6f13` (`v2-release` `aa2b6f13`, infra `release-v2` `3033310`): the hero bar snow caps start empty after a page load and build up slowly (rate 0.16 → 0.03, about 60 s to full) instead of looking full almost at once. Design source: `release/www-seasonal-2026-12` `0458626`.
  - **Update 2026-12-17 (Helm revision 4):** image `pl-website:v2-release-2f3fcffb` (`v2-release` `2f3fcffb`, infra `release-v2` `e05e20a`; design source `release/www-seasonal-2026-12` `61ca124`). Hero bars no longer pulse; snow falls visibly onto the bar tops and the bottom snowbed and builds up unevenly over several minutes (each bar its own pace/start; bar caps still shake off when full, the snowbed never resets); site-wide snowfall lighter (0.6 → 0.4). The snow engine's `scatter` option (flakes per second per 100px) drives the falling build-up.
  - **Remove after the holidays:** `helm -n pl-web rollback website 1`, or set `image:` back to `v2-release-254a03e8` in `deploy/values/website.yaml` and `helm upgrade` (then revert `site/` on `v2-release` to `254a03e`).
  - The site is now built from the design workspace source (`pluginlive-designs/website`, Next.js static export), not only the VM copy. For the next update, export that source with no base path and the PROD lead API (`https://api-auth.pluginlive.com/public/lead`), replace `site/`, and compare with `check.py`.
- HSTS: ingress-nginx has `hsts-include-subdomains: "false"`, because the apex domain is served here and must not force HTTPS on every subdomain.

## Live certificates (renewal fixed 2026-12-10)

The 19 `live-*-tls` secrets were copied from old PROD at go-live and had no cert-manager Certificate, so nothing renewed them. `deploy/cluster/live-certificates.yaml` now has a Certificate for each; all were reissued on 2026-12-10 (valid to 2027-03-10) and renew about 30 days before expiry over HTTP-01, so each host's DNS must keep pointing at the v2 load balancer. **A new live host needs an entry there.** Check: `kubectl get certificate -A`.

## Old image and backup clean-up (2026-12-10)

Deleted about 09:20 UTC: 1,470 v1 images (~750 GB) in all OCIR repos outside `pl-v2/`, except `pl-medverse` (kept: the switched-off `medverse` deployment uses it); custom images `pl-prod-static-website-image-20260421` and `Pl-Prod-Builder-backup-20260402`.
- **Undo, app images only, until 2026-12-12 ~09:00 UTC (48 h):** DEV `~/lib/oracle-cli/bin/python3 ~/pl-v2-setup/ocir-cleanup-20261210/ocir.py restore <repo|ALL>` (tested). The full list (repo, tag, digest) is `images.json` beside it. OCIR still counts the size until the 48 h pass.
- After that: delete the empty repos (never `pl-v2/*`, `pl-medverse`, `uat-messaging`).
- Two 2025-12-26 volume backups were restored and opened: `Backup` = old Loki logs 2025-09-15 → 12-26 (7.8 GB), `Backup Storage` = old Grafana database and plugins (40 MB). Both deleted on 2026-12-10 (Kushal approved).

## Release 2026-12-11 (Sprint 44 hotfix 2)
fast-api `673f39a3`, corporate-node `a0f74b20`, student-node `c0d4a5f0`, corporate-react-v2 `04f457f8`, all from `v2-release`, 14:50–15:08 UTC; image tags
`51b0ee2`. DB first: `20261211T044911Z__state_master_current_uts.sql`. Contents: Roles v2 fixes, Communication reading detection.
Rollback: `v2_release.py rollback <svc>` (previous `bf46a011`, `8c104e40`, `38e51fe3`, `76c032e5`).

**admin-react** `63ef08d9` followed at 15:34 UTC, its first v2 build. Vault `pl-v2-build-env-admin-react` had 3 of the 19 required keys and no API URLs; the 18 missing
values were recovered from the live bundle (backup `~/pl-v2-setup/vault-backup-20261211T152835Z-agent-admin-react`). The bundle host check does not catch
missing hosts, so compare host counts with the live bundle before the first v2 build of any other copied frontend.
`ADMIN_V2_CREATE_ASSESSMENT` must stay `1`; it defaults to off without an error.

## Release 2026-12-16 (Sprint 44.1 hotfix)
All from `v2-release`, 15:06–15:39 UTC, image tags `9b99877`: institute-node `45a3a056`, auth-node `8a04cd4b` (first `v2-release` build;
was `v2-hotfix-20261204`), student-node `79d2afb3`, form-data-normalization `e3dccb81`, fast-api `9a30e003`, admin-node `4453548c`,
corporate-node `866a6e11`, admin-react `e4f635d9`, corporate-react-v2 `2b1cc5c9`, institute-react-v2 `a063baef`. Branches
`release-v2.44-hotfix-N` cut from the live commit with `cherry-pick -x` of the UAT delta; every `v2-release` fast-forwarded.
LMS v2 `176c71ad4` (`release-v2.44-hotfix-3` = UAT) via `~/pd-lmsv2-20261216/deploy.sh`, backup `/data/backups/lmsv2/prod-20261216T150839Z`.
DB first (PROD v2 DB): `20261214T144925Z__roles_v2_invite_email_bounced_at`, `20261215T092352Z__talent_version_skill_ids`,
`20261216T054005Z__placement_contact_position_and_application_deadline`. Env: none.
Contents: Roles v2 multiple placement contacts + application deadline, bounced invites, reminder fixes, AI match 80/60 + CV skills to profile,
reading detection (audio-only decision in fast-api, Role-Based video answers checked in student-node), college contact fields optional,
TPO dashboard float refresh, bulk email `?wait=true`, talent version skill ids. corporate-react-v2, institute-react-v2 and auth-node now equal UAT.
Gotcha: many UAT commits were already on PROD under other shas (`git cherry` misses them when the pick was adjusted). Match subjects against
the PROD-only commits before picking, or the pick conflicts.
Rollback: `v2_release.py rollback <svc>` (previous `b667567f`, `v2-hotfix-20261204-7d236352`, `c0d4a5f0`, `e33fe48d`, `673f39a3`, `784ac9fa`,
`a0f74b20`, `63ef08d9`, `04f457f8`, `294835c4`).

## Release 2026-12-16 #2 (Sprint 44.1 hotfix 4, corporate-node only)
corporate-node `b56b01b5` (`release-v2.44-hotfix-4` = live `866a6e11` + cherry-pick of `fb533861`), image tags `a042f1b`. Whole-degree read-back
ignores extra spaces in master department names (PROD MBA has 8 spaced names). Verified: role `faa78bd1` apply API returns
`[Master Of Business Administration, Bachelor Of Arts]`. DB/env: none. Rollback: `v2_release.py rollback corporate-node` (previous `866a6e11`).

## Release 2026-12-17 (Sprint 44.1 hotfix, 5 services)
Cherry-picks (`-x`) of the 16–17 Dec UAT work onto the live PROD commit; `v2-release` fast-forwarded; image tags `4de5675`.
- admin-node `f4d872a4` (`release-v2.44-hotfix-3`): one report bundle export can span several floats (ATS role rounds).
- corporate-node `4d13e16d` (`release-v2.44-hotfix-5`): candidate notes API, stage-move `from`, resend a picked round,
  report-sources for ATS bulk report, `GET roles/v2/recent-institutes`, reminders not blocked for campuses with applicants,
  @plugin.com addresses not filtered, Institute fallback skips NIL/NA/-.
- institute-node `033c1439` (`release-v2.44-hotfix-3`): "have not done PG"-style replies are placeholders, not colleges.
- form-data-normalization `aa41dd0f` (`release-v2.44-hotfix-3`): NIL college answers not matched; dropped PG keeps UG college.
- corporate-react-v2 `a9d9bfa8` (`release-v2.44-hotfix-4`): DESIGN 16–17 Dec port (notes, Resend Assessment modal, invite
  filters, Saved lists two groups, Export Sheet), Report Download via background job, reminder fixes, four-field Reset to default,
  Only Evaluation path without Assessment subscription.
DB: `corporate.applicant_notes` (+ `applicant_notes_role_jrsm_idx`) created before the deploy (DB-Scripts `ad19446`). Env: none.
Rollback: `v2_release.py rollback <svc>` (previous `4453548c` / `b56b01b5` / `45a3a056` / `e3dccb81` / `2b1cc5c9`).

## Release 2026-12-25 (release-v2.46, Sprint 45 + 45.1, Job Readiness excluded)
Branches `release-v2.46` / `v2-release` (corporate-node, fast-api, crv2, arv2 v2-release are merge commits: UAT tree +
PROD-only commits). Deployed 19:23–20:23 UTC with `v2_release.py deploy` (no Slack token), all OK:

| Service | Live tag | Previous |
|---|---|---|
| auth-node | v2-release-39c2dd3a | 8a04cd4b |
| corporate-node (+ worker) | v2-release-1d1da33e | 09d1e2a6 |
| form-data-normalization (+ worker, cron, talent-worker) | v2-release-e074afac | 543f79e6 |
| fast-api | v2-release-e32688a0 | 1afe0d00 |
| admin-node (+ worker) | v2-release-b4b7cf5c | 5ba8248e |
| admin-react | v2-release-e0a17c90 | e4f635d9 |
| corporate-react-v2 | v2-release-cbb89d45 | hotfix-prod-dup-20261222-ad162f1e |
| admin-react-v2 | v2-release-23571484 | live-2026-11-12-…-release-v1.42-hotfix-3 |
| lmsv2-node (helm rev 4) | release-prod-20261225-e1b7f9d4 | release-prod-20261222-0922b426 |
| lmsv2-web (helm rev 3) | prod-6c6a846c3 | prod-8490f235b |

- **Order:** LMS v2 DB merged into `prod_pluginlive` first (`lmsv2-db-merge.md`), then DB scripts, env, backends, LMS, frontends.
- **DB** (`v2_release.py sql`, `SET lock_timeout='5s'` prepended): quota_contract_alert_log (cron row **disabled**),
  talent_360_search, role_pending_actions_undo_window, talent_query_log (+ timings_cache), talent_search_invite_source,
  training_assignments_item_type_course, answer_facts, application_intake_jobs_and_intake_mode, intake_mode_default_queue
  (2,563 roles → queue); after the deploy talent_text_date_filters (tx part via the tool, 4 indexes `CONCURRENTLY` one by one).
- **Env:** admin-node + worker `LMS_COURSE_API_URL` (lmsv2-node in-cluster), `LMS_COURSE_BUILDER_KEY` (= lmsv2-node
  `COURSE_BUILDER_KEY`; copy `~/pl-v2-setup/.lms-course-builder-key-prod-20261225`), `NORMALIZATION_API_URL/KEY` +
  `ROLES_V2_INTERNAL_TOKEN` (= corporate-node). admin-react-v2 build env `NEXT_PUBLIC_LOGIN_URL=https://auth.pluginlive.com/`,
  `STUDENT_API_URL=https://api-stud.pluginlive.com/`. Gateway: 8 tasks + 2 models (`centralized-llm-routing.md`).
- **Gotchas:** (1) admin-react-v2 build failed the bundle host check because a *comment* in Vault `.env.prod` said
  `admin.v2.pluginlive.com` (the whole image is grepped) — comment fixed (v3). (2) `env-set` pod check reads env vars only;
  admin-node reads a mounted `/app/.env`, so "<unset>" there is a false alarm. (3) `v2_release.py sql` has no lock_timeout;
  `env-show` doesn't redact passwords inside URLs. (4) `corporate-node-ai-match-worker` on pl-v2-app still runs a July image
  (`2026-07-01-rebuild-8871d7ab`), not managed by the release tool.
- **After the deploy (same night):** `quota_contract_alert` cron ON (first run 09:00 IST 12-26; dry run: 13 warnings at 50 %, 3
  @pluginlive.com recipients); gateway `pl/tts-azure` (speech relay) + `pl/corp-sheet-form-map` (helm litellm rev 7). Gateway OOM
  restart 20:33:05–20:33:47Z caused by a spend-log query run inside the pod.
- Talent profiles fully rebuilt 20:42–21:05 UTC (118,913, 0 failed; see `talent-search.md`).
- Answer-facts backfill ran by itself (corporate-node `answers.facts` job, every 60 s) from 19:30Z: 9,363 answers tagged, 0 left,
  70 fact lists, 671 answers with facts; AI cost ≈ $0.5 (gemini-3.1-flash-lite total $0.54 incl. ATS search). No open decisions.
- **12-26 18:37Z:** admin sign-in now lands on admin v2 (`/v2/talent-search`): Vault `pl-v2-build-env-admin-react` v3
  `ADMIN_V2_MODULES=analytics`, admin-react rebuilt as `release-v2.46-e0a17c90` (helm rev 8; same code). First redeploy from
  `v2-release` did nothing (image tag already in OCIR → no rebuild, no pod change). Rollback: `v2_release.py rollback admin-react 6`.
- Rollback: `v2_release.py rollback <svc>`; LMS `helm -n pl-api rollback lmsv2-node 3`, `-n pl-web rollback lmsv2-web 2`.

## DB admin password `plprodadmin` (2026-12-18)

`plprodadmin` is the OCI-created admin login of `pl-v2-pg16` (CREATEROLE/CREATEDB, member of `oci_admin_role`; not a superuser). No application uses it: apps use `plproduction`. Only our admin tools use it (`~/pl-v2-setup/db-*.sh`, `litellm-db.sh`, golive `v2_psql V2_ADMIN=1`, `tools/rollback/rb.py`, `snapshot_fill_*`).

- Working copy: `~/.pgadmin` (0600) on pl-v2-app `150.230.233.167`.
- **Backup: OCI Vault secret `pl-v2-db-plprodadmin`** (created 2026-12-18, not yet in `terraform/vault.tf`).
- 2026-12-18: an agent session ran `rm -f ~/.pgadmin` while querying PROD; there was no other copy. Kushal restored the file by hand (password never pasted into chat), then it was copied to Vault and verified (login + Vault/file hash match).
- Rule: never `rm` `~/.pgadmin`; pass the password via stdin, not by copying the file to `/tmp`. If the file is lost, restore it from the Vault secret.

## Sprint 45.3 hotfix — LIVE 2026-12-30 16:06-16:40 UTC
student-node 6dcfd6d4, form-data-normalization 393a0e0e, corporate-node 76af9f62, admin-node 70c8f7a5, admin-react-v2 44b4d416,
corporate-react-v2 eb83ab48 (GitHub release), lmsv2-node 28e983f3 + lmsv2-web b7719d50c (helm). Six DB scripts (DB-Scripts 444a798).
- `talent.attribute_def` rows job_title/applied/assessment need form-data-normalization 393a0e0e or newer: delete them before rolling it back.
- LMS v2 images: pl-oci-v2-infra branch `lmsv2-build`, edit `deploy/lmsv2/build-refs.env` and push while pl-v2-runner is on.
- Open: `GOOGLE_MEET_*` settings for lmsv2-node.
