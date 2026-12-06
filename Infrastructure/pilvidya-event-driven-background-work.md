# Aividya / PilVidya — event-driven background work (no cron, no scheduler)

Status: **LIVE on UAT since 2026-12-04** (branch `feat/event-driven-app-events`, head `f494df030`, pushed; PR not opened — tokens lack PR permission,
based on UAT `feat/indian-language-programmes` `f93e60fe`). PROD: not deployed.
DB script: DB-Scripts `EduSpeak Postgres Migration/*__event_driven_app_events.sql`
(repo file `supabase/migrations/20261206090000_event_driven_app_events.sql`).

## How it works

```
DB change ──trigger──▶ emit_app_event() ──▶ app_events row (merged by dedupe_key) + NOTIFY app_events
                                                         │
eduspeak-sb-app-event-worker (LISTEN app_events) ◀───────┘
        │  POST /functions/v1/app-event-dispatcher (service role)
        ▼
app-event-dispatcher: claim_app_events (SKIP LOCKED) → handler edge function → complete_app_event
        └─ returns next_due_at → worker sets ONE timer for it (delayed events)
```

- **No polling and no cron.** The worker sleeps until a NOTIFY or the next due time.
  UAT measured: instant events done in ~0.06 s, a 40 s delayed event ran at 40.1 s,
  events emitted while the worker was stopped ran as soon as it restarted.
- **Merge (debounce):** a unique index on `dedupe_key` *among pending rows only*.
  A repeat emit updates the pending row (latest payload, earliest `scheduled_for`).
  Alert scans: one per school, delayed 2 min. Curriculum videos: one per
  board/class/subject/topic/subtopic/language.
- **Retries:** failure → back to `pending` with backoff 2, 4, 8 … min (cap 6 h);
  `max_retries` (3) → `dead_letter`. A claim older than 15 min (dispatcher died) is retried.
  If a newer pending event exists for the key, the failed one closes as `failed` (superseded).
- **Scale:** run more worker replicas; claims use `FOR UPDATE SKIP LOCKED`. Dispatcher runs
  4 handlers in parallel per claim, stops claiming after 60 s and reports `has_more`.
- **Handler routing** is in code (`supabase/functions/_shared/app-events.ts`), not the DB.

## Event types (`public.app_event_types`)

| Type | Handler | UAT | Timing |
|---|---|---|---|
| `subscription.daily_sweep` | subscription-validity-cron | on | now on change + delayed events at end−15/−7/−1/0 days and end+grace+1 (00:15 UTC) |
| `data.retention` | data-retention (`action=execute`) | on | on policy enable + re-queues daily 09:30 IST |
| `teacher.growth_snapshot` | teacher-growth-snapshot | on | re-queues daily 03:00 IST |
| `wellbeing.followup` | wellbeing-followup-reminders | on | on follow-up change |
| `alert.scan` | learning-alert-scan | **paused** | queues email/SMS/WhatsApp — no provider configured on UAT (see below) |
| `outbox.dispatch` | outbox-dispatch | **on** (since 2026-12-06) | sends queued email/SMS/WhatsApp/push; providers unset on UAT → `sent_stub` |
| `curriculum.video_refresh` | curriculum-videos | on | max 40 topics per Pacific day (`max_per_day`); on YouTube quota exhaustion the type pauses until the next Pacific midnight (`paused_until`) without using retries |
| `content.translation_complete` | foreign-language-content | **paused** | AI generation cost |

Pause/resume: `UPDATE app_event_types SET enabled = … WHERE event_type = …;` then
`SELECT pg_notify('app_events','');` to wake the worker. Paused events wait, merged.
`renew_daily_at` (IST) makes a finished (or dead-lettered) event re-queue itself.

## Budgets and provider limits

- `app_event_types.max_per_day` + `budget_timezone`: at most N events of the type start per local day
  (failed-and-retrying events do not count). `app_event_type_state()` shows `available_at` / `remaining`.
- A handler that hits a provider limit returns `ok:false` + `retry_after` (ISO). The dispatcher passes it
  to `complete_app_event(_defer_until)`: the event goes back to pending unchanged and the type's
  `paused_until` is set, so nothing of that type is claimed before then.
- YouTube: 10,000 units/day shared with on-demand student topic loads; one topic ≈ 101 units, so 40/day
  ≈ 4,000 units. 8,226 topics at 40/day ≈ 7 months; raise `max_per_day` or add quota to go faster.
- First 40 on UAT (2026-12-04): YouTube returned ~25 candidates per topic; the Gemini checker approved
  videos for a minority (7 of the first 35). That is the existing maker/checker policy, not the queue.
- `curriculum-videos` now accepts `class_level` (queued events) as well as `classLevel`.

## Messaging providers on UAT (checked 2026-12-04)

No email (`RESEND_API_KEY` / `BREVO_API_KEY`), SMS (`MSG91_AUTH_KEY`) or push (`VAPID_*`) secret, and only
`WHATSAPP_PHONE_ID` without `WHATSAPP_API_TOKEN`. The send functions would record `sent_stub` only, so
`alert.scan` and `outbox.dispatch` stay paused until keys are added (Admin → Provider API Keys or
`functions-secrets.env`).

## UAT deploy guard

`~/eduspeak-sb/functions.hold` holds `app-event-dispatcher/`, `subscription-validity-cron/`,
`curriculum-videos/` and `_shared/app-events.ts` so `deploy-frontend.sh` (rsync --delete from the UAT
checkout) does not revert them. On 2026-12-04 18:46Z a frontend deploy did revert them (no harm: queue idle).
Remove those 4 lines once the branch is merged into the UAT branch.

## Operations

- Container: `eduspeak-sb-app-event-worker` (compose service `app-event-worker` in `~/eduspeak-sb`,
  image `app-event-worker:local` built from `~/eduspeak-sb/app-event-worker` = repo
  `services/app-event-worker`). Env: `DATABASE_URL` (eduspeak_owner; LISTEN needs no grants),
  `DISPATCH_URL`, `SERVICE_ROLE_KEY`. Logs are one JSON line per dispatch.
- The old `scheduler` compose service (curl → `admin-cron-jobs?action=tick`) is removed;
  `scheduled_jobs` rows are all inactive. Admin → Cron Jobs → Dispatch still works (calls the dispatcher).
- Queue health: `select event_type,status,count(*) from app_events group by 1,2;`
- Rebuild worker on UAT through the queue: `~/bin/uat-build-slot docker build -t app-event-worker:local app-event-worker`.

## Fixed along the way

- `run_subscription_validity_sweep` UPDATE used alias `s` without declaring it → every real
  (non-dry-run) sweep failed. Fixed.
- `subscription-validity-cron` marked **every** pending `app_events` row processed without
  running it. Removed — the dispatcher owns the queue.
- Before: the global unique `dedupe_key` meant a record could never raise a second event, and
  `failed` events were never retried.
- UAT backlog collapsed 25,304 → 8,236 pending (8,226 curriculum topics, 4 school alert scans).

## Not done yet

- Curriculum video curation needs a quota-aware drain (stop for the day on `youtube_quota_exceeded`)
  before `curriculum.video_refresh` is enabled.
- Weekly WhatsApp digest, ops monitors and `ai-video-pending` are not wired as events.
- No generated (own) videos exist yet; when they do, upload straight to storage with signed upload URLs and
  add an event for transcoding/thumbnails.

## File storage (OCI Object Storage, UAT since 2026-12-04)

- `eduspeak-sb-storage` runs `STORAGE_BACKEND=s3` against private bucket **`pl-uat-aividya`**
  (namespace `bmv2bqg5gpcd`, Mumbai, endpoint `bmv2bqg5gpcd.compat.objectstorage.ap-mumbai-1.oraclecloud.com`,
  path style). Keys: `eduspeak/<bucket>/<name>/<version>` (`TENANT_ID=eduspeak`). Own bucket, so the
  Assessment bucket lifecycle rules can never touch it; no lifecycle rules on it.
- Credentials `AIVIDYA_S3_ACCESS_KEY_ID/SECRET` in `~/eduspeak-sb/.env` = the same OCI key the LMS uses
  (dedicated key still open).
- Migrated 43 files / 65 MB (41 live objects + 2 orphans); 41/41 read back through the storage API at the
  right size, upload/read/delete probe OK, signed URL via `https://pilvidya.uat.pluginlive.com/sb/storage/v1/...`
  serves the bytes; unsigned access refused.
- Rollback copy: the old local volume `eduspeak-sb_eduspeak-storage` is untouched; backups
  `docker-compose.yml.bak-*-pre-oci-storage`, `.env.bak-*-pre-oci-storage`. Manifest + scripts on DEV:
  `~/pilvidya-checks/event-driven/` (`storage-manifest.tsv`, `put.sh`, `verify_storage.py`).
- AWS CLI on the UAT box is broken (pyOpenSSL mismatch); use `oci` from DEV or the storage API.
