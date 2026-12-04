# Aividya / PilVidya — event-driven background work (no cron, no scheduler)

Status: **LIVE on UAT since 2026-12-04** (branch `feat/event-driven-app-events`, commit `3e808d5c9`,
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
| `alert.scan` | learning-alert-scan | **paused** | queues email/SMS/WhatsApp — verify providers first |
| `outbox.dispatch` | outbox-dispatch | **paused** | sends real messages |
| `curriculum.video_refresh` | curriculum-videos | **paused** | YouTube Data API quota (~100 searches/day); 8,226 topics waiting |
| `content.translation_complete` | foreign-language-content | **paused** | AI generation cost |

Pause/resume: `UPDATE app_event_types SET enabled = … WHERE event_type = …;` then
`SELECT pg_notify('app_events','');` to wake the worker. Paused events wait, merged.
`renew_daily_at` (IST) makes a finished (or dead-lettered) event re-queue itself.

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
- Video files: Supabase storage on UAT is a local file volume (`STORAGE_BACKEND=file`);
  moving to OCI Object Storage is a separate change.
