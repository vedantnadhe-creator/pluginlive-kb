# Roles v2 application intake queue — the default intake (DEV + UAT since 2026-12-25; PROD pending)

Applications to a Roles v2 role can reach form-data-normalization (FDN) through a
**queue job** instead of the role's **Google Sheet → Drive webhook → whole-sheet
download** path. Per role, switched by `corporate.job_roles.intake_mode`:

| `intake_mode` | Path | Status |
|---|---|---|
| `queue` (**default**) | `job_role_response` upsert **+** `corporate.application_intake_jobs` row in ONE transaction → BullMQ `intake.dispatch` → FDN `POST /internal/intake/applications` | **Every role on DEV + UAT** (7,443 / 7,938 switched 2026-12-25) |
| `sheet` (legacy) | `job_role_response` upsert → append row to role Google Sheet → Drive webhook → FDN `ingest_file` | Only if a role is set back to `sheet`, or the v2 engine is off (`ROLES_V2_ENGINE_ENABLED`) |

For queue roles **nothing touches a Google Sheet**: no sheet is created on publish (v2 publish/links, v2 role write, v1 Tally publish), no row is appended, no headers synced on intake. Export is the recruiter's copy.

- Response with **no detectable email** (Tally email question not `INPUT_EMAIL`) → a `failed` intake job, `email=''`, `last_error='no email in response'`, answers in `payload` (support replays it). Never a sheet row.
- **Failed save** (DB error) → the request fails (apply page 5xx, Tally webhook 5xx → Tally retries). No silent "received".
- Tally **re-sync** (`POST /corporates/jobs/:jobId/form/responses/sync`) records every Tally response through the shared intake, keyed on the Tally response id (re-sync = no-op).
- Tally webhook answers `Response received` for queue roles.

Back to the sheet for one role: `update corporate.job_roles set intake_mode='sheet' where id='<roleId>';`

**Still on Google Sheets (not intake of applications):** v1 corporate-react "Add candidates → mark as applied" (`POST /corporates/job/:jobId/appliedCandidates/bulkUpload`, `common.bulkUploadAppliedCandidates`) writes a versioned sheet per upload (`##NO##` prefix = skip normalization) that the Drive webhook ingests; 217 PROD roles have such sheets. v2 bulk upload does not use it. The FDN Drive webhook + `ingest_file` stay for these and old sheets.

## Measured (same role, same form + CV)

| | Sheet | Queue |
|---|---|---|
| Candidate submit wait | 2.0–3.1 s | 0.14–0.21 s |
| Apply → in FDN `candidates_raw_data` | DEV 8 min 35 s · UAT 2 min 31 s (PROD p50 187 s / p95 501 s) | 0.1–0.3 s |
| Apply → searchable (`talent.student_profile`) | DEV 9 min 12 s · UAT 2 min 49 s | DEV 17 s · UAT 26 s · bulk 22 s |

The normalization/AI step itself is unchanged (13–84 s on DEV; PROD p50 243 s / p95 1,599 s under load).

## Pieces

**corporate-node** (DEV `0316abda` + `c91774d1` + default `7e71fb4a`; UAT `494a2c5d` + `735e1ff8` + `732e05ea`)
- `RoleIntakeService.upsertResponse` — with an intake job: `prisma.$transaction([upsert, RoleIntakeQueue.insertJobQuery])`, then enqueue (not awaited). `recordApplicationResponse(s)` return `queued` and skip the Sheet only when the response + job were stored — a response with **no detectable email** (Tally email question not `INPUT_EMAIL`) or a failed upsert has no job, so it still goes to the Sheet as before. Apply page, general form, institute form, bulk upload and CV-only upload all pass through here.
- `models/RoleIntakeQueue.js` (raw SQL), `services/IntakeDispatchService.js` (builds the exact sheet row: `roleSheetHeaders` + `buildSheetRow`, re-signs CV keys 7 days, 4xx → no retry, 5xx → retry).
- Queue `corp-roles-eval-${QUEUE_ENV}`: `intake.dispatch` (jobId `intake.dispatch~<id>`, 5 attempts, exp backoff 30 s; last failure → status `failed`), `intake.sweep` every 60 s (redis lock) re-queues `queued` jobs older than 120 s.
- Config: `NORMALIZATION_API_URL`, `NORMALIZATION_API_KEY` (= FDN `API_SECRET_KEY`).

**form-data-normalization** (DEV `7f6b947`, UAT `ef4d3e5`)
- `POST /internal/intake/applications` (X-API-Key) → 202 `{rawDataId, duplicate}`; `GET /internal/intake/applications/{intake_job_id}` → status. Inserts `candidates_raw_data` with `source='roles_v2_intake'`, `job_role_id`, `corporate_id`, `ref_id` = intake job id (UNIQUE → re-delivery is a no-op), `process_id 'INTAKE'`, into a virtual `ingested_sheets` row `source_sheet_id = intake:<roleId>`, `source_file = "<company> - <title>#<roleId>"`. The NOTIFY trigger wakes the worker.
- `ExcelReader.row_from_cells` gives queue rows the same header clean-up as sheet rows (`_rows_from_frame` shared; verified identical on 13 real DEV sheets / 91 rows).
- Worker takes `job_role_id` from the row for `roles_v2_intake`, else parses `#<roleId>` from the sheet name (unchanged).

**DB** — `DB-Scripts/Queue Application Intake/20261225T091719Z__application_intake_jobs_and_intake_mode.sql` + `20261225T165550Z__intake_mode_default_queue_and_unroutable_payload.sql` (default `queue`, all roles switched, `payload jsonb`; DEV + UAT applied, PROD pending; rollback in the header): table `corporate.application_intake_jobs` (status `queued|sent|failed`, attempts, last_error, fdn_raw_id, sent_at) + `job_roles.intake_mode` with CHECK. DEV + UAT applied 2026-12-25, PROD pending. Not in Prisma.

## CV files

Answers keep the storage key; signed links are minted at dispatch. Only keys under
`role-applications/<roleId>/` (apply page) or `role-applications/recruiter-cvs/<corporateId>/`
(recruiter CV-only upload) are signed. **Bulk / CV-only commit now rejects a row** whose CV
link points into our bucket outside those folders (counted as `failed`, log
`[bulkUpload] row rejected: CV link outside this role's folders`) — **in both modes**. External
links (Tally) pass. Edge: a workbook exported from role A and uploaded into role B keeps role
A's CV links → rejected (0 such rows in PROD's 1,195 stored-CV applications on 2026-12-25).

ERP upload is not part of this — it goes straight to FDN `/api/institute-erp/ingest`.

## Verified on UAT (2026-12-25), sheet vs queue

| Path | Result |
|---|---|
| Apply page, general + college link (`?c=`) | Same answers; same campus on `job_role_student_map`; queue job `source` general/institute + `campus_name` |
| Tally webhook, general + per-college form | Works; `response_ref` = Tally responseId → a re-delivered webhook is a no-op (1 job, 1 raw row) |
| Bulk + CV-only upload (own CV, own-role CV, Tally link, no CV) | Same in both modes; CV rehosted to the student (`students.cv_url`); other-role / other-company CV rows rejected |
| Raw row columns | Identical except Date of Birth: Sheet `2003-03-10T00:00:00`, queue `2003-03-10` → same `dob` after normalization |
| Lost dispatch | `intake.sweep` re-sent a 5-min-old `queued` job in 29 s (`duplicate=true`, still 1 raw row) |
| FDN unreachable | attempts + `last_error` recorded, last attempt → `failed`; re-queue by hand (`status='queued'`) → sweep sends it |

Mode is read when the response is **recorded** — bulk rows with CVs are recorded after the CV-reading job (~30 s after commit), so they follow the mode at that moment.

UAT note: role `9ed23154` (Netflix "Flow apprenticeship 4", general Tally form) has a Google Sheet UAT's Drive watcher never ingests (no `ingested_sheets` row) — pre-existing, sheet-mode applications to it never reach FDN on UAT.

## Checking a job

```sql
select status, attempts, last_error, created_at, sent_at, fdn_raw_id
from corporate.application_intake_jobs where role_id = '<roleId>' and email = '<email>';
```
`queued` for > 2 min = sweep will re-send; `failed` = 5 attempts used, see `last_error` (re-queue: `status='queued'`), or `no email in response` (answers in `payload`).

## Deploy gotchas

- FDN deploy (`deploy.sh`) recreates only the API container. **Recreate `datanormalization-worker` too** (same `--env-file .env`, `--restart unless-stopped`, log opts) or queue rows are mapped by the old worker code.
- DEV: `deploy.sh` FDN API run lacked the `auth_creds.json` mount → Drive webhooks failed after every DEV deploy; mount added to DEV `~/deploy.sh` 2026-12-25. UAT bakes `./auth_creds.json` into the image (no mount needed).
- Release order: DB script → FDN (API + worker) → corporate-node.

PRD: `prds/PRD-ats-intake-queue-migration.html` (pl-uat-public-docs).
